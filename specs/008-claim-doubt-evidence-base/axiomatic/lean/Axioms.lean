/-!
# 008 公理化层：定义（v3.0 可追溯双射版）

六维评分（0—5）与判定函数；可追溯链接与身份稳定结构。核心 Lean，不依赖 mathlib。
v3.0：硬失败增 A<2；合格增 A≥4、P≥4；待补证据增 P<4 分支；链接改为 claim 侧唯一。
-/

namespace A008

/-- 待判定 claim：六维评分与可修标志。 -/
structure Claim where
  t : Nat
  e : Nat
  a : Nat
  f : Nat
  p : Nat
  l : Nat
  repairable : Bool
deriving DecidableEq, Repr

/-- 20 倍加权整数：5T+5E+3A+3F+2P+2L，满分 100。 -/
def q20 (c : Claim) : Nat :=
  5 * c.t + 5 * c.e + 3 * c.a + 3 * c.f + 2 * c.p + 2 * c.l

/-- Bool 版比较，便于计算与判定。 -/
def bGe (x y : Nat) : Bool := decide (x ≥ y)
def bLt (x y : Nat) : Bool := decide (x < y)
def bEq (x y : Nat) : Bool := decide (x = y)

/-- 硬失败：主题出范围、不可填充、准确度硬错、或格式硬伤且不可修。 -/
def bHardFail (c : Claim) : Bool :=
  bLt c.t 3 || bLt c.l 3 || bLt c.a 2 || (bLt c.f 3 && c.repairable == false)

/-- 合格落位。 -/
def bQualified (c : Claim) : Bool :=
  bGe (q20 c) 80 && bGe c.t 4 && bGe c.e 4 && bGe c.a 4 && bGe c.f 4 && bGe c.p 4 && bEq c.l 5

/-- 待补证据（守序链第 3 层）：证据或溯源未闭合。 -/
def bNeedsEv (c : Claim) : Bool :=
  !bQualified c && !bHardFail c && bGe c.t 4 && bGe c.l 4 && (bLt c.e 4 || bLt c.p 4)

/-- 出让待定（守序链第 4 层）。 -/
def bUndecided (c : Claim) : Bool :=
  !bQualified c && !bHardFail c && !bNeedsEv c && bEq c.l 3

/-- 待补全（守序链残量）。 -/
def bNeedsComp (c : Claim) : Bool :=
  !bQualified c && !bHardFail c && !bNeedsEv c && !bUndecided c

/-- 判定态。 -/
inductive Verdict where
  | qualified
  | needsEvidence
  | needsCompletion
  | undecided
  | rejected
deriving DecidableEq, Repr

/-- 判定函数：守序链，保证互斥与穷尽。 -/
def classify (c : Claim) : Verdict :=
  if bHardFail c then .rejected
  else if bQualified c then .qualified
  else if bNeedsEv c then .needsEvidence
  else if bUndecided c then .undecided
  else .needsCompletion

/-! ## 可追溯链接与身份稳定结构 -/

/-- 目标身份：uid 不可变；path 与 title 可变。 -/
structure Target where
  uid : Nat
  path : String
  title : String
deriving DecidableEq, Repr

/-- 改题。 -/
def rename (t : Target) (s : String) : Target := { t with title := s }

/-- 改号（路径变更）。 -/
def repath (t : Target) (s : String) : Target := { t with path := s }

/-- 可追溯链接：键于不可变 uid；claim 侧唯一，target 侧可多。 -/
structure Link where
  claimId : Nat
  targetUid : Nat
deriving DecidableEq, Repr

/-- 已填充条目登记（与链接互推，用于反向复核）。 -/
structure Filled where
  targetUid : Nat
deriving DecidableEq, Repr

def claimsOf (ls : List Link) : List Nat := ls.map (fun l => l.claimId)
def targetsOf (ls : List Link) : List Nat := ls.map (fun l => l.targetUid)

end A008
