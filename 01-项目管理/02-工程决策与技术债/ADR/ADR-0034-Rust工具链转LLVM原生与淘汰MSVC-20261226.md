# ADR-0034：Rust 工具链转 LLVM 原生与淘汰 MSVC（2026-12-26）

- **状态**：已接受（2026-12-26，ykla 令“全面淘汰msvc工具链，转llvm原生”“记得卸载旧版本”）
- **日期**：2026-12-26
- **裁决人**：ykla
- **执行者**：主代理
- **复审日期**：2027-03-26
- **替代关系**：修订 ADR-0027（Rust 工程标准与供应链基线）的工具链与标准版本条目、ADR-0028 的工具版本钉定；不替代 ADR-0025／ADR-0029／ADR-0030。

## 1. 形式

- **决策**：Windows 开发机 Rust 工具链全面转 LLVM 原生，淘汰 MSVC，并作为铁律写入 `工程实践规则.md` §17 与 `AGENTS.md` 绝对红线第 13 条：
  1. **Rust 宿主**：`rustup set default-host x86_64-pc-windows-gnullvm`；默认工具链 `stable-x86_64-pc-windows-gnullvm`（1.101.0）；卸载 `stable-x86_64-pc-windows-msvc` 与 `1.101.0-x86_64-pc-windows-msvc`；组件 rustfmt、clippy、llvm-tools、rust-mingw。
  2. **链接与 C/C++ 编译**：`~/.cargo/config.toml` 的 `[target.x86_64-pc-windows-gnullvm] linker` 与 `[env] CC/CXX/AR_x86_64_pc_windows_gnullvm` 统一指向 `llvm-mingw` 20261215 的 `x86_64-w64-mingw32-clang`／`clang++`／`llvm-ar`（LLVM 23.1.8，无 GNU 工具链可执行文件）；`llvm-mingw` 由 20261117（clang 23.1.6）升级到 20261215，旧版目录删除。
  3. **独立 LLVM**：`winget LLVM.LLVM` 23.1.7 为官方 Windows x64 最新可获取二进制（`llvmorg-23.1.8` release 未发布 win64 资产，实测 GitHub expanded_assets 仅 aarch64／woa64.msi／Linux；上游 Windows x64 构建因 5 个 AddressSanitizer 测试失败未产出，见 llvm/llvm-project#254213）；rustc 内置 LLVM 与 llvm-mingw 均为 23.1.8，独立 LLVM 23.1.7 保留为通用 clang-format／clangd 工具。ykla 2026-12-26 裁定：独立 LLVM 升级等 23.1.9 发布后再处理（计划 2027-01-12），不追 23.1.8 win64 资产。
  4. **淘汰 MSVC**：卸载 Visual Studio Build Tools 2026（18.11.5）与 Microsoft Visual Studio Installer；清理用户级 `INCLUDE`／`LIB`／`LIBPATH`／`VCToolsInstallDir`／`VSINSTALLDIR`／`VCINSTALLDIR`／`WindowsSdkDir`／`WindowsSDKVersion` 与 PATH 中 MSVC 条目；Windows SDK 头文件与库（`Windows Kits\10\Include`／`Lib`）随 VS 卸载移除，`Windows Kits\10` 残留的 `Debuggers`／`Windows Performance Toolkit`／`Catalogs`／`UnionMetadata` 属非编译器组件；`Microsoft Visual Studio\18` 与 `Shared` 空目录已删。
  5. **cargo 工具**：`cargo-vet` 0.10.3→0.10.5（gnullvm 宿主 `cargo install --locked` 重编译，旧 0.10.3 被替换）；`cargo-deny` 0.22.3、`cargo-audit` 0.23.0、`cargo-llvm-cov` 0.9.4 经 rsproxy 索引实测均为最新。
  6. **三仓库 workspace 全面修订**：`librebsd`（`rust/`）、`zola-vitepress-theme`（`tools/`）、`zola-sep`（`tools/`）统一 `rust-toolchain.toml`（channel stable；components rustfmt、clippy、llvm-tools；profile minimal）、`resolver = "3"`、`edition = "2024"`、`rust-version = "1.101"`；两 zola 工程 edition 2021→2024、resolver 2→3，`zola-sep` rust-version 1.85→1.101（`zola-vitepress-theme` 原已 1.101）；`Cargo.lock` 全量更新到最新兼容版；修正 Rust 1.101 clippy 新 lint（`collapsible_if` let-chains、`type_complexity`、`if_same_then_else` 等）与 edition 2024 匹配人体工学错误；`zola-vitepress-theme` 移除未入库的 MSVC `.cargo/config.toml`；`FreeBSD-Ask.github.io` 主题子模块的 `rust-toolchain.toml` 同步改 stable（子模块指针未动，另批随主题提交更新）。
  7. **CI 同步**：`librebsd` `ci.yml` 组件补 llvm-tools、cargo-deny 0.22.3／cargo-vet 0.10.5；`deploy-zola-pages.yml` 改用 stable；`zola-vitepress-theme` `ci.yml`／`pages.yml`／`release.yml` 工具链改 stable 并补 llvm-tools。**例外**：GitHub Actions `windows-latest` runner 自带的默认宿主（MSVC）与跨平台 release 产物线（`zola-vitepress-theme` `release.yml` 的 `x86_64-pc-windows-msvc` target、`zola-sep` `gates.yml` Windows 腿）本批不切换，另批评估；本地开发机与仓库 `rust-toolchain.toml` 已统一 gnullvm。
- **不改**：书稿内容、数据库、大纲、目录页产物；不引入新第三方依赖（仅版本升级）；CI Linux runner 维持 GNU 宿主（平台事实，非本地工具链选型）。

## 2. 矛盾

不转 LLVM 原生：继续依赖 MSVC Build Tools 与 Windows SDK，与 ykla“不引入 GNU 工具、尽量 LLVM 原生、淘汰 MSVC”的要求相悖，且 MSVC 工具链体积大、与 llvm-mingw／rust-lld 的 LLVM 版本漂移。转 LLVM 原生：gnullvm 为 tier 2 宿主，链接需 mingw-w64 头文件／运行库（llvm-mingw 提供），`rust-lld` 缺 `libbcrypt.a` 等 import 库时须走 llvm-mingw clang 驱动；新 clippy 1.101 与 edition 2024 带来一批存量代码修正（dbtool 191 处 `collapsible_if`、claimaudit 8 处、zola 两库数十处）；卸载 VS Build Tools 不可逆（需重装才能回退）。

## 3. 正面

- 工具链单一化：Rust（gnullvm）、链接与 C 编译（llvm-mingw clang/lld，LLVM 23.1.8）、cargo 工具（gnullvm 重编译）全部 LLVM 原生；MSVC 与 GNU 工具链均不参与构建。
- 版本最新：rustc／cargo 1.101.0（2026-12-22）、rustfmt 1.12.0-stable、clippy 0.1.101、rustup 1.29.4、llvm-mingw 20261215（clang 23.1.8）、cargo-vet 0.10.5；各 workspace 直接依赖经 rsproxy 索引核对均为最新稳定版。
- 语言特性更新：三仓库统一 edition 2024＋resolver 3＋rust-version 1.101，启用 let-chains 等新语法与 MSRV 感知解析。
- 体积：gnullvm 下 `dbtool.exe` 9.14 MB，仍满足 ≤10 MB 预算；已卸载 VS Build Tools 与旧工具链，释放磁盘并减少环境变量污染。

## 4. 负面

- gnullvm 为 tier 2 宿主，生态兼容面小于 MSVC；C 依赖需 llvm-mingw 提供头文件与 import 库，机器级 `~/.cargo/config.toml` 绑定用户目录路径（`C:/Users/ykla/llvm-mingw`），换机需重装 llvm-mingw 并改路径。
- Rust 1.101 clippy 新 lint 与 edition 2024 迁移改动源码面较大（以机械修复为主），增加 diff 噪声与回归面。
- `target/release` 体积较 MSVC 增大（切换后旧 MSVC 产物残留致 656.7 MB；清理旧产物后收口实测 277.2 MB ≤400 MB 预算）；独立 LLVM 仍为 23.1.7（上游未发 win64 23.1.8 资产）。
- 卸载 VS Build Tools 后无法在本机回退到 MSVC 构建，回退须重装 VS Build Tools 与 MSVC Rust 工具链。

## 5. 承担者

| 负面 | 承担者 | 承担时点 |
| ---- | ------ | -------- |
| llvm-mingw 路径绑定与升级维护 | 主代理 | 每次 llvm-mingw／Rust 换版 |
| edition 2024／新 clippy 源码修正回归 | 主代理＋ykla | 本批及后续批回归 |
| target 体积超预算处置 | 主代理 | 本批收口前 |
| 独立 LLVM 23.1.8 win64 资产跟进 | 主代理 | 上游发布后或 2027-03-26 复审 |

## 6. 过去依据

- `ADR-0027` §1（Rust 工程标准与供应链基线）、§4（暂不引入 rust-toolchain.toml）；
- `ADR-0028`（cargo-deny／audit／vet 版本钉定）；
- `ADR-0031`／`ADR-0032`（依赖升级先走 ADR 的惯例）；
- ykla 2026-12-26 令“把这些项目中的rust工具链及其所有用到的工具，软件，模块等升级到最新版本，全面修订，引入最新功能，不引入gnu工具，尽量llvm原生（加入铁律）。淘汰msvc（卸载？）”“全面淘汰msvc工具链，转llvm原生”“记得卸载旧版本”。

## 7. 现在依据

- 2026-12-26 实测：rustc 1.101.0 host `x86_64-pc-windows-gnullvm`；`rustup toolchain list` 仅 `stable-x86_64-pc-windows-gnullvm`；llvm-mingw 20261215 clang 23.1.8；llvm-mingw 旧版目录已删；VS Build Tools 与 VS Installer 卸载成功、`BuildTools` 目录不存在、MSVC 用户环境变量已删；`cargo-deny 0.22.3`／`cargo-audit 0.23.0`／`cargo-vet 0.10.5`／`cargo-llvm-cov 0.9.4` 可运行。
- rsproxy 索引实测直接依赖最新版（anyhow 1.0.105、chrono 0.4.46、clap 4.6.10、flate2 1.1.11、regex 1.13.2、serde 1.0.230、serde_json 1.0.157、sha2 0.11.3、ttf-parser 0.25.1、walkdir 3.1.1、woff2-patched 0.4.0 等）。
- 质量链实跑：librebsd `cargo fmt --all -- --check` PASS、`cargo clippy --workspace --all-targets -- -D warnings` PASS、`cargo test --workspace` PASS、`cargo build --release --locked -p dbtool` PASS（dbtool.exe 9.14 MB）；zola-vitepress-theme `fmt`／`clippy`／`test --workspace --locked`／`xtask guard --check` PASS；zola-sep `fmt`／`clippy`／`test --workspace --locked` PASS（未设 CI 环境变量）。

## 8. 将来失效条件

1. 上游为 `x86_64-pc-windows-gnullvm` 发布新版 stable 后未同步升级；
2. Rust 新版引入需重写更多代码的 lint／edition 变更；
3. llvm-mingw 发布新版（LLVM 升级）或迁移到其他 LLVM sysroot；
4. 独立 LLVM 23.1.9 发布后升级（ykla 2026-12-26 裁定；23.1.8 无 win64 x64 资产，不再追）；
5. 2027-03-26 定期复审。

## 9. 0 信任校验

- 版本号全部命令实测（`rustc -Vv`／`cargo -V`／`rustfmt --version`／`cargo clippy --version`／`rustup --version`／`cargo vet --version`／`llvm-mingw clang --version`），不凭记忆。
- 最新版由 rsproxy sparse 索引脚本逐包比对（`script/_session/20261226-rust-upgrade/probe_versions.py`，临时件收口删除）；LLVM 23.1.8 资产由 GitHub expanded_assets 页面实测（无 win64 x64 资产）。
- 卸载状态由 `vswhere`／目录存在性／`winget list`／环境变量读取实测；验收逐条实跑后回填，不预填通过。

## 10. 自由影响

- 不影响读者可见页面、书稿与数据库；仅影响本机与 CI 的构建工具链。
- 工具链配置机器级（`~/.cargo/config.toml`）不随仓库分发；仓库内以 `rust-toolchain.toml`、`engineering-standards.txt` 与规则 §17 留痕。

## 11. 安全和解

- 威胁模型：工具链供应链污染、MSVC／GNU 工具混入、构建不可复现。证据：单一 LLVM 工具链、llvm-mingw 20261215 sha256 记录、Cargo.lock 入库与 `--locked`、`cargo deny`／`audit`／`vet` 门禁、rust/engineering-standards.txt 单点声明。
- 代价：gnullvm tier 2 兼容风险与 llvm-mingw 路径绑定，由全量测试与 ADR 回退通道承担。

## 12. 复审触发

2027-03-26，或 Rust stable／llvm-mingw／独立 LLVM 换版、独立 LLVM 23.1.9 发布（预计 2027-01-12）、上游发布 gnullvm 新宿主或 win64 资产、任一质量门禁回归时提前复审。
