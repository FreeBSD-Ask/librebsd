"""Comprehensive database audit for 05-卷册大纲/目录 plan enhancement.

Audits functional DuckDBs + code repo DuckDBs + mail merge DuckDBs.
Reports: table counts, row counts, schema alignment with 06号文 design.
"""
import pathlib
import duckdb
import os
import json
import csv
import sys
BASE = 'd:\\librebsd'
BASELINE_NAME = 'duckdb-version-baseline.txt'

def _baseline_path():
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), BASELINE_NAME)

def baseline_expected_version():
    """读取版本基线的期望 duckdb 版本（`版本锁定：duckdb==<版本>`）；不可读返 None。"""
    try:
        with pathlib.Path(_baseline_path()).open(encoding='utf-8') as f:
            for line in f:
                s = line.strip()
                if s.startswith('版本锁定'):
                    idx = s.find('duckdb==')
                    if idx < 0:
                        return None
                    return s[idx + len('duckdb=='):].strip() or None
    except OSError:
        return None
    return None

def require_duckdb_version(skip=False):
    """启动版本探测：与基线一致方继续；不一致返回 2（--skip-version-check 放行）。"""
    if skip:
        print('[INFO] duckdb 版本探测已跳过（--skip-version-check）')
        return 0
    actual = getattr(duckdb, '__version__', 'unknown')
    expected = baseline_expected_version()
    fp = _baseline_path()
    if not expected:
        print('[FAIL] 版本基线不可读或缺“版本锁定：duckdb==<版本>”行：{}'.format(fp))
        print('       实际 duckdb=={}；基线修复前如需继续，用 --skip-version-check。'.format(actual))
        return 2
    if actual != expected:
        print('[FAIL] duckdb 版本不一致：实际 {}／期望 {}（基线 {}）'.format(actual, expected, fp))
        print('       混版本会使存储格式（v64／v69）与判据假设分裂；确认后重装或经 ADR 变更基线。')
        return 2
    print('[INFO] duckdb 版本 {} 与基线一致（{}）'.format(actual, fp))
    return 0
FUNCTIONAL_DBS = [('changelog', '01-项目管理\\00-变更记录\\changelog.duckdb'), ('sacred_sources', '02-sacred源材料\\sacred_sources.duckdb'), ('phoronix_news', '03-原始史料库\\01-代码仓库史料\\01-数据库本体\\phoronix_news.duckdb'), ('资料数据库', '03-原始史料库\\01-代码仓库史料\\01-数据库本体\\资料数据库.duckdb'), ('bsdnow_podcast', '03-原始史料库\\14-播客史料\\bsdnow_podcast.duckdb'), ('bsd_podcasts_external', '03-原始史料库\\14-播客史料\\bsd_podcasts_external.duckdb'), ('original_sources', '03-原始史料库\\original_sources.duckdb'), ('tuhs_wiki', '03-原始史料库\\16-TUHS-Wiki史料\\tuhs_wiki.duckdb'), ('research_notes', '04-现代研究文献\\research_notes.duckdb'), ('historical_claims', '04-现代研究文献\\historical_claims.duckdb'), ('causal_graph', '04-现代研究文献\\causal_graph.duckdb'), ('references_fulltext', '04-现代研究文献\\05-参考文献全文数据库\\references_fulltext.duckdb'), ('doubts_standalone', '04-现代研究文献\\06-存疑数据库\\doubts_standalone.duckdb'), ('fact_checks', '07-事实核查记录\\fact_checks.duckdb'), ('review_reports', '08-核查报告与多轮复核\\review_reports.duckdb'), ('cross_indexes', '10-交叉索引\\cross_indexes.duckdb'), ('metadata_interfaces', '11-元数据接口\\metadata_interfaces.duckdb')]
CODE_REPO_DBS = [('freebsd', '03-原始史料库\\01-代码仓库史料\\02-FreeBSD\\db\\duckdb\\freebsd.duckdb'), ('netbsd', '03-原始史料库\\01-代码仓库史料\\03-NetBSD\\db\\duckdb\\netbsd.duckdb'), ('openbsd', '03-原始史料库\\01-代码仓库史料\\04-OpenBSD\\db\\duckdb\\openbsd.duckdb'), ('dragonfly', '03-原始史料库\\01-代码仓库史料\\05-DragonFlyBSD\\db\\duckdb\\dragonfly.duckdb'), ('openzfs', '03-原始史料库\\01-代码仓库史料\\06-OpenZFS\\db\\duckdb\\openzfs.duckdb'), ('bsd-derivatives', '03-原始史料库\\01-代码仓库史料\\07-BSD衍生项目\\db\\duckdb\\bsd-derivatives.duckdb'), ('illumos-gate', '03-原始史料库\\01-代码仓库史料\\08-跨项目对比\\db\\duckdb\\illumos-gate.duckdb'), ('openssh-apple', '03-原始史料库\\01-代码仓库史料\\08-跨项目对比\\db\\duckdb\\openssh-apple.duckdb'), ('openssh', '03-原始史料库\\01-代码仓库史料\\08-跨项目对比\\db\\duckdb\\openssh.duckdb'), ('darwin', '03-原始史料库\\01-代码仓库史料\\09-Darwin\\db\\duckdb\\darwin.duckdb'), ('linux-kernel', '03-原始史料库\\01-代码仓库史料\\10-LinuxKernel\\db\\duckdb\\linux-kernel.duckdb')]
MAIL_MERGE_DBS = [('openbsd_mail', '03-原始史料库\\11-邮件列表史料\\03-openbsd\\duckdb\\openbsd_mail.duckdb'), ('dragonfly_mail', '03-原始史料库\\11-邮件列表史料\\04-dragonfly\\duckdb\\dragonfly_mail.duckdb'), ('other-bsd_mail', '03-原始史料库\\11-邮件列表史料\\06-other-bsd\\duckdb\\other-bsd_mail.duckdb'), ('usenet_mail', '03-原始史料库\\11-邮件列表史料\\07-usenet\\duckdb\\usenet_mail.duckdb')]

def audit_db(name, rel_path, label):
    full_path = os.path.join(BASE, rel_path)
    if not os.path.exists(full_path):
        return {'name': name, 'label': label, 'exists': False, 'error': 'file not found'}
    try:
        con = duckdb.connect(full_path, read_only=True)
        tables = con.execute("SELECT table_name FROM information_schema.tables WHERE table_schema='main' ORDER BY table_name").fetchall()
        table_names = [t[0] for t in tables]
        total_rows = 0
        table_details = []
        for tname in table_names:
            try:
                rc = con.execute('SELECT COUNT(*) FROM "{}"').fetchone()[0]
                total_rows += rc
                table_details.append({'table': tname, 'rows': rc})
            except Exception:
                table_details.append({'table': tname, 'rows': 'error'})
        try:
            _tags = con.execute('SELECT tags FROM duckdb_databases() WHERE database_name = current_database()').fetchone()[0]
            storage_version = dict(_tags).get('storage_version') if _tags else 'unknown'
        except Exception:
            storage_version = 'unknown'
        size = os.path.getsize(full_path)
        con.close()
        return {'name': name, 'label': label, 'exists': True, 'size_mb': round(size / 1048576, 1), 'storage_version': storage_version, 'table_count': len(table_names), 'total_rows': total_rows, 'tables': table_details}
    except Exception as e:
        return {'name': name, 'label': label, 'exists': True, 'error': str(e)[:150]}
_rc = require_duckdb_version('--skip-version-check' in sys.argv)
if _rc:
    sys.exit(_rc)
results = []
for name, path in FUNCTIONAL_DBS:
    results.append(audit_db(name, path, 'functional'))
for name, path in CODE_REPO_DBS:
    results.append(audit_db(name, path, 'code_repo'))
for name, path in MAIL_MERGE_DBS:
    results.append(audit_db(name, path, 'mail_merge'))
print('=' * 80)
print('DATABASE AUDIT REPORT')
print('=' * 80)
for label, title in [('functional', '12+ Functional DBs'), ('code_repo', '11 Code Repo DBs'), ('mail_merge', '4 Mail Merge DBs')]:
    group = [r for r in results if r['label'] == label]
    print('\n--- {} ({} total) ---')
    print('{} {} {} {} {} {}')
    print('-' * 90)
    for r in group:
        if r.get('error'):
            print('{} {} {} {} {} {} {}')
        else:
            print('{} {} {} {} {} {}')
_buckets = {}
for r in results:
    if r.get('exists') and (not r.get('error')):
        _buckets.setdefault(r['storage_version'], []).append(r['name'])
print('\n--- Storage Version Distribution ---')
for _v, _names in sorted(_buckets.items()):
    print('  {} {} 库  {}')
key_dbs = ['historical_claims', 'causal_graph', 'original_sources', 'research_notes', 'cross_indexes', 'metadata_interfaces', 'review_reports', 'fact_checks', 'doubts_standalone', 'references_fulltext', 'sacred_sources', 'changelog']
print('\n' + '=' * 80)
print('KEY DB TABLE DETAILS')
print('=' * 80)
for r in results:
    if r['name'] in key_dbs and r.get('tables'):
        print('\n{} ({} tables, {} rows, {} MB):')
        for t in r['tables']:
            print('  {} {} rows')
print('\n' + '=' * 80)
print('HISTORICAL_CLAIMS SCHEMA vs 06号文 DESIGN')
print('=' * 80)
hc = [r for r in results if r['name'] == 'historical_claims']
if hc and hc[0].get('tables'):
    actual_tables = {t['table'] for t in hc[0]['tables']}
    design_tables = {'raw_source', 'evidence', 'claim', 'entity', 'chapter', 'source_chapter', 'source_period', 'source_independence', 'evidence_entity', 'claim_evidence', 'claim_entity', 'claim_relation', 'claim_period', 'entity_relation', 'entity_relation_type', 'entity_type_class', 'controlled_vocab', 'historical_period', 'controversy', 'controversy_position', 'interpretation', 'interp_claim', 'interp_evidence', 'narrative_unit', 'narrative_citation', 'consistency_rule', 'consistency_check', 'provenance_history', 'wording_gate_rule', 'cross_ref', 'schema_meta', 'update_log'}
    missing = design_tables - actual_tables
    extra = actual_tables - design_tables
    matching = design_tables & actual_tables
    print('  Design tables: {}')
    print('  Actual tables: {}')
    print('  Matching: {}')
    print('  Missing from design: {} - {}')
    print('  Extra (not in design): {} - {}')
print('\n' + '=' * 80)
print('CAUSAL_GRAPH SCHEMA')
print('=' * 80)
cg = [r for r in results if r['name'] == 'causal_graph']
if cg and cg[0].get('tables'):
    print('  Tables: {}, Rows: {}')
    for t in cg[0]['tables']:
        print('  {} {} rows')
print('\n' + '=' * 80)
print('SUMMARY')
print('=' * 80)
existing = [r for r in results if r.get('exists') and (not r.get('error'))]
missing = [r for r in results if not r.get('exists')]
errored = [r for r in results if r.get('error') and r.get('exists')]
total_size = sum((r['size_mb'] for r in existing))
total_tables = sum((r['table_count'] for r in existing))
total_rows = sum((r['total_rows'] for r in existing))
print('  Total DBs audited: {}')
print('  Existing: {}, Missing: {}, Errored: {}')
print('  Total size: {} MB ({} GB)')
print('  Total tables: {}')
print('  Total rows: {}')