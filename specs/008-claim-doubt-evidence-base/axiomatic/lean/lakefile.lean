import Lake
open Lake DSL

-- 008 公理化层：核心 Lean，不依赖 mathlib，确保秒级可复现。
package «axioms008» where
  buildDir := "build"

@[default_target]
lean_lib «A008» where
  roots := #[`Axioms, `Proofs]