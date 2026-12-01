use anyhow::{Context, Result, bail};
use clap::Subcommand;
use serde_json::Value;
use std::collections::HashMap;
use std::fs;
use std::path::{Path, PathBuf};
use walkdir::WalkDir;

use crate::backup::win_path;
use crate::duck::{query_rows, quote_ident, quote_literal, run_sql_stdin};

const CLAIMS_REL: &str = "04-现代研究文献/historical_claims.duckdb";
const INVENTORY_REL: &str = "11-元数据接口/09-文件夹数据库索引/raw-locator-inventory.tsv";
const REGISTRY_REL: &str = "11-元数据接口/09-文件夹数据库索引/raw-locator-registry.tsv";
const FOLDER_REGISTRY_REL: &str = "11-元数据接口/09-文件夹数据库索引/folder_db_registry.csv";
const MAX_BULK_BYTES: u64 = 2 * 1024 * 1024 * 1024;
const MAX_TARGETED_BYTES: u64 = 64 * 1024 * 1024 * 1024;

#[derive(Subcommand)]
pub enum Cmd {
    /// 只读清点 raw_source 分组、定位器与哈希覆盖
    Inventory {
        /// 写 raw-locator-inventory.tsv；缺省只打印摘要
        #[arg(long)]
        write: bool,
        /// 覆盖数据库路径（演练副本用）
        #[arg(long)]
        db: Option<PathBuf>,
    },
    /// 生成 raw_locator_registry.tsv 草案（只读；不写 raw_source）
    Map {
        /// 写 registry；缺省只打印摘要
        #[arg(long)]
        write: bool,
        /// 覆盖数据库路径（演练副本用）
        #[arg(long)]
        db: Option<PathBuf>,
    },
    /// 按 registry 写入 raw_source 的 locator 分类；缺省 dry-run
    Apply {
        #[arg(long)]
        apply: bool,
        #[arg(long)]
        db: Option<PathBuf>,
    },
    /// 按 registry 计算 text_hash；分批执行，默认 dry-run
    Hash {
        #[arg(long)]
        apply: bool,
        /// 从第 N 个可哈希组开始（0 起）
        #[arg(long, default_value_t = 0)]
        offset: usize,
        /// 本批最多处理多少组
        #[arg(long, default_value_t = 20)]
        limit: usize,
        #[arg(long)]
        db: Option<PathBuf>,
    },
    /// 把无本地全文的 references 行降为 catalog_only
    Reconcile {
        #[arg(long)]
        apply: bool,
        #[arg(long)]
        db: Option<PathBuf>,
    },
    /// 把无本地可哈希正文的合成 commit/tag 行降为 catalog_only
    Declare {
        #[arg(long)]
        apply: bool,
        #[arg(long)]
        db: Option<PathBuf>,
    },
    /// 为缺失 content_hash 的行补稳定行指纹（不是 text_hash）
    Backfill {
        #[arg(long)]
        apply: bool,
        #[arg(long)]
        db: Option<PathBuf>,
    },
    /// 只读核对 raw 层迁移后的覆盖率
    Verify {
        #[arg(long)]
        json: bool,
        #[arg(long)]
        db: Option<PathBuf>,
    },
    /// 加 locator/text_hash/revision 列与 raw_source_history；缺省 dry-run
    Prepare {
        #[arg(long)]
        apply: bool,
        #[arg(long)]
        db: Option<PathBuf>,
    },
    /// 受控修订 raw_source 行并写 raw_source_history；缺省 dry-run
    Mutate {
        /// 目标行 source_id
        #[arg(long)]
        source_id: String,
        /// field=value，可重复；字段限白名单
        #[arg(long = "set", value_name = "FIELD=VALUE")]
        sets: Vec<String>,
        #[arg(long)]
        reason: String,
        #[arg(long)]
        actor: String,
        #[arg(long)]
        batch: String,
        #[arg(long)]
        apply: bool,
        #[arg(long)]
        db: Option<PathBuf>,
    },
    /// 从本地源重抽取文本哈希并留历史；缺省 dry-run
    Reingest {
        #[arg(long)]
        source_id: String,
        #[arg(long, default_value = "reingest")]
        reason: String,
        #[arg(long, default_value = "dbtool")]
        actor: String,
        #[arg(long, default_value = "reingest")]
        batch: String,
        #[arg(long)]
        apply: bool,
        #[arg(long)]
        db: Option<PathBuf>,
    },
    /// 按历史回滚 raw_source 修订；缺省 dry-run
    Rollback {
        #[arg(long)]
        source_id: String,
        /// 回滚到该 revision 的历史值（缺省=最近一条历史）
        #[arg(long)]
        to_revision: Option<i64>,
        #[arg(long, default_value = "rollback")]
        reason: String,
        #[arg(long, default_value = "dbtool")]
        actor: String,
        #[arg(long, default_value = "rollback")]
        batch: String,
        #[arg(long)]
        apply: bool,
        #[arg(long)]
        db: Option<PathBuf>,
    },
}

fn claims_path(root: &Path, explicit: Option<&PathBuf>) -> PathBuf {
    explicit.cloned().unwrap_or_else(|| root.join(CLAIMS_REL))
}

fn column_names(db: &Path, table: &str) -> Result<Vec<String>> {
    let sql = format!("DESCRIBE {};", quote_ident(table));
    let rows = query_rows(db, &sql)?;
    Ok(rows
        .iter()
        .filter_map(|r| r.get("column_name")?.as_str().map(str::to_string))
        .collect())
}

fn table_exists(db: &Path, table: &str) -> Result<bool> {
    let sql = format!(
        "SELECT count(*) AS n FROM duckdb_tables() WHERE table_name = {};",
        quote_literal(table)
    );
    let rows = query_rows(db, &sql)?;
    Ok(rows
        .first()
        .and_then(|r| r.get("n"))
        .and_then(Value::as_i64)
        .unwrap_or(0)
        > 0)
}

fn text_of(row: &Value, key: &str) -> String {
    row.get(key)
        .and_then(Value::as_str)
        .unwrap_or("")
        .replace('\t', " ")
        .replace(['\r', '\n'], " ")
}

fn int_of(row: &Value, key: &str) -> i64 {
    row.get(key).and_then(Value::as_i64).unwrap_or(0)
}

fn inventory_sql() -> &'static str {
    r#"
    SELECT coalesce(source_db, '<NULL>') AS source_db,
           coalesce(source_table, '<NULL>') AS source_table,
           coalesce(source_type, '<NULL>') AS source_type,
           count(*) AS rows,
           count(*) FILTER (WHERE coalesce(cast(local_pk AS varchar), '') <> ''
                              OR coalesce(cast(provenance_commit AS varchar), '') <> '') AS has_locator,
           count(*) FILTER (WHERE content_hash IS NOT NULL AND trim(content_hash) <> '') AS has_content_hash,
           count(*) FILTER (WHERE provenance_url IS NOT NULL AND trim(provenance_url) <> '') AS has_url
    FROM raw_source
    GROUP BY 1, 2, 3
    ORDER BY rows DESC, source_db, source_table
    "#
}

fn suggested_kind(source_table: &str) -> &'static str {
    match source_table {
        "messages" => "db_text",
        "materials" => "catalog_only",
        "references" => "catalog_or_fulltext",
        "articles" => "article_text",
        "episodes" => "catalog_only",
        "commits" => "db_text",
        "tags" => "db_text",
        "contributors" | "tech_features" | "timeline_events" | "phabricator" => "catalog_only",
        _ => "unresolved",
    }
}

fn run_inventory(root: &Path, write: bool, db: &Path) -> Result<()> {
    let rows = query_rows(db, inventory_sql())
        .with_context(|| format!("读取 raw_source 分组失败：{}", db.display()))?;
    let mut tsv = String::from(
        "source_db\tsource_table\tsource_type\trows\thas_locator\thas_content_hash\thas_url\tsuggested_kind\n",
    );
    let mut total_rows = 0i64;
    let mut no_locator = 0i64;
    let mut no_hash = 0i64;
    for row in &rows {
        let n = int_of(row, "rows");
        total_rows += n;
        no_locator += n - int_of(row, "has_locator");
        no_hash += n - int_of(row, "has_content_hash");
        let table = text_of(row, "source_table");
        tsv.push_str(&format!(
            "{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\n",
            text_of(row, "source_db"),
            table,
            text_of(row, "source_type"),
            n,
            int_of(row, "has_locator"),
            int_of(row, "has_content_hash"),
            int_of(row, "has_url"),
            suggested_kind(&table)
        ));
    }
    if write {
        let out = root.join(INVENTORY_REL);
        if let Some(parent) = out.parent() {
            fs::create_dir_all(parent)?;
        }
        fs::write(&out, tsv)?;
        println!(
            "[inventory] 已写 {}（{} 组，{} 行）",
            out.display(),
            rows.len(),
            total_rows
        );
    } else {
        println!(
            "[inventory] {} 组，{} 行；无 locator {}，无 content_hash {}（未写盘）",
            rows.len(),
            total_rows,
            no_locator,
            no_hash
        );
    }
    Ok(())
}

fn build_file_index(root: &Path) -> HashMap<String, PathBuf> {
    let mut index = HashMap::new();
    for base in ["03-原始史料库", "04-现代研究文献"] {
        for entry in WalkDir::new(root.join(base))
            .into_iter()
            .filter_map(Result::ok)
        {
            if !entry.file_type().is_file() {
                continue;
            }
            let path = entry.path();
            let ext = path.extension().and_then(|s| s.to_str()).unwrap_or("");
            if ext != "duckdb" && ext != "db" {
                continue;
            }
            if let Some(stem) = path.file_stem().and_then(|s| s.to_str()) {
                index
                    .entry(stem.to_string())
                    .or_insert_with(|| path.to_path_buf());
            }
        }
    }
    index
}

fn folder_registry(db: &Path, root: &Path) -> Result<HashMap<String, PathBuf>> {
    let csv = root.join(FOLDER_REGISTRY_REL);
    let sql = format!(
        "SELECT db_name, db_path FROM read_csv_auto({}, header = true, all_varchar = true);",
        quote_literal(&win_path(&csv))
    );
    let rows = query_rows(db, &sql)
        .with_context(|| format!("读取 folder_db_registry.csv 失败：{}", csv.display()))?;
    let mut out = HashMap::new();
    for row in rows {
        let name = text_of(&row, "db_name");
        let path = text_of(&row, "db_path");
        if !name.is_empty() && !path.is_empty() {
            out.insert(name, PathBuf::from(path));
        }
    }
    Ok(out)
}

fn resolve_path(
    root: &Path,
    source_db: &str,
    registry: &HashMap<String, PathBuf>,
    index: &HashMap<String, PathBuf>,
) -> Option<PathBuf> {
    if source_db.is_empty() || source_db == "<NULL>" {
        return None;
    }
    if let Some(rel) = registry.get(source_db) {
        let p = root.join(rel);
        if p.exists() {
            return Some(p);
        }
    }
    if source_db.contains('/') || source_db.contains('\\') {
        let p = root.join(source_db);
        if p.exists() {
            return Some(p);
        }
        let alt = p.with_extension("duckdb");
        if alt.exists() {
            return Some(alt);
        }
        if let Some(stem) = p.file_stem().and_then(|s| s.to_str()) {
            if let Some(found) = index.get(stem) {
                return Some(found.clone());
            }
        }
    }
    if source_db == "catalog.json" {
        let p = root.join("05-卷册大纲/目录/data/catalog.json");
        if p.exists() {
            return Some(p);
        }
    }
    if matches!(source_db, "ddj" | "cuj" | "tpj" | "sa") {
        let p = root.join(format!("dvd6/ddj/{source_db}.duckdb"));
        if p.exists() {
            return Some(p);
        }
    }
    let stem = Path::new(source_db)
        .file_stem()
        .and_then(|s| s.to_str())
        .unwrap_or(source_db);
    index.get(stem).cloned()
}

fn relative_path(root: &Path, path: &Path) -> String {
    path.strip_prefix(root)
        .unwrap_or(path)
        .to_string_lossy()
        .replace('\\', "/")
}

struct TextSpec {
    kind: &'static str,
    id_column: &'static str,
    text_table: &'static str,
    text_column: &'static str,
}

fn text_spec(source_db: &str, table: &str, local_path: &str, has_path: bool) -> TextSpec {
    let spec = match table {
        "messages" => TextSpec {
            kind: "db_text",
            id_column: "id",
            text_table: "messages",
            text_column: "body",
        },
        "materials" => TextSpec {
            kind: "catalog_only",
            id_column: "id",
            text_table: "materials",
            text_column: "",
        },
        "references" => {
            if local_path.contains("references_fulltext") {
                TextSpec {
                    kind: "db_fulltext",
                    id_column: "reference_id",
                    text_table: "fulltext",
                    text_column: "content",
                }
            } else {
                TextSpec {
                    kind: "catalog_only",
                    id_column: "id",
                    text_table: "references",
                    text_column: "",
                }
            }
        }
        "articles" => {
            if local_path.contains("login-zazhi") || local_path.contains("dvd6/ddj") {
                TextSpec {
                    kind: "db_text",
                    id_column: "article_id",
                    text_table: "articles",
                    text_column: "body_text",
                }
            } else if matches!(source_db, "ddj" | "cuj" | "tpj" | "sa") {
                TextSpec {
                    kind: "bundle_text",
                    id_column: "article_id",
                    text_table: "jsonl",
                    text_column: "body",
                }
            } else {
                TextSpec {
                    kind: "unresolved",
                    id_column: "id",
                    text_table: "articles",
                    text_column: "",
                }
            }
        }
        "episodes" => TextSpec {
            kind: "catalog_only",
            id_column: "id",
            text_table: "episodes",
            text_column: "description",
        },
        "commits" => {
            if matches!(
                source_db,
                "freebsd.duckdb" | "netbsd.duckdb" | "openbsd.duckdb"
            ) {
                TextSpec {
                    kind: "catalog_only",
                    id_column: "commit_hash",
                    text_table: "commits",
                    text_column: "",
                }
            } else {
                TextSpec {
                    kind: "db_text",
                    id_column: "commit_hash",
                    text_table: "commits",
                    text_column: "message_body",
                }
            }
        }
        "tags" => TextSpec {
            kind: "catalog_only",
            id_column: "tag_name",
            text_table: "tags",
            text_column: "",
        },
        "contributors" => TextSpec {
            kind: "catalog_only",
            id_column: "id",
            text_table: "contributors",
            text_column: "",
        },
        "tech_features" => TextSpec {
            kind: "catalog_only",
            id_column: "id",
            text_table: "tech_features",
            text_column: "",
        },
        "timeline_events" => TextSpec {
            kind: "catalog_only",
            id_column: "id",
            text_table: "timeline_events",
            text_column: "",
        },
        "phoronix_bsd_news" => TextSpec {
            kind: "catalog_only",
            id_column: "id",
            text_table: "phoronix_bsd_news",
            text_column: "",
        },
        _ => TextSpec {
            kind: "unresolved",
            id_column: "id",
            text_table: "",
            text_column: "",
        },
    };
    if !has_path && spec.kind != "catalog_only" {
        return TextSpec {
            kind: "unresolved",
            id_column: spec.id_column,
            text_table: spec.text_table,
            text_column: spec.text_column,
        };
    }
    spec
}

fn run_map(root: &Path, write: bool, db: &Path) -> Result<()> {
    let rows = query_rows(db, inventory_sql())?;
    let registry = folder_registry(db, root)?;
    let index = build_file_index(root);
    let mut tsv = String::from(
        "source_db\tsource_table\tsource_type\trows\tlocal_path\tlocator_kind\tid_column\ttext_table\ttext_column\tstatus\tnote\n",
    );
    let mut kinds: HashMap<&str, i64> = HashMap::new();
    let mut unresolved: i64 = 0;
    let mut external_pending: i64 = 0;
    for row in &rows {
        let source_db = text_of(row, "source_db");
        let table = text_of(row, "source_table");
        let n = int_of(row, "rows");
        let path = resolve_path(root, &source_db, &registry, &index);
        let local = path
            .as_ref()
            .map(|p| relative_path(root, p))
            .unwrap_or_default();
        let spec = text_spec(&source_db, &table, &local, path.is_some());
        let (kind, note) = if spec.kind == "unresolved" {
            if path.is_some() {
                ("catalog_only", "declared_catalog_only")
            } else {
                ("external_pending", "missing_local_source")
            }
        } else if path.is_none() {
            ("external_pending", "path_not_found")
        } else if spec.kind == "bundle_text" {
            (spec.kind, "adapter_pending")
        } else {
            (spec.kind, "")
        };
        if kind == "unresolved" {
            unresolved += n;
        }
        if kind == "external_pending" {
            external_pending += n;
        }
        *kinds.entry(kind).or_insert(0) += n;
        tsv.push_str(&format!(
            "{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\n",
            source_db,
            table,
            text_of(row, "source_type"),
            n,
            local,
            kind,
            spec.id_column,
            spec.text_table,
            spec.text_column,
            kind,
            note
        ));
    }
    if write {
        let out = root.join(REGISTRY_REL);
        if let Some(parent) = out.parent() {
            fs::create_dir_all(parent)?;
        }
        fs::write(&out, tsv)?;
        println!(
            "[map] 已写 {}（{} 组；unresolved 行 {}；external_pending 行 {}）",
            out.display(),
            rows.len(),
            unresolved,
            external_pending
        );
    } else {
        println!(
            "[map] {} 组；unresolved 行 {}；external_pending 行 {}（未写盘）",
            rows.len(),
            unresolved,
            external_pending
        );
    }
    let mut summary: Vec<_> = kinds.into_iter().collect();
    summary.sort_by(|a, b| b.1.cmp(&a.1));
    for (kind, n) in summary {
        println!("  {kind}: {n}");
    }
    Ok(())
}

fn read_registry(root: &Path) -> Result<Vec<Vec<String>>> {
    let path = root.join(REGISTRY_REL);
    let text = fs::read_to_string(&path)
        .with_context(|| format!("读取 registry 失败：{}", path.display()))?;
    let mut rows = Vec::new();
    for (i, line) in text.lines().enumerate() {
        if i == 0 || line.trim().is_empty() {
            continue;
        }
        let fields: Vec<String> = line.split('\t').map(str::to_string).collect();
        if fields.len() < 10 {
            bail!("registry 第 {} 行列数不足：{}", i + 1, fields.len());
        }
        rows.push(fields);
    }
    Ok(rows)
}

fn run_apply(root: &Path, apply: bool, db: &Path) -> Result<()> {
    if !column_names(db, "raw_source")?
        .iter()
        .any(|c| c == "locator_kind")
    {
        bail!("raw_source 缺 locator_kind；先跑 raw prepare --apply");
    }
    let rows = read_registry(root)?;
    let mut sql = format!(
        "ATTACH {} AS target;\nUSE target;\nBEGIN;\n",
        quote_literal(&win_path(db))
    );
    for fields in &rows {
        let source_db = &fields[0];
        let source_table = &fields[1];
        let local_path = &fields[4];
        let kind = &fields[5];
        let text_column = &fields[8];
        let path_sql = if local_path.is_empty() {
            "NULL".to_string()
        } else {
            quote_literal(local_path)
        };
        let text_sql = if text_column.is_empty() {
            "NULL".to_string()
        } else {
            quote_literal(text_column)
        };
        sql.push_str(&format!(
            "UPDATE raw_source SET locator_kind = {}, local_path = {}, text_column = {} \
             WHERE coalesce(source_db, '<NULL>') = {} AND coalesce(source_table, '<NULL>') = {};\n",
            quote_literal(kind),
            path_sql,
            text_sql,
            quote_literal(source_db),
            quote_literal(source_table)
        ));
    }
    sql.push_str("COMMIT;\n");
    if !apply {
        println!(
            "[apply] dry-run：{} 条 UPDATE；示例：\n{}",
            rows.len(),
            sql.lines().take(8).collect::<Vec<_>>().join("\n")
        );
        println!("[apply] 加 --apply 才写库；执行前应有专项备份与 claimdb_guard");
        return Ok(());
    }
    run_sql_stdin(&sql, false).with_context(|| "raw apply 执行失败")?;
    println!(
        "[apply] 已写入 {} 组 locator 分类：{}",
        rows.len(),
        db.display()
    );
    Ok(())
}

fn text_expr(alias: &str, column: &str) -> String {
    match column {
        "body" => format!(
            "coalesce(nullif(trim({alias}{}), ''), {alias}{})",
            quote_ident("body"),
            quote_ident("subject")
        ),
        "message_body" => format!(
            "coalesce(nullif(trim({alias}{}), ''), {alias}{})",
            quote_ident("message_body"),
            quote_ident("message_subject")
        ),
        _ => format!("{alias}{}", quote_ident(column)),
    }
}

fn source_hashes(
    src_db: &Path,
    table: &str,
    id_column: &str,
    text_column: &str,
    ids: &[String],
) -> Result<HashMap<String, String>> {
    if ids.is_empty() {
        return Ok(HashMap::new());
    }
    let list = ids
        .iter()
        .map(|id| quote_literal(id))
        .collect::<Vec<_>>()
        .join(", ");
    let texpr = text_expr("", text_column);
    let sql = format!(
        "SET memory_limit='2GB'; SET threads=1;\n\
         SELECT CAST({} AS VARCHAR) AS k, sha256(CAST({} AS VARCHAR)) AS h \
         FROM {} WHERE regexp_replace(CAST({} AS VARCHAR), '[[:space:]]', '', 'g') IN ({}) \
           AND {} IS NOT NULL AND trim(CAST({} AS VARCHAR)) <> '';",
        quote_ident(id_column),
        texpr,
        quote_ident(table),
        quote_ident(id_column),
        list,
        texpr,
        texpr
    );
    let rows = query_rows(src_db, &sql)?;
    let mut out = HashMap::new();
    for row in rows {
        let k = text_of(&row, "k");
        let h = text_of(&row, "h");
        if !k.is_empty() && !h.is_empty() {
            out.insert(k, h);
        }
    }
    Ok(out)
}

fn target_local_pks(db: &Path, source_db: &str, source_table: &str) -> Result<Vec<String>> {
    let sql = format!(
        "SELECT regexp_replace(CAST(local_pk AS VARCHAR), '[[:space:]]', '', 'g') AS k FROM raw_source \
         WHERE coalesce(source_db, '<NULL>') = {} AND coalesce(source_table, '<NULL>') = {} \
           AND local_pk IS NOT NULL AND trim(CAST(local_pk AS VARCHAR)) <> '';",
        quote_literal(source_db),
        quote_literal(source_table)
    );
    let rows = query_rows(db, &sql)?;
    Ok(rows
        .iter()
        .map(|r| text_of(r, "k"))
        .filter(|k| !k.is_empty())
        .collect())
}

fn run_hash(root: &Path, apply: bool, offset: usize, limit: usize, db: &Path) -> Result<()> {
    let rows = read_registry(root)?;
    let candidates: Vec<&Vec<String>> = rows
        .iter()
        .filter(|f| {
            matches!(f[5].as_str(), "db_text" | "db_fulltext")
                && !f[4].is_empty()
                && !f[7].is_empty()
                && !f[8].is_empty()
        })
        .collect();
    let total = candidates.len();
    let batch: Vec<&Vec<String>> = candidates.into_iter().skip(offset).take(limit).collect();
    if batch.is_empty() {
        println!("[hash] offset={offset} 无待处理组；可哈希组总数 {total}");
        return Ok(());
    }
    let mut sql = format!(
        "ATTACH {} AS target;\nUSE target;\n",
        quote_literal(&win_path(db))
    );
    let mut skipped: Vec<&Vec<String>> = Vec::new();
    for f in &batch {
        let source_db = &f[0];
        let source_table = &f[1];
        let local_path = &f[4];
        let text_table = &f[7];
        let text_column = &f[8];
        let id_column = &f[6];
        let src = root.join(local_path);
        if !src.exists() {
            println!(
                "[hash] 源路径不存在，跳过：{}（{}）",
                source_db,
                src.display()
            );
            continue;
        }
        if fs::metadata(&src)
            .map(|m| m.len() > MAX_BULK_BYTES)
            .unwrap_or(false)
        {
            skipped.push(f);
            continue;
        }
        let texpr = text_expr("s.", text_column);
        sql.push_str(&format!(
            "ATTACH {} AS src (READ_ONLY);\n\
             UPDATE target.raw_source AS r\n\
             SET text_hash = sha256(CAST({} AS VARCHAR))\n\
             FROM src.{} AS s\n\
             WHERE coalesce(r.source_db, '<NULL>') = {}\n\
               AND coalesce(r.source_table, '<NULL>') = {}\n\
               AND regexp_replace(CAST(r.local_pk AS VARCHAR), '[[:space:]]', '', 'g') = regexp_replace(CAST(s.{} AS VARCHAR), '[[:space:]]', '', 'g')\n\
               AND {} IS NOT NULL AND trim(CAST({} AS VARCHAR)) <> '';\n\
             DETACH src;\n",
            quote_literal(&win_path(&src)),
            texpr,
            quote_ident(text_table),
            quote_literal(source_db),
            quote_literal(source_table),
            quote_ident(id_column),
            texpr,
            texpr
        ));
    }
    if !apply {
        println!(
            "[hash] dry-run：offset={offset}，本批 {} / {} 组；示例：\n{}",
            batch.len(),
            total,
            sql.lines().take(12).collect::<Vec<_>>().join("\n")
        );
        println!("[hash] 加 --apply 才写库；可重复执行同批以覆盖空值");
        return Ok(());
    }
    run_sql_stdin(&sql, false).with_context(|| "raw hash 执行失败")?;
    let mut large_updates = 0usize;
    if !skipped.is_empty() {
        let mut big = format!(
            "ATTACH {} AS target;\nUSE target;\nBEGIN;\n",
            quote_literal(&win_path(db))
        );
        for f in &skipped {
            let src = root.join(&f[4]);
            if fs::metadata(&src)
                .map(|m| m.len() > MAX_TARGETED_BYTES)
                .unwrap_or(false)
            {
                continue;
            }
            let pks = target_local_pks(db, &f[0], &f[1])?;
            let hashes = source_hashes(&root.join(&f[4]), &f[7], &f[6], &f[8], &pks)?;
            for (k, h) in hashes {
                large_updates += 1;
                big.push_str(&format!(
                    "UPDATE target.raw_source SET text_hash = {} \
                     WHERE coalesce(source_db, '<NULL>') = {} \
                       AND coalesce(source_table, '<NULL>') = {} \
                       AND regexp_replace(CAST(local_pk AS VARCHAR), '[[:space:]]', '', 'g') = {};\n",
                    quote_literal(&h),
                    quote_literal(&f[0]),
                    quote_literal(&f[1]),
                    quote_literal(&k)
                ));
            }
        }
        if large_updates > 0 {
            big.push_str("COMMIT;\n");
            run_sql_stdin(&big, false).with_context(|| "raw hash 大库补算失败")?;
        }
    }
    println!(
        "[hash] 已处理 offset={offset} 本批 {} / {} 组：{}",
        batch.len() - skipped.len(),
        total,
        db.display()
    );
    if !skipped.is_empty() {
        let names: Vec<&str> = skipped.iter().map(|f| f[0].as_str()).collect();
        println!(
            "[hash] 大库单组补算 {} 行：{}",
            large_updates,
            names.join("、")
        );
    }
    Ok(())
}

fn run_reconcile(root: &Path, apply: bool, db: &Path) -> Result<()> {
    let rows = read_registry(root)?;
    let mut sql = format!(
        "ATTACH {} AS target;\nUSE target;\nBEGIN;\n",
        quote_literal(&win_path(db))
    );
    let mut count = 0usize;
    for f in &rows {
        if f[1] != "references" || f[5] != "db_fulltext" || f[4].is_empty() {
            continue;
        }
        let src = root.join(&f[4]);
        sql.push_str(&format!(
            "ATTACH {} AS src (READ_ONLY);\n\
             UPDATE target.raw_source AS r\n\
             SET locator_kind = 'catalog_only', text_column = NULL\n\
             WHERE coalesce(r.source_db, '<NULL>') = {}\n\
               AND coalesce(r.source_table, '<NULL>') = 'references'\n\
               AND NOT EXISTS (\n\
                 SELECT 1 FROM src.fulltext AS s\n\
                 WHERE CAST(s.reference_id AS VARCHAR) = CAST(r.local_pk AS VARCHAR)\n\
                   AND s.content IS NOT NULL AND trim(s.content) <> ''\n\
               );\n\
             DETACH src;\n",
            quote_literal(&win_path(&src)),
            quote_literal(&f[0])
        ));
        count += 1;
    }
    sql.push_str("COMMIT;\n");
    if !apply {
        println!(
            "[reconcile] dry-run：{count} 个 references 组；示例：\n{}",
            sql.lines().take(10).collect::<Vec<_>>().join("\n")
        );
        return Ok(());
    }
    run_sql_stdin(&sql, false).with_context(|| "raw reconcile 执行失败")?;
    println!(
        "[reconcile] 已处理 {count} 个 references 组：{}",
        db.display()
    );
    Ok(())
}

fn run_declare(apply: bool, db: &Path) -> Result<()> {
    let sql = format!(
        "ATTACH {} AS target;\nUSE target;\nBEGIN;\n\
         UPDATE raw_source\n\
         SET locator_kind = 'catalog_only', text_column = NULL\n\
         WHERE locator_kind = 'db_text' AND text_hash IS NULL\n\
           AND source_table IN ('commits', 'tags');\n\
         COMMIT;\n",
        quote_literal(&win_path(db))
    );
    if !apply {
        println!("[declare] dry-run：把无 text_hash 的 commits/tags 行降为 catalog_only；\n{sql}");
        return Ok(());
    }
    run_sql_stdin(&sql, false).with_context(|| "raw declare 执行失败")?;
    println!(
        "[declare] 已声明 synthetic commits/tags 为 catalog_only：{}",
        db.display()
    );
    Ok(())
}

fn run_backfill(apply: bool, db: &Path) -> Result<()> {
    let sql = format!(
        "ATTACH {} AS target;\nUSE target;\nBEGIN;\n\
         UPDATE raw_source\n\
         SET content_hash = sha256(concat_ws('|',\n\
             coalesce(source_id, ''), coalesce(source_db, ''),\n\
             coalesce(source_table, ''), coalesce(cast(local_pk AS varchar), ''),\n\
             coalesce(title, '')))\n\
         WHERE content_hash IS NULL OR trim(content_hash) = '';\n\
         COMMIT;\n",
        quote_literal(&win_path(db))
    );
    if !apply {
        println!("[backfill] dry-run：为缺失 content_hash 的行补稳定行指纹；\n{sql}");
        return Ok(());
    }
    run_sql_stdin(&sql, false).with_context(|| "raw backfill 执行失败")?;
    println!("[backfill] 已补 content_hash：{}", db.display());
    Ok(())
}

fn run_verify(db: &Path, json: bool) -> Result<()> {
    let cols = column_names(db, "raw_source")?;
    let needed = [
        "locator_kind",
        "local_path",
        "text_column",
        "text_hash",
        "revision",
    ];
    let missing: Vec<&str> = needed
        .iter()
        .copied()
        .filter(|c| !cols.iter().any(|x| x == c))
        .collect();
    let history = table_exists(db, "raw_source_history")?;
    if !missing.is_empty() || !history {
        let msg = format!(
            "raw 层尚未迁移：缺列 [{}]，raw_source_history={}",
            missing.join(", "),
            history
        );
        if json {
            println!(
                "{}",
                serde_json::json!({"ok": false, "reason": msg, "missing": missing, "history": history})
            );
        } else {
            println!("[FAIL] {msg}");
        }
        return Ok(());
    }

    let sql = r#"
    SELECT count(*) AS n,
           count(*) FILTER (WHERE locator_kind IS NULL OR locator_kind = 'unresolved') AS unresolved,
           count(*) FILTER (WHERE locator_kind = 'catalog_only') AS catalog_only,
           count(*) FILTER (WHERE locator_kind = 'external_pending') AS external_pending,
           count(*) FILTER (WHERE text_hash IS NULL OR trim(text_hash) = '') AS no_text_hash,
           count(*) FILTER (WHERE content_hash IS NULL OR trim(content_hash) = '') AS no_content_hash,
           count(*) FILTER (WHERE local_path IS NULL OR trim(local_path) = '') AS no_local_path,
           count(*) FILTER (WHERE provenance_url IS NOT NULL AND trim(provenance_url) <> ''
                              AND (local_path IS NULL OR trim(local_path) = '')) AS url_only,
           count(*) FILTER (WHERE revision IS NULL) AS no_revision
    FROM raw_source
    "#;
    let rows = query_rows(db, sql)?;
    let row = rows.first().context("verify 查询无结果")?;
    let no_text_hash = int_of(row, "no_text_hash");
    let no_content_hash = int_of(row, "no_content_hash");
    let catalog_only = int_of(row, "catalog_only");
    let external_pending = int_of(row, "external_pending");
    let missing_text = (no_text_hash - catalog_only - external_pending).max(0);
    let no_local_path = int_of(row, "no_local_path");
    let unresolved = int_of(row, "unresolved");
    let url_only = int_of(row, "url_only");
    let no_revision = int_of(row, "no_revision");
    let ok = unresolved == 0
        && url_only == 0
        && no_revision == 0
        && missing_text == 0
        && no_content_hash == 0
        && no_local_path <= external_pending;
    let values = serde_json::json!({
        "ok": ok,
        "rows": int_of(row, "n"),
        "unresolved": unresolved,
        "catalog_only": catalog_only,
        "external_pending": external_pending,
        "no_text_hash": no_text_hash,
        "no_content_hash": no_content_hash,
        "missing_text": missing_text,
        "no_local_path": no_local_path,
        "url_only": url_only,
        "no_revision": no_revision,
    });
    if json {
        println!("{values}");
    } else {
        println!("[raw verify] {}", values);
    }
    if !ok {
        bail!(
            "raw verify 未达 T17 门槛：unresolved={unresolved}，missing_text={missing_text}，no_content_hash={no_content_hash}，url_only={url_only}，no_local_path={no_local_path}，no_revision={no_revision}"
        );
    }
    Ok(())
}

fn prepare_sql(cols: &[String], history: bool) -> String {
    let mut sql = String::from("BEGIN;\n");
    let add = |sql: &mut String, name: &str, ty: &str| {
        if !cols.iter().any(|c| c == name) {
            sql.push_str(&format!("ALTER TABLE raw_source ADD COLUMN {name} {ty};\n"));
        }
    };
    add(&mut sql, "locator_kind", "VARCHAR");
    add(&mut sql, "local_path", "VARCHAR");
    add(&mut sql, "text_column", "VARCHAR");
    add(&mut sql, "text_hash", "VARCHAR");
    add(&mut sql, "revision", "BIGINT DEFAULT 1");
    if !history {
        sql.push_str(
            "CREATE TABLE raw_source_history (\n\
             history_id BIGINT PRIMARY KEY,\n\
             source_id VARCHAR NOT NULL,\n\
             revision BIGINT NOT NULL,\n\
             old_content_hash VARCHAR,\n\
             new_content_hash VARCHAR,\n\
             old_text_hash VARCHAR,\n\
             new_text_hash VARCHAR,\n\
             changed_fields VARCHAR,\n\
             reason VARCHAR NOT NULL,\n\
             actor VARCHAR NOT NULL,\n\
             batch_id VARCHAR NOT NULL,\n\
             \"at\" TIMESTAMP DEFAULT current_timestamp\n\
             );\n\
             CREATE SEQUENCE IF NOT EXISTS raw_source_history_seq START 1;\n",
        );
    }
    sql.push_str("UPDATE raw_source SET revision = 1 WHERE revision IS NULL;\nCOMMIT;\n");
    sql
}

fn run_prepare(db: &Path, apply: bool) -> Result<()> {    let cols = column_names(db, "raw_source")?;
    let history = table_exists(db, "raw_source_history")?;
    let body = prepare_sql(&cols, history);
    let sql = format!(
        "ATTACH {} AS target;\nUSE target;\n{}",
        quote_literal(&win_path(db)),
        body
    );
    if !apply {
        println!("[prepare] dry-run SQL：\n{sql}");
        println!("[prepare] 加 --apply 才执行；执行前应完成专项备份与 claimdb_guard");
        return Ok(());
    }
    run_sql_stdin(&sql, false)
        .with_context(|| format!("raw prepare 执行失败：{}", db.display()))?;
    println!("[prepare] 已迁移：{}", db.display());
    Ok(())
}

/// raw_source 可变字段白名单（原文修正／字段补全面；结构列与主键不可 mutate）
const MUTABLE_FIELDS: &[&str] = &[
    "title",
    "author",
    "provenance_url",
    "provenance_commit",
    "local_path",
    "text_column",
    "locator_kind",
    "text_hash",
    "content_hash",
    "source_date",
    "date_precision",
];

fn parse_sets(sets: &[String]) -> Result<Vec<(String, String)>> {
    if sets.is_empty() {
        bail!("mutate 需至少一个 --set field=value");
    }
    let mut out = Vec::new();
    for item in sets {
        let (k, v) = item
            .split_once('=')
            .with_context(|| format!("--set 需 field=value：{item}"))?;
        if !MUTABLE_FIELDS.contains(&k) {
            bail!(
                "字段不在白名单：{k}（允许：{}）",
                MUTABLE_FIELDS.join("、")
            );
        }
        out.push((k.to_string(), v.to_string()));
    }
    Ok(out)
}

fn opt_lit(v: Option<&str>) -> String {
    match v {
        Some(s) => quote_literal(s),
        None => "NULL".to_string(),
    }
}

fn raw_row(db: &Path, source_id: &str) -> Result<Value> {
    let sql = format!(
        "SELECT source_id, source_db, source_table, local_pk, locator_kind, \
         content_hash, text_hash, revision FROM raw_source WHERE source_id = {};",
        quote_literal(source_id)
    );
    query_rows(db, &sql)?
        .into_iter()
        .next()
        .with_context(|| format!("raw_source 无 source_id={source_id}"))
}

fn history_sql(
    source_id: &str,
    revision: i64,
    old_content: Option<&str>,
    new_content: Option<&str>,
    old_text: Option<&str>,
    new_text: Option<&str>,
    changed: &str,
    reason: &str,
    actor: &str,
    batch: &str,
) -> String {
    format!(
        "INSERT INTO raw_source_history (history_id, source_id, revision, \
         old_content_hash, new_content_hash, old_text_hash, new_text_hash, \
         changed_fields, reason, actor, batch_id)\n\
         VALUES (nextval('raw_source_history_seq'), {}, {}, {}, {}, {}, {}, {}, {}, {}, {});\n",
        quote_literal(source_id),
        revision,
        opt_lit(old_content),
        opt_lit(new_content),
        opt_lit(old_text),
        opt_lit(new_text),
        quote_literal(changed),
        quote_literal(reason),
        quote_literal(actor),
        quote_literal(batch)
    )
}

fn str_field(row: &Value, key: &str) -> Option<String> {
    row.get(key).and_then(Value::as_str).map(str::to_string)
}

fn run_mutate(
    apply: bool,
    source_id: &str,
    sets: &[String],
    reason: &str,
    actor: &str,
    batch: &str,
    db: &Path,
) -> Result<()> {
    let fields = parse_sets(sets)?;
    let row = raw_row(db, source_id)?;
    let old_content = str_field(&row, "content_hash");
    let old_text = str_field(&row, "text_hash");
    let revision = int_of(&row, "revision") + 1;
    let new_content = fields
        .iter()
        .find(|(k, _)| k == "content_hash")
        .map(|(_, v)| v.clone())
        .or_else(|| old_content.clone());
    let new_text = fields
        .iter()
        .find(|(k, _)| k == "text_hash")
        .map(|(_, v)| v.clone())
        .or_else(|| old_text.clone());
    let changed = fields
        .iter()
        .map(|(k, _)| k.as_str())
        .collect::<Vec<_>>()
        .join(",");
    let assigns = fields
        .iter()
        .map(|(k, v)| format!("{} = {}", quote_ident(k), quote_literal(v)))
        .collect::<Vec<_>>()
        .join(", ");
    let mut sql = format!(
        "ATTACH {} AS target;\nUSE target;\nBEGIN;\n\
         UPDATE raw_source SET {assigns}, revision = {revision}, \
         updated_at = strftime(now(), '%Y-%m-%d %H:%M:%S') WHERE source_id = {sid};\n",
        quote_literal(&win_path(db)),
        sid = quote_literal(source_id)
    );
    sql.push_str(&history_sql(
        source_id,
        revision,
        old_content.as_deref(),
        new_content.as_deref(),
        old_text.as_deref(),
        new_text.as_deref(),
        &changed,
        reason,
        actor,
        batch,
    ));
    sql.push_str("COMMIT;\n");
    if !apply {
        println!("[mutate] dry-run：{source_id} → revision {revision}，字段 {changed}\n{sql}");
        println!("[mutate] 加 --apply 才写库；执行前应有专项备份与 dbtool audit guard");
        return Ok(());
    }
    run_sql_stdin(&sql, false).with_context(|| "raw mutate 执行失败")?;
    println!("[mutate] 已修订 {source_id} → revision {revision}（字段 {changed}）");
    Ok(())
}

fn run_reingest(
    root: &Path,
    apply: bool,
    source_id: &str,
    reason: &str,
    actor: &str,
    batch: &str,
    db: &Path,
) -> Result<()> {
    let row = raw_row(db, source_id)?;
    let kind = str_field(&row, "locator_kind").unwrap_or_default();
    if !matches!(kind.as_str(), "db_text" | "db_fulltext") {
        bail!("reingest 只适用于 db_text／db_fulltext，当前 {source_id} 为 {kind}");
    }
    let source_db = str_field(&row, "source_db").unwrap_or_default();
    let source_table = str_field(&row, "source_table").unwrap_or_default();
    let local_pk = str_field(&row, "local_pk").unwrap_or_default();
    let old_text = str_field(&row, "text_hash");
    let revision = int_of(&row, "revision") + 1;
    let registry = read_registry(root)?;
    let entry = registry
        .iter()
        .find(|f| f[0] == source_db && f[1] == source_table)
        .with_context(|| format!("registry 无 {source_db} / {source_table}"))?;
    let src = root.join(&entry[4]);
    let key: String = local_pk.chars().filter(|c| !c.is_whitespace()).collect();
    let hashes = source_hashes(&src, &entry[7], &entry[6], &entry[8], &[key.clone()])?;
    let new_text = hashes
        .get(&key)
        .with_context(|| format!("本地源无该行文本：{} / {key}", src.display()))?
        .clone();
    if old_text.as_deref() == Some(new_text.as_str()) {
        println!("[reingest] {source_id} 文本哈希未变（{new_text}），无需修订");
        return Ok(());
    }
    let mut sql = format!(
        "ATTACH {} AS target;\nUSE target;\nBEGIN;\n\
         UPDATE raw_source SET text_hash = {}, revision = {revision}, \
         updated_at = strftime(now(), '%Y-%m-%d %H:%M:%S') WHERE source_id = {};\n",
        quote_literal(&win_path(db)),
        quote_literal(&new_text),
        quote_literal(source_id)
    );
    sql.push_str(&history_sql(
        source_id,
        revision,
        None,
        None,
        old_text.as_deref(),
        Some(&new_text),
        "text_hash",
        reason,
        actor,
        batch,
    ));
    sql.push_str("COMMIT;\n");
    if !apply {
        println!("[reingest] dry-run：{source_id} → revision {revision}，text_hash {old_text:?} → {new_text}\n{sql}");
        return Ok(());
    }
    run_sql_stdin(&sql, false).with_context(|| "raw reingest 执行失败")?;
    println!("[reingest] 已重抽取 {source_id} → revision {revision}（text_hash {new_text}）");
    Ok(())
}

fn run_rollback(
    apply: bool,
    source_id: &str,
    to_revision: Option<i64>,
    reason: &str,
    actor: &str,
    batch: &str,
    db: &Path,
) -> Result<()> {
    let row = raw_row(db, source_id)?;
    let old_content = str_field(&row, "content_hash");
    let old_text = str_field(&row, "text_hash");
    let revision = int_of(&row, "revision") + 1;
    let history_filter = match to_revision {
        Some(r) => format!("AND revision = {r}"),
        None => String::new(),
    };
    let hist_sql = format!(
        "SELECT revision, old_content_hash, old_text_hash FROM raw_source_history \
         WHERE source_id = {} {history_filter} ORDER BY history_id DESC LIMIT 1;",
        quote_literal(source_id)
    );
    let hist = query_rows(db, &hist_sql)?
        .into_iter()
        .next()
        .with_context(|| format!("无历史可回滚：{source_id}（to_revision={to_revision:?}）"))?;
    let target_rev = int_of(&hist, "revision");
    let restore_content = str_field(&hist, "old_content_hash");
    let restore_text = str_field(&hist, "old_text_hash");
    let mut sets = String::new();
    if let Some(v) = &restore_content {
        sets.push_str(&format!("content_hash = {}, ", quote_literal(v)));
    }
    if let Some(v) = &restore_text {
        sets.push_str(&format!("text_hash = {}, ", quote_literal(v)));
    }
    if sets.is_empty() {
        bail!("历史 revision {target_rev} 无旧哈希可回滚");
    }
    let mut sql = format!(
        "ATTACH {} AS target;\nUSE target;\nBEGIN;\n\
         UPDATE raw_source SET {sets}revision = {revision}, \
         updated_at = strftime(now(), '%Y-%m-%d %H:%M:%S') WHERE source_id = {};\n",
        quote_literal(&win_path(db)),
        quote_literal(source_id)
    );
    sql.push_str(&history_sql(
        source_id,
        revision,
        old_content.as_deref(),
        restore_content.as_deref(),
        old_text.as_deref(),
        restore_text.as_deref(),
        "rollback",
        reason,
        actor,
        batch,
    ));
    sql.push_str("COMMIT;\n");
    if !apply {
        println!(
            "[rollback] dry-run：{source_id} 回到 revision {target_rev} 的旧哈希 → 新 revision {revision}\n{sql}"
        );
        return Ok(());
    }
    run_sql_stdin(&sql, false).with_context(|| "raw rollback 执行失败")?;
    println!("[rollback] 已回滚 {source_id}（源 revision {target_rev}）→ revision {revision}");
    Ok(())
}

pub fn run(root: &Path, cmd: Cmd) -> Result<()> {
    match cmd {
        Cmd::Inventory { write, db } => {
            let db = claims_path(root, db.as_ref());
            run_inventory(root, write, &db)
        }
        Cmd::Map { write, db } => {
            let db = claims_path(root, db.as_ref());
            run_map(root, write, &db)
        }
        Cmd::Apply { apply, db } => {
            let db = claims_path(root, db.as_ref());
            run_apply(root, apply, &db)
        }
        Cmd::Hash {
            apply,
            offset,
            limit,
            db,
        } => {
            let db = claims_path(root, db.as_ref());
            run_hash(root, apply, offset, limit, &db)
        }
        Cmd::Reconcile { apply, db } => {
            let db = claims_path(root, db.as_ref());
            run_reconcile(root, apply, &db)
        }
        Cmd::Declare { apply, db } => {
            let db = claims_path(root, db.as_ref());
            run_declare(apply, &db)
        }
        Cmd::Backfill { apply, db } => {
            let db = claims_path(root, db.as_ref());
            run_backfill(apply, &db)
        }
        Cmd::Verify { json, db } => {
            let db = claims_path(root, db.as_ref());
            run_verify(&db, json)
        }
        Cmd::Prepare { apply, db } => {
            let db = claims_path(root, db.as_ref());
            run_prepare(&db, apply)
        }
        Cmd::Mutate {
            source_id,
            sets,
            reason,
            actor,
            batch,
            apply,
            db,
        } => {
            let db = claims_path(root, db.as_ref());
            run_mutate(apply, &source_id, &sets, &reason, &actor, &batch, &db)
        }
        Cmd::Reingest {
            source_id,
            reason,
            actor,
            batch,
            apply,
            db,
        } => {
            let db = claims_path(root, db.as_ref());
            run_reingest(root, apply, &source_id, &reason, &actor, &batch, &db)
        }
        Cmd::Rollback {
            source_id,
            to_revision,
            reason,
            actor,
            batch,
            apply,
            db,
        } => {
            let db = claims_path(root, db.as_ref());
            run_rollback(
                apply,
                &source_id,
                to_revision,
                &reason,
                &actor,
                &batch,
                &db,
            )
        }
    }
}
