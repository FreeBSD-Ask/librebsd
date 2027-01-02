use crate::model::{ColumnMeta, ConstraintMeta, ContractDoc, ContractTable, Finding, TableMeta};
use std::collections::{BTreeMap, BTreeSet};

fn actual_constraints(constraints: &[ConstraintMeta], table: &str) -> BTreeSet<String> {
    constraints
        .iter()
        .filter(|c| c.table == table)
        .map(|c| format!("{}|{}", c.constraint_type, c.constraint_text))
        .collect()
}

fn compare_constraints(
    db: &str,
    table: &str,
    constraints: &[ConstraintMeta],
    contract: &ContractTable,
    out: &mut Vec<Finding>,
) {
    let actual_set = actual_constraints(constraints, table);
    let contract_set: BTreeSet<String> = contract
        .constraints
        .iter()
        .map(|c| format!("{}|{}", c.constraint_type, c.constraint_text))
        .collect();
    for item in contract_set.difference(&actual_set) {
        out.push(Finding::fail(
            db,
            table,
            "",
            "SCHEMA_CONSTRAINT_MISSING",
            item,
        ));
    }
    for item in actual_set.difference(&contract_set) {
        out.push(Finding::fail(
            db,
            table,
            "",
            "SCHEMA_CONSTRAINT_EXTRA",
            item,
        ));
    }
}

/// schema 契约门禁：实际结构 == 契约；无未登记表／列／约束。
#[must_use]
pub fn audit_schema_contract(
    db: &str,
    tables: &[TableMeta],
    cols: &[ColumnMeta],
    constraints: &[ConstraintMeta],
    contract: Option<&ContractDoc>,
) -> Vec<Finding> {
    let Some(doc) = contract else {
        return vec![Finding::warn(
            db,
            "",
            "",
            "CONTRACT_MISSING",
            "未找到 contracts/<db>.json；先 dbtool contract --db <db> --write",
        )];
    };
    if doc.tables.is_empty() {
        return vec![Finding::warn(db, "", "", "CONTRACT_EMPTY", "契约无表")];
    }

    let actual_tables: BTreeSet<&str> = tables.iter().map(|t| t.name.as_str()).collect();
    let contract_tables: BTreeSet<&str> = doc.tables.iter().map(|t| t.name.as_str()).collect();
    let mut out = Vec::new();
    for t in contract_tables.difference(&actual_tables) {
        out.push(Finding::fail(
            db,
            t,
            "",
            "SCHEMA_TABLE_MISSING",
            "契约有、实际无",
        ));
    }
    for t in actual_tables.difference(&contract_tables) {
        out.push(Finding::fail(
            db,
            t,
            "",
            "SCHEMA_TABLE_EXTRA",
            "实际有、契约无",
        ));
    }

    for ct in &doc.tables {
        if !actual_tables.contains(ct.name.as_str()) {
            continue;
        }
        let mut actual_cols: BTreeMap<&str, &ColumnMeta> = BTreeMap::new();
        for c in cols.iter().filter(|c| c.table == ct.name) {
            actual_cols.insert(c.name.as_str(), c);
        }
        let contract_cols: BTreeSet<&str> = ct.columns.iter().map(|c| c.name.as_str()).collect();
        for cc in &ct.columns {
            let Some(ac) = actual_cols.get(cc.name.as_str()) else {
                out.push(Finding::fail(
                    db,
                    &ct.name,
                    &cc.name,
                    "SCHEMA_COLUMN_MISSING",
                    "契约有、实际无",
                ));
                continue;
            };
            let at = ac.data_type.to_uppercase();
            let et = cc.data_type.to_uppercase();
            if at != et {
                out.push(Finding::fail(
                    db,
                    &ct.name,
                    &cc.name,
                    "SCHEMA_TYPE_CHANGED",
                    &format!("{et} -> {at}"),
                ));
            }
            if ac.nullable != cc.nullable {
                out.push(Finding::fail(
                    db,
                    &ct.name,
                    &cc.name,
                    "SCHEMA_NULLABLE_CHANGED",
                    &format!("nullable {} -> {}", cc.nullable, ac.nullable),
                ));
            }
        }
        for name in actual_cols.keys() {
            if !contract_cols.contains(name) {
                out.push(Finding::fail(
                    db,
                    &ct.name,
                    name,
                    "SCHEMA_COLUMN_EXTRA",
                    "实际有、契约无",
                ));
            }
        }

        compare_constraints(db, &ct.name, constraints, ct, &mut out);
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::model::{ContractColumn, ContractConstraint, ContractTable};

    fn doc() -> ContractDoc {
        ContractDoc {
            tables: vec![ContractTable {
                name: "t".into(),
                columns: vec![ContractColumn {
                    name: "id".into(),
                    data_type: "VARCHAR".into(),
                    nullable: false,
                }],
                constraints: vec![ContractConstraint {
                    constraint_type: "PRIMARY KEY".into(),
                    constraint_text: "PRIMARY KEY (id)".into(),
                }],
            }],
        }
    }

    fn table() -> TableMeta {
        TableMeta {
            name: "t".into(),
            comment: None,
        }
    }

    fn col(ty: &str, nullable: bool) -> ColumnMeta {
        ColumnMeta {
            table: "t".into(),
            name: "id".into(),
            data_type: ty.into(),
            nullable,
            comment: None,
        }
    }

    fn cons() -> ConstraintMeta {
        ConstraintMeta {
            table: "t".into(),
            constraint_type: "PRIMARY KEY".into(),
            constraint_text: "PRIMARY KEY (id)".into(),
        }
    }

    #[test]
    fn matching_contract_passes() {
        let out = audit_schema_contract(
            "db",
            &[table()],
            &[col("VARCHAR", false)],
            &[cons()],
            Some(&doc()),
        );
        assert!(out.is_empty(), "{out:?}");
    }

    #[test]
    fn type_change_fails() {
        let out = audit_schema_contract(
            "db",
            &[table()],
            &[col("BIGINT", false)],
            &[cons()],
            Some(&doc()),
        );
        assert!(out.iter().any(|f| f.code == "SCHEMA_TYPE_CHANGED"));
    }

    #[test]
    fn missing_constraint_fails() {
        let out = audit_schema_contract(
            "db",
            &[table()],
            &[col("VARCHAR", false)],
            &[],
            Some(&doc()),
        );
        assert!(out.iter().any(|f| f.code == "SCHEMA_CONSTRAINT_MISSING"));
    }

    #[test]
    fn missing_contract_warns() {
        let out = audit_schema_contract("db", &[table()], &[col("VARCHAR", false)], &[], None);
        assert_eq!(out.len(), 1);
        assert_eq!(
            out.first().expect("contract finding").code,
            "CONTRACT_MISSING"
        );
    }
}
