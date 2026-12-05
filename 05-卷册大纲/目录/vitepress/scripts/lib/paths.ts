/**
 * 站点脚本的路径边界工具。
 *
 * 构建脚本大量使用 `readdir` 目录项拼路径；目录项理论上只能是单段名，但把它原样交给
 * `path.join` 时，静态检查无法区分“来自 readdir 的名字”与“外部输入”。本模块把该前提
 * 写成可执行判据：`childOf` 只接受单段名（不含分隔符、不是 `.`／`..`），越界即抛错，
 * 使每个落点都有明确的文件名白名单校验。
 */
import path from 'node:path'

/** 把目录项 name 解析为 dir 下的子路径；非单段名（含 `..`／分隔符／空名）一律抛错。 */
export function childOf(dir: string, name: string): string {
  if (!name || name === '.' || name === '..' || name !== path.basename(name)) {
    throw new Error(`非法目录项：${JSON.stringify(name)}`)
  }
  return path.join(dir, name)
}
