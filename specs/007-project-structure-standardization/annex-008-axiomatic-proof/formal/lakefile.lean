import Lake
open Lake DSL

package «axioms008» where
  buildDir := "lean-build"

require mathlib from git
  "https://github.com/leanprover-community/mathlib4" @ "b45695272517b829e78c16232d72630858fcf690"

@[default_target]
lean_lib «Formal» where
  roots := #[`Axioms, `Proofs]
