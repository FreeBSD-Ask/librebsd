use anyhow::Result;
use db_gates::{ColumnMeta, ConstraintMeta, TableMeta};
use std::path::Path;

use crate::duck::query_rows;

pub struct Catalog {
    pub tables: Vec<TableMeta>,
    pub cols: Vec<ColumnMeta>,
    pub constraints: Vec<ConstraintMeta>,
}

pub fn load(db: &Path) -> Result<Catalog> {
    let table_rows = query_rows(
        db,
        "SELECT table_name, comment FROM duckdb_tables() WHERE schema_name='main' ORDER BY 1",
    )?;
    let tables = table_rows
        .iter()
        .filter_map(|r| {
            Some(TableMeta {
                name: r.get("table_name")?.as_str()?.to_string(),
                comment: r
                    .get("comment")
                    .and_then(|c| c.as_str())
                    .map(str::to_string),
            })
        })
        .collect();

    let col_rows = query_rows(
        db,
        "SELECT c.table_name, c.column_name, c.data_type, c.is_nullable, c.comment \
         FROM duckdb_columns() c WHERE c.schema_name='main' \
         AND (c.table_name IN (SELECT table_name FROM duckdb_tables() WHERE schema_name='main') \
           OR c.table_name IN (SELECT view_name FROM duckdb_views() WHERE schema_name='main' AND NOT internal)) \
         ORDER BY c.table_name, c.column_index",
    )?;
    let cols = col_rows
        .iter()
        .filter_map(|r| {
            Some(ColumnMeta {
                table: r.get("table_name")?.as_str()?.to_string(),
                name: r.get("column_name")?.as_str()?.to_string(),
                data_type: r.get("data_type")?.as_str()?.to_string(),
                nullable: r
                    .get("is_nullable")
                    .and_then(serde_json::Value::as_bool)
                    .unwrap_or(true),
                comment: r
                    .get("comment")
                    .and_then(|c| c.as_str())
                    .map(str::to_string),
            })
        })
        .collect();
    let cons_rows = query_rows(
        db,
        "SELECT table_name, constraint_type, constraint_text FROM duckdb_constraints() \
         WHERE schema_name='main' ORDER BY table_name, constraint_type",
    )?;
    let constraints = cons_rows
        .iter()
        .filter_map(|r| {
            Some(ConstraintMeta {
                table: r.get("table_name")?.as_str()?.to_string(),
                constraint_type: r.get("constraint_type")?.as_str()?.to_string(),
                constraint_text: r.get("constraint_text")?.as_str()?.to_string(),
            })
        })
        .collect();
    Ok(Catalog {
        tables,
        cols,
        constraints,
    })
}
