"""apply_fixes.py — 大纲邮件素材审计·把 fix 类判定原地应用到宿主 .md（第4行摘要行替换）

原则：
- 只改 fix-format / fix-text 且给了「新摘要句」的条目；keep/remap/存疑/fix-db 不动文件
- 纪律串（「引用时按 …」起）从原第 4 行原样保留；**若新摘要句本身已含纪律串则整行替换**，
  不再拼接（否则纪律串重复——2026-09-29 实测已致 22 行落盘缺陷）；写前断言新行纪律串恰 1 次
- 定位双重校验：行号 + 锚点行内容 + 原摘要行内容三方匹配，任一不符即报错停机
- 单行换单行，文件总行数守恒；幂等（已含新句则跳过）
- 零写入不重写盘（幂等空跑不产生假 diff）；写回保留原文件的尾换行状态——
  无条件 `+ "\\n"` 会给原本不带尾换行的宿主补 1 字节，而本函数的行数守恒断言
  用 splitlines 计数会把那 1 字节掩盖掉（2026-10-12 b20 65.1、2026-10-13
  b21 65.9 各中招一次，均由差分门禁 G_D0 的 EOF 字节级断言查出）
- 写回走同目录临时件 + `os.replace` 原子替换（TD-016 D3）；放弃宿主行同时写
  stdout 与 stderr，函数末尾恒打印“写入／幂等跳过／放弃宿主”总计数（TD-016 D5）
用法：python apply_fixes.py <host1相对路径> <host2相对路径> ...
"""
import pathlib
import contextlib
import glob
import io
import json
import os
import re
import shutil
import sys
import tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from wo007_idempotency import atomic_write_bytes
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
JUD = os.path.join(ROOT, 'script', '_db_row_mining', 'audit_outline', 'judgements')
WORK = os.path.join(ROOT, 'script', '_db_row_mining', 'audit_outline', 'work')
OVER22 = os.path.join(WORK, '_over22_fix.json')
TAIL = '引用时按'
ALT_TAIL = '以上为邮件列表当事人'
TAG_ONLY = re.compile('^[【\\[（(][^】\\]）)]{1,24}[】\\]）)]$')
SEP_PK = re.compile('^-{3,}\\s*PK\\s*\\d+\\s*$')
MD_HEAD = re.compile('^#{1,6} ')
STRUCT_HEADS = ('####', '{', '〔')

def is_structural(s):
    """块内非摘要正文的结构性行。误把这些当「重复摘要」会把 DSLXC 族的合法写入整批拒掉
    ——实测 3,167 条 RISK 全部是来源标记独占行，另含 H 线 claim-id 溯源串
    （数据库分析发现｜L4｜…CL-RM-…｜批次 …）、机读台账块、编排注。"""
    if not s:
        return True
    if s.startswith('<!--') or s.startswith('**'):
        return True
    if TAG_ONLY.match(s) or SEP_PK.match(s) or MD_HEAD.match(s) or s.startswith(STRUCT_HEADS):
        return True
    if 'CL-RM-' in s or '批次 ' in s:
        return True
    return len(s) < 12

def load_judgements():
    jud = {}
    filenames = sorted(glob.glob(os.path.join(JUD, '*.jsonl')))
    fix_first = [f for f in filenames if 'b1fix_' in os.path.basename(f)]
    rest = [f for f in filenames if 'b1fix_' not in os.path.basename(f)]
    for f in rest + fix_first:
        for l in pathlib.Path(f).open(encoding='utf-8-sig'):
            if l.strip():
                try:
                    r = json.loads(l)
                except ValueError:
                    print('  ! 判读坏行跳过: {}', file=sys.stderr)
                    continue
                if '新摘要句' in r or r.get('判定') in ('fix-format', 'fix-text'):
                    jud[r['key']] = r
    return jud

def load_fetch():
    fetch = {}
    for f in glob.glob(os.path.join(WORK, '*.fetch.jsonl')):
        for l in pathlib.Path(f).open(encoding='utf-8-sig'):
            if l.strip():
                try:
                    r = json.loads(l)
                except ValueError:
                    continue
                fetch[r['key']] = r
    return fetch

def load_over22():
    """over22 覆盖表按「db|pk」复合键查找——pk 在各源库各自编号，裸 pk 键
    会把别的库/批次的改写稿安到本批同号块上（跨库污染）。"""
    over22 = {}
    if os.path.exists(OVER22):
        raw = json.load(pathlib.Path(OVER22).open(encoding='utf-8'))
        for k, v in raw.items():
            if '|' in k:
                over22[k] = v
            else:
                print('  ! over22 裸 pk 键已忽略（须 db|pk 复合键）: {}', file=sys.stderr)
    return over22

def _emit(line):
    """双流输出：同一句同时进 stdout 与 stderr（TD-016 D5，2026-10-22）。

    旧实现只在 `file=sys.stderr` 打印放弃宿主行，收口时按 stdout 采集的批次报告
    因而漏读整宿主停摆（H 线 30 单位“整宿主停摆”被漏报即此机制；工况见
    `script/_pilot_20261022/theory_pilot_h/PILOT.md` A5 与 F 线 PILOT §九）。
    两流内容一致：stderr 留明细、stdout 留可计数结论，管道分流采集亦不丢。
    """
    print(line)
    print(line, file=sys.stderr)

def main(hosts, dry_run=False):
    jud = load_judgements()
    fetch = load_fetch()
    over22 = load_over22()
    tot_apply = tot_skip = tot_abandon = 0
    for rel in hosts:
        path = os.path.join(ROOT, rel)
        with pathlib.Path(path).open('rb') as fbr:
            had_lf = fbr.read().endswith(b'\n')
        with pathlib.Path(path).open(encoding='utf-8', newline='') as fh:
            lines = fh.read().splitlines()
        orig_n = len(lines)
        n_apply = n_skip = n_err = 0
        for key, r in jud.items():
            if r.get('判定') == 'fix-db':
                continue
            if r.get('判定') in ('keep', 'remap', '存疑'):
                continue
            if not (r.get('新摘要句') or r.get('判定') in ('fix-format', 'fix-text')):
                continue
            db_pk = '|'.join(key.split('|')[:2])
            ns = over22.get(db_pk, '') or r.get('新摘要句') or ''
            if not ns:
                continue
            if '|' not in key or not key.endswith(rel):
                continue
            fb = fetch.get(key)
            if not fb:
                print('  ! 无 fetch 档案: {}', file=sys.stderr)
                n_err += 1
                continue
            ln = fb['line']
            if not isinstance(ln, int) or not 1 <= ln <= len(lines):
                print('  ! 锚点行越界: {} line {}（宿主仅 {} 行）', file=sys.stderr)
                n_err += 1
                continue
            if lines[ln - 1] != fb['anchor_line']:
                print('  ! 锚点行不匹配: {} line {}', file=sys.stderr)
                n_err += 1
                continue
            inline = fb.get('block_type') == 'inline' or not lines[ln - 1].lstrip().startswith('<!--')
            if inline:
                orig = lines[ln - 1]
                idx = orig.find('<!--')
                if idx > 0 and orig[idx - 1] == '`':
                    idx -= 1
                if idx >= 0:
                    tail = orig[idx:]
                    if ns.rstrip().endswith('`'):
                        ns = ns.rstrip()[:-1].rstrip()
                    lines[ln - 1] = ns.rstrip() + tail
                else:
                    lines[ln - 1] = ns
                n_apply += 1
                continue
            nxt = len(lines)
            for j in range(ln, len(lines)):
                if lines[j].lstrip().startswith('<!--'):
                    nxt = j
                    break
            hi = min(ln + 5, nxt)
            summ = (fb.get('summ_line') or '').strip()
            si = -1
            if summ:
                for j in range(ln, hi):
                    if lines[j].strip() == summ:
                        si = j
                        break
            if si < 0:
                for j in range(ln, hi):
                    if TAIL in lines[j]:
                        si = j
                        break
            if si < 0:
                for j in range(ln, hi):
                    if ALT_TAIL in lines[j]:
                        si = j
                        break
            if si < 0:
                print('  ! 摘要行（纪律串）未找到: {} line {}', file=sys.stderr)
                n_err += 1
                continue
            if summ and lines[si].strip() != summ and (TAIL not in lines[si]) and (ALT_TAIL not in lines[si]):
                print('  ! 摘要行落点与 fetch summ_line 不一致: {} line {}', file=sys.stderr)
                n_err += 1
                continue
            if summ and lines[si].strip() == summ:
                dup = -1
                for j in range(ln, si + 1):
                    if j == si:
                        continue
                    s = lines[j].strip()
                    if is_structural(s):
                        continue
                    if s == summ or TAIL in s or ALT_TAIL in s:
                        continue
                    dup = j
                    break
                if dup >= 0:
                    print('  ! 块内已有另一份摘要行，拒绝写入避免双重摘要: {} line {}', file=sys.stderr)
                    n_err += 1
                    continue
            tail = ''
            pos = lines[si].find(TAIL)
            if pos >= 0:
                tail = lines[si][pos:]
            else:
                pos = lines[si].find(ALT_TAIL)
                if pos >= 0:
                    tail = lines[si][pos:]
            if TAIL in ns or ALT_TAIL in ns:
                new_line = ns
            else:
                new_line = ns + tail
            if new_line == lines[si]:
                n_skip += 1
                continue
            for mk in (TAIL, ALT_TAIL):
                if mk == ALT_TAIL and TAIL in tail:
                    continue
                if mk in tail and new_line.count(mk) != 1:
                    print('  ! 纪律串出现 {} 次（须恰 1 次）: {}', file=sys.stderr)
                    n_err += 1
                    break
            lines[si] = new_line
            n_apply += 1
        if n_err:
            tot_abandon += 1
            if dry_run:
                _emit('{}: 有 {} 处错误，放弃宿主（dry-run 未写盘）')
            else:
                _emit('{}: 有 {} 处错误，放弃写盘')
            continue
        tot_apply += n_apply
        tot_skip += n_skip
        if dry_run:
            print('{}: 将写入 {} 条（dry-run 未写盘）｜ 幂等跳过 {} 条｜ 行数守恒 {}')
            continue
        if n_apply == 0:
            print('{}: 应用 {} ｜ 幂等跳过 {} ｜ 未写盘（行数守恒 {}）')
            continue
        atomic_write_bytes(path, ('\n'.join(lines) + ('\n' if had_lf else '')).encode('utf-8'))
        assert len(lines) == orig_n, '{} 行数漂移 {}->{}'
        print('{}: 应用 {} ｜ 幂等跳过 {} ｜ 行数守恒 {}｜尾换行={}')
    if dry_run:
        print('将写入 {} 条／幂等跳过 {} 条／放弃宿主 {} 个（dry-run 未写盘）')
    else:
        print('写入 {} 条／幂等跳过 {} 条／放弃宿主 {} 个')
    return (tot_apply, tot_skip, tot_abandon)
HOST_REL = '05-卷册大纲/sub/host.md'
ANCHOR_LINE = '<!-- ROW_MINE: freebsd.misc.100 -->'
OLD_SUMM = '原摘要正文，用于自测校验定位路径。引用时按原文核对。'
NEW_SUMM = '改写后的摘要正文，用于自测校验替换路径。引用时按原文核对。'
HOST_TEXT = '\n'.join([ANCHOR_LINE, '**证据等级：L3**', '（占位过渡行一）', OLD_SUMM, '（占位过渡行二）']) + '\n'
DRIFT_ANCHOR = '<!-- ROW_MINE: freebsd.misc.999 -->'

def _put(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if isinstance(data, str):
        data = data.encode('utf-8')
    with pathlib.Path(path).open('wb') as fh:
        fh.write(data)

def _read(path):
    with pathlib.Path(path).open('rb') as fh:
        return fh.read()

def _make_fixture(jud_rows, fetch=True, text=HOST_TEXT, anchor_line=ANCHOR_LINE):
    root = tempfile.mkdtemp(prefix='oaa_apply_selftest_')
    aud = os.path.join(root, 'script', '_db_row_mining', 'audit_outline')
    jud_dir, work = (os.path.join(aud, 'judgements'), os.path.join(aud, 'work'))
    _put(os.path.join(root, HOST_REL), text)
    _put(os.path.join(jud_dir, 'batch_test.jsonl'), ''.join((json.dumps(r, ensure_ascii=False) + '\n' for r in jud_rows)))
    if fetch:
        fb = {'key': 'freebsd|100|{}', 'block_type': 'block', 'level': 'L3', 'line': 1, 'anchor_line': anchor_line, 'summ_line': OLD_SUMM}
        _put(os.path.join(work, 't1.fetch.jsonl'), json.dumps(fb, ensure_ascii=False) + '\n')
    return root

def _run_fixture(root, dry_run=False):
    """跑一次 main()，**分别**捕获 stdout 与 stderr，返回 (stdout, stderr)。

    旧实现把两个流重定向进同一个 StringIO，结构上不可能检出“只进 stderr”的
    静默失败（TD-017 §九）；TD-016 D5 的放弃宿主漏读正是此类缺陷，故必须双缓。
    """
    global ROOT, JUD, WORK, OVER22
    saved = (ROOT, JUD, WORK, OVER22)
    out_buf, err_buf = (io.StringIO(), io.StringIO())
    try:
        ROOT = root
        JUD = os.path.join(root, 'script', '_db_row_mining', 'audit_outline', 'judgements')
        WORK = os.path.join(root, 'script', '_db_row_mining', 'audit_outline', 'work')
        OVER22 = os.path.join(WORK, '_over22_fix.json')
        with contextlib.redirect_stdout(out_buf), contextlib.redirect_stderr(err_buf):
            main([HOST_REL], dry_run)
    finally:
        ROOT, JUD, WORK, OVER22 = saved
    return (out_buf.getvalue(), err_buf.getvalue())

def _abandon_on_stdout(stdout_text, k):
    """双流判据：stdout 须有宿主级放弃句，且末尾总计恰为“放弃宿主 k 个”。

    这是本 selftest 的核心断言函数——正例用它判 PASS，负例用它判“回退实现须被
    识破”，故它对“放弃行只进 stderr”必须返回 False（不得写宽）。
    """
    host_line = '放弃写盘' in stdout_text or '放弃宿主（dry-run 未写盘）' in stdout_text
    return host_line and '放弃宿主 {} 个' in stdout_text

def selftest():
    print('== apply_fixes --selftest（系统临时目录夹具）==')
    cases = []
    good = [{'key': 'freebsd|100|{}', '判定': 'fix-text', '新摘要句': NEW_SUMM}]
    root = _make_fixture(good)
    try:
        host = os.path.join(root, HOST_REL)
        before = _read(host)
        out1, _err1 = _run_fixture(root)
        after1 = _read(host)
        lines = after1.decode('utf-8').splitlines()
        ok = '应用 1' in out1 and after1 != before and (len(lines) == 5) and (lines[3] == NEW_SUMM)
        cases.append(('正常替换（单行换单行、行数守恒）', ok, out1.strip().splitlines()[-1]))
        out2, _err2 = _run_fixture(root)
        after2 = _read(host)
        ok2 = '幂等跳过 1' in out2 and '未写盘' in out2 and (after2 == after1)
        cases.append(('幂等跳过（二次运行不重写盘）', ok2, out2.strip().splitlines()[-1]))
    finally:
        shutil.rmtree(root, ignore_errors=True)
    bad = [{'key': 'freebsd|999|{}', '判定': 'fix-text', '新摘要句': NEW_SUMM}]
    root = _make_fixture(bad)
    try:
        host = os.path.join(root, HOST_REL)
        before = _read(host)
        out, err = _run_fixture(root)
        ok = '无 fetch 档案' in err and _abandon_on_stdout(out, 1) and (_read(host) == before)
        cases.append(('坏 key（无 fetch 档案）→ 整宿主放弃、零写盘', ok, [l for l in out.splitlines() if '放弃' in l][0]))
    finally:
        shutil.rmtree(root, ignore_errors=True)
    root = _make_fixture(good)
    try:
        host = os.path.join(root, HOST_REL)
        before = _read(host)
        out, _err = _run_fixture(root, dry_run=True)
        ok = '将写入 1 条' in out and '放弃宿主 0 个' in out and (_read(host) == before)
        cases.append(('--dry-run（计数但不写盘）', ok, [l for l in out.splitlines() if l.startswith('将写入')][0]))
    finally:
        shutil.rmtree(root, ignore_errors=True)
    drift = [{'key': 'freebsd|100|{}', '判定': 'fix-text', '新摘要句': NEW_SUMM}]
    root = _make_fixture(drift, anchor_line=DRIFT_ANCHOR)
    try:
        host = os.path.join(root, HOST_REL)
        before = _read(host)
        out, err = _run_fixture(root)
        ok = _abandon_on_stdout(out, 1) and '锚点行不匹配' in err and (_read(host) == before)
        cases.append(('双流：锚点漂移→放弃宿主，stdout 可见计数、stderr 留明细', ok, [l for l in out.splitlines() if '放弃' in l][0]))
    finally:
        shutil.rmtree(root, ignore_errors=True)
    root = _make_fixture(drift, anchor_line=DRIFT_ANCHOR)
    try:

        def _stderr_only(line):
            print(line, file=sys.stderr)
        saved_emit = globals()['_emit']
        globals()['_emit'] = _stderr_only
        try:
            out_s, err_s = _run_fixture(root)
        finally:
            globals()['_emit'] = saved_emit
        ok = not _abandon_on_stdout(out_s, 1) and '放弃写盘' in err_s
        cases.append(('负例：回退为只写 stderr → stdout 判据须判 FAIL', ok, 'stdout 无放弃行 → 判据 FAIL（符合预期）' if ok else '判据未识破只进 stderr 的实现（用例失效）'))
    finally:
        shutil.rmtree(root, ignore_errors=True)
    bad_n = 0
    for title, ok, detail in cases:
        if not ok:
            bad_n += 1
        print('[{}] {}｜ {}')
    print('覆盖：正常替换、幂等跳过、坏 key 整宿主放弃、--dry-run 零写盘、锚点漂移双流可见、只写 stderr 的回退实现被双流判据判 FAIL')
    print('未覆盖（分支级）：inline 整行替换与尾锚保留、块内双重摘要拦截、纪律串重复拦截')
    print('——三类须更复杂宿主夹具，未纳入；本次三项目标路径均已断言')
    print('== selftest {}：{}/{} 用例通过 ==')
    return 0 if bad_n == 0 else 1
if __name__ == '__main__':
    argv = sys.argv[1:]
    if '--help' in argv or '-h' in argv:
        print(__doc__)
        print('说明：本工具默认直接写盘（无 --apply 开关）；加 --dry-run 只计数不写盘；--selftest 跑内置系统临时目录夹具。')
        sys.exit(0)
    if '--selftest' in argv:
        sys.exit(selftest())
    if not argv:
        print(__doc__)
        sys.exit(2)
    dry = '--dry-run' in argv
    hosts = [a for a in argv if a != '--dry-run']
    if not hosts:
        print(__doc__)
        sys.exit(2)
    main(hosts, dry)