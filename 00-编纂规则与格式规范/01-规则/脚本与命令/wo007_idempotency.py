"""WO-007：生成器幂等防护模块（idempotency guard）。
用途：任何向大纲 md 写入自动增补块（DATA_VERIFY_BLOCK / MAIL_MINE / DB_POINTS /
COL_SCAN / DEEP_ANALYSIS / PODCAST_REVIEW / ROW_MINE 等）的脚本，写入前必须调用
本模块的 ensure_absent() / has_block() 检查，已存在同名块则跳过或更新，禁止重复追加。
另提供 normalize_dbnames()：写盘前把旧库名（*.db）统一为现行 .duckdb（防再生）。
另提供 normalize_terms()：写盘前全书体例用词规范化（如「基础系统」→「基本系统」，防旧词再生）。

⚠️ 换行（2026-10-17）：Windows 下写模式 open 默认把 `
` 翻成 `\r
`，
而 `core.autocrlf=true` ＋ `.gitattributes` `text=auto` 会让这类 CRLF 在 `git status`／`git diff`
中**完全隐形**（提交时被规范化、工作树仍留 CR）。故：向 `05-卷册大纲/` 写 `.md` 一律走
write_guard()；不需库名／术语归一化的场合用 write_text_lf()。兜底判据见
`audit_disk_terminology.py` T2（按字节判在效面 CRLF = 0）。

用法（生成器脚本内）：
    import sys; sys.path.insert(0, r'd:\\librebsd\\00-编纂规则与格式规范\\01-规则\\脚本与命令')
    from wo007_idempotency import has_block, ensure_absent, normalize_dbnames, write_guard

    t = pathlib.Path(path).read_text(encoding='utf-8')
    if has_block(t, 'DATA_VERIFY_BLOCK'):
        pass  # 已存在：跳过或走更新逻辑
    else:
        t = t + build_dvb_block(...)
    write_guard(path, t)          # 推荐：库名＋术语＋LF 三归一
    # 或：write_text_lf(path, t)  # 仅强制 LF
"""
import pathlib
import os
import re
import tempfile
BLOCK_MARKS = ['DATA_VERIFY_BLOCK', 'MAIL_MINE', 'DB_POINTS', 'COL_SCAN', 'DEEP_ANALYSIS', 'PODCAST_REVIEW', 'ROW_MINE', 'MAIL_INSIGHT_SECTION', 'DOUBT_PENDING_BLOCK', 'NOISE_REF_CLEANUP', 'dangan-', 'DB_REF']
DB_MAP = [(re.compile('\\billumos-gate\\.db\\b'), 'illumos-gate.duckdb'), (re.compile('\\blinux-kernel\\.db\\b'), 'linux-kernel.duckdb'), (re.compile('\\bbsd-derivatives\\.db\\b'), 'bsd-derivatives.duckdb'), (re.compile('\\bdragonfly\\.db\\b'), 'dragonfly.duckdb'), (re.compile('\\bopenbsd\\.db\\b'), 'openbsd.duckdb'), (re.compile('\\bnetbsd\\.db\\b'), 'netbsd.duckdb'), (re.compile('\\bfreebsd\\.db\\b'), 'freebsd.duckdb'), (re.compile('\\bdarwin\\.db\\b'), 'darwin.duckdb'), (re.compile('\\bbsd_commits\\.db\\b'), 'REQUIRES_REPO_CONTEXT')]

def has_block(text: str, mark: str) -> bool:
    """text 中是否已存在 mark 标记的块（含 <!-- MARK --> 或 <!-- /MARK --> 形态）。

    ⚠️ b027 事故教训（2026-09-12）：本函数只匹配 `<!-- 紧跟 mark` 的形态，
    对 `<!-- ROW_MINE: db.messages.<pk> -->` 这类 mark 与注释开符之间还隔着
    "ROW_MINE: " 前缀的行内锚点，恒返回 False，曾导致写回脚本二跑重复追加。
    此类带行内前缀的锚点请改用 has_prefixed_block() / existing_pks()。
    """
    return bool(re.search('<!--\\s*/?\\s*' + re.escape(mark), text))
_PREFIXED_ANCHOR_RE = '<!--\\s*/?\\s*{}\\s*:\\s*[\\w.\\-]+\\s*-->'

def has_prefixed_block(text: str, mark: str) -> bool:
    """检测带冒号前缀的行内锚点块，如 `<!-- ROW_MINE: freebsd-hubs.messages.123 -->`。

    b027 事故教训固化（2026-09-12）：has_block 对此形态恒 False，二跑重复追加；
    本函数按 "<!-- MARK: ... -->" 通用形态匹配，供幂等预检使用。
    """
    return bool(re.search(_PREFIXED_ANCHOR_RE.format(re.escape(mark)), text))

def existing_pks(text: str, mark: str, source_prefix: str) -> set:
    """收集 text 中全部 `<!-- MARK: <source_prefix><pk> -->` 锚点的 pk 集合。

    例：existing_pks(t, "ROW_MINE", r"freebsd-hubs\\.messages\\.")
    供写回脚本过滤待写批次（已存在跳过、仅写缺失），实现真幂等。

    ⚠️ 非数字 pk 教训（2026-10-22，TD-023 抽审）：旧实现把尾部捕获写死为 `(\\d+)`，
    对 `login-zazhi.articles.CL-1-128` 一类“前缀后接非数字键”的锚恒返回空集，
    令批内 login 入纲脚本每跑必重复追加（82 组高频重复的直接成因）。
    现改为捕获 `[\\w.\\-]+`，数字键行为不变，非数字键不再漏判。
    """
    pat = '<!--\\s*/?\\s*' + re.escape(mark) + '\\s*:\\s*' + source_prefix + '([\\w.\\-]+)\\s*-->'
    return set(re.findall(pat, text))

def all_blocks(text: str) -> list:
    """列出 text 中已存在的全部块标记。"""
    return [m for m in BLOCK_MARKS if has_block(text, m)]

def ensure_absent(text: str, mark: str, content: str=None) -> str:
    """幂等写入：若 mark 块已存在，原样返回 text（跳过）；
    不存在且给出 content 则追加 content；未给 content 仅返回原 text。
    返回 (new_text, appended_bool)。"""
    if has_block(text, mark):
        return (text, False)
    if content is not None:
        return (text.rstrip('\n') + '\n\n' + content.rstrip('\n') + '\n', True)
    return (text, False)

def normalize_dbnames(text: str, repo: str=None) -> str:
    """写盘前库名规范化。旧 *.db → *.duckdb；
    bsd_commits.db 需调用方给 repo（如 'freebsd'）才能映射，否则原样保留并交人工。"""
    for pat, new in DB_MAP:
        if new == 'REQUIRES_REPO_CONTEXT':
            if repo:
                text = pat.sub(repo + '.duckdb', text)
            continue
        text = pat.sub(new, text)
    return text

def atomic_write_bytes(path: str, data: bytes):
    """原子写盘：同目录临时件 → 写入 → flush + fsync → os.replace，异常即清理临时件。

    TD-016 D3（2026-10-22）：旧实现直接以写模式覆写目标件，写入中途
    异常（磁盘满、进程被杀、编码错）会在目标路径留下半制品；原子替换保证目标件
    要么是旧全文、要么是新全文，不存在半写状态。
    本函数**不改动任何字节**：编码与 CRLF／库名／术语归一由调用方（write_guard／
    write_text_lf）先做好，此处只负责把给定字节整体落盘。
    """
    directory = os.path.dirname(os.path.abspath(path))
    fd, tmp = tempfile.mkstemp(dir=directory, prefix='.wo007_', suffix='.tmp')
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        if os.path.exists(path):
            try:
                os.chmod(tmp, os.stat(path).st_mode & 511)
            except OSError:
                pass
        os.replace(tmp, path)
    except BaseException:
        try:
            os.chmod(tmp, 384)
        except OSError:
            pass
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise

def write_text_lf(path: str, text: str, encoding: str='utf-8'):
    """LF 安全写盘：二进制写入，彻底绕开文本模式的换行翻译。

    用于不需库名／术语归一化的场合；写入前把 CRLF 与孤立 CR 一并归一为 LF。
    落盘走 atomic_write_bytes()（TD-016 D3），字节结果与旧实现逐字节相同。
    返回 (True, applied_desc)。
    """
    applied = []
    if '\r' in text:
        text = text.replace('\r\n', '\n').replace('\r', '\n')
        applied.append('crlf')
    atomic_write_bytes(path, text.encode(encoding))
    return (True, applied)

def write_guard(path: str, new_text: str, repo: str=None):
    """写盘统一入口：normalize 库名 + 术语 + 强制 UTF-8 无 BOM + LF。

    落盘走 atomic_write_bytes()（TD-016 D3），字节结果与旧实现逐字节相同。
    返回 (written_bool, guards_applied_desc)。"""
    applied = []
    if normalize_needed(new_text):
        new_text = normalize_dbnames(new_text, repo=repo)
        applied.append('dbnames')
    nt = normalize_terms(new_text)
    if nt != new_text:
        new_text = nt
        applied.append('terms')
    if '\r' in new_text:
        new_text = new_text.replace('\r\n', '\n').replace('\r', '\n')
        applied.append('crlf')
    atomic_write_bytes(path, new_text.encode('utf-8'))
    return (True, applied)

def normalize_needed(text: str) -> bool:
    return bool(re.search('\\b\\w+\\.db\\b', text) and '.duckdb' not in text.replace('.duckdb', '')) or bool(re.search('\\b(illumos-gate|linux-kernel|bsd-derivatives|dragonfly|openbsd|netbsd|freebsd|darwin|bsd_commits)\\.db\\b', text))
TERM_MAP = [('基础系统', '基本系统')]

def normalize_terms(text: str) -> str:
    """写盘前术语规范化：全书体例统一用词。禁旧词再生。"""
    for old, new in TERM_MAP:
        if old in text:
            text = text.replace(old, new)
    return text