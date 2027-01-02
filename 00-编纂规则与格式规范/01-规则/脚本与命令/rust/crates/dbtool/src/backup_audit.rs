//! `dbtool backup-audit`：备份健康诊断（诊断器，不属门禁件次）。
//!
//! 读 `12-数据库备份/backup_log.jsonl`，按库取最新一条记录，报出三类问题：
//! ①最新归档 integrity 非 ok；②最新记录陈旧超过阈值；③备份范围内从未有记录。
//! 任一问题存在即 exit 1。
//!
//! 用途：计划任务被外部终止时（如控制台窗口被关闭，退出码 0xC000013A），
//! 日志里只会留下失败项，或干脆没有新记录；本命令把这两类静默故障显式化。

use anyhow::Result;
use chrono::{Duration, Local, NaiveDateTime};
use serde_json::{Value, json};
use std::collections::BTreeMap;
use std::fs;
use std::path::Path;
use std::process::ExitCode;

use crate::backup::{SCOPE, backup_root};

pub struct AuditArgs {
    /// 陈旧阈值（小时）：最新记录早于该值时判 stale
    pub stale_hours: i64,
    /// 失败计数窗口（小时）：仅统计该窗口内的非 ok 记录
    pub window_hours: i64,
    pub json: bool,
}

#[derive(Clone, Default)]
struct Latest {
    stamp_text: String,
    stamp: Option<NaiveDateTime>,
    integrity: String,
    window_failures: usize,
}

fn parse_stamp(s: &str) -> Option<NaiveDateTime> {
    NaiveDateTime::parse_from_str(s, "%Y%m%d_%H%M%S").ok()
}

fn key_of(v: &Value) -> Option<String> {
    match v.get("op").and_then(Value::as_str)? {
        "backup" => v.get("db_name").and_then(Value::as_str).map(str::to_string),
        "backup_outline" => Some("05-卷册大纲".to_string()),
        _ => None,
    }
}

struct Row {
    name: String,
    stamp: String,
    age_hours: Option<f64>,
    integrity: String,
    window_failures: usize,
    problem: Option<&'static str>,
}

pub fn run(root: &Path, args: AuditArgs) -> Result<ExitCode> {
    let log = backup_root(root).join("backup_log.jsonl");
    let text = fs::read_to_string(&log).unwrap_or_default();
    let now = Local::now().naive_local();
    let window_start = now
        .checked_sub_signed(Duration::hours(args.window_hours))
        .unwrap_or(now);

    let mut latest: BTreeMap<String, Latest> = BTreeMap::new();
    for line in text.lines() {
        let Ok(v) = serde_json::from_str::<Value>(line) else {
            continue;
        };
        let Some(key) = key_of(&v) else { continue };
        let stamp_text = v
            .get("timestamp")
            .and_then(Value::as_str)
            .unwrap_or_default()
            .to_string();
        let integrity = v
            .get("integrity")
            .and_then(Value::as_str)
            .unwrap_or("missing")
            .to_string();
        let stamp = parse_stamp(&stamp_text);
        let entry = latest.entry(key).or_default();
        if stamp_text > entry.stamp_text {
            entry.stamp_text = stamp_text;
            entry.stamp = stamp;
            entry.integrity = integrity.clone();
        }
        if integrity != "ok" && stamp.is_some_and(|s| s >= window_start) {
            entry.window_failures = entry.window_failures.saturating_add(1);
        }
    }

    let mut rows: Vec<Row> = Vec::new();
    for (name, _) in SCOPE {
        rows.push(build_row(name, latest.get(*name), now, args.stale_hours));
    }
    rows.push(build_row(
        "05-卷册大纲",
        latest.get("05-卷册大纲"),
        now,
        args.stale_hours,
    ));

    let problems: Vec<&Row> = rows.iter().filter(|r| r.problem.is_some()).collect();

    if args.json {
        let arr: Vec<Value> = rows
            .iter()
            .map(|r| {
                json!({
                    "name": r.name,
                    "latest": r.stamp,
                    "age_hours": r.age_hours,
                    "integrity": r.integrity,
                    "window_failures": r.window_failures,
                    "problem": r.problem,
                })
            })
            .collect();
        println!("{}", serde_json::to_string_pretty(&arr)?);
    } else {
        println!(
            "{:<26} {:<20} {:>8} {:<34} {:>6} 判读",
            "库", "最新记录", "时龄(h)", "完整性", "窗口失败"
        );
        for r in &rows {
            println!(
                "{:<26} {:<20} {:>8} {:<34} {:>6} {}",
                r.name,
                if r.stamp.is_empty() { "-" } else { &r.stamp },
                r.age_hours
                    .map_or_else(|| "-".to_string(), |h| format!("{h:.1}")),
                r.integrity,
                r.window_failures,
                r.problem.unwrap_or("ok")
            );
        }
    }

    if problems.is_empty() {
        println!(
            "[PASS] {} 项备份目标全部新鲜且 integrity=ok（陈旧阈值 {}h）",
            rows.len(),
            args.stale_hours
        );
        return Ok(ExitCode::SUCCESS);
    }
    for r in &problems {
        println!(
            "[FAIL] {}：{}（最新 {}）",
            r.name,
            r.problem.unwrap_or("未知"),
            if r.stamp.is_empty() {
                "无记录"
            } else {
                &r.stamp
            }
        );
    }
    println!("[FAIL] {} 项备份目标存在问题", problems.len());
    Ok(ExitCode::from(1))
}

fn build_row(name: &str, latest: Option<&Latest>, now: NaiveDateTime, stale_hours: i64) -> Row {
    let Some(l) = latest else {
        return Row {
            name: name.to_string(),
            stamp: String::new(),
            age_hours: None,
            integrity: "missing".to_string(),
            window_failures: 0,
            problem: Some("无任何备份记录"),
        };
    };
    let age_hours = l
        .stamp
        .map(|s| now.signed_duration_since(s).num_minutes() as f64 / 60.0);
    let problem = if l.integrity != "ok" {
        Some("最新归档失败")
    } else if age_hours.is_some_and(|h| h > stale_hours as f64) {
        Some("备份陈旧")
    } else {
        None
    };
    Row {
        name: name.to_string(),
        stamp: l.stamp_text.clone(),
        age_hours,
        integrity: l.integrity.clone(),
        window_failures: l.window_failures,
        problem,
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn key_of_recognises_both_ops() {
        let db = json!({"op": "backup", "db_name": "freebsd", "timestamp": "20261215_220601"});
        assert_eq!(key_of(&db).as_deref(), Some("freebsd"));
        let outline = json!({"op": "backup_outline", "timestamp": "20261215_172622"});
        assert_eq!(key_of(&outline).as_deref(), Some("05-卷册大纲"));
        let other = json!({"op": "backup_run", "text": "x"});
        assert!(key_of(&other).is_none());
    }

    #[test]
    fn parse_stamp_rejects_garbage() {
        assert!(parse_stamp("20261215_220601").is_some());
        assert!(parse_stamp("2026-12-15").is_none());
    }
}
