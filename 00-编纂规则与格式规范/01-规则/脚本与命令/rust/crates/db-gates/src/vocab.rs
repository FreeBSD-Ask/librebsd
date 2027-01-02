use crate::model::{ColumnMeta, Finding, TableMeta, VocabRow};

/// 词表门禁：枚举列取值 ⊆ `ref_code_value。映射按` `list_id` == 业务列名。
#[must_use]
pub fn audit_vocab(
    db: &str,
    _tables: &[TableMeta],
    _cols: &[ColumnMeta],
    rows: &[VocabRow],
) -> Vec<Finding> {
    rows.iter()
        .filter(|r| !r.bad_values.is_empty())
        .map(|r| {
            Finding::fail(
                db,
                &r.table,
                &r.column,
                "VOCAB_OUT_OF_LIST",
                &format!("list_id={} 越界值：{}", r.list_id, r.bad_values.join("、")),
            )
        })
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn out_of_list_fails() {
        let rows = vec![VocabRow {
            table: "t".into(),
            column: "level".into(),
            list_id: "level".into(),
            bad_values: vec!["L9".into()],
        }];
        let out = audit_vocab("db", &[], &[], &rows);
        assert_eq!(out.len(), 1);
        assert_eq!(
            out.first().expect("vocab finding").code,
            "VOCAB_OUT_OF_LIST"
        );
    }

    #[test]
    fn in_list_passes() {
        let rows = vec![VocabRow {
            table: "t".into(),
            column: "level".into(),
            list_id: "level".into(),
            bad_values: Vec::new(),
        }];
        assert!(audit_vocab("db", &[], &[], &rows).is_empty());
    }
}
