import Mathlib.Data.List.Basic

/-!
# 历史编纂的形式模型（P2 Lean 层）

对应 T010—T013（签名）、T022（核心引理证明）。
对象：史料、证据、claim、引文、存疑、审阅状态机。
证明只覆盖声明语料域内的相对性质；不证历史真值。
-/

namespace Axioms008

/-- claim 状态：开放、有支持、被反驳。 -/
inductive Status where
  | open
  | supported
  | refuted
  deriving DecidableEq, Repr

/-- 证据片段：来源指向与是否含引文。 -/
structure Evidence where
  id : Nat
  sourceId : Nat
  hasQuote : Bool
  deriving DecidableEq, Repr

/-- 史料：出处（档案编号）。 -/
structure Source where
  id : Nat
  archive : Option Nat
  deriving DecidableEq, Repr

/-- 引文：指向 claim、证据与来源。 -/
structure Citation where
  claimId : Nat
  evidenceId : Nat
  sourceId : Nat
  deriving DecidableEq, Repr

/-- 可判定历史断言。 -/
structure Claim where
  id : Nat
  status : Status
  evidence : List Evidence
  deriving DecidableEq, Repr

/-- 审阅状态机：草稿→检查→复核→发布。 -/
inductive RState where
  | draft
  | checked
  | reviewed
  | published
  deriving DecidableEq, Repr

/-- 状态机唯一后继；无定义（发布）表示终止。 -/
def RState.next : RState → Option RState
  | .draft => some .checked
  | .checked => some .reviewed
  | .reviewed => some .published
  | .published => none

/-- A03：开放 claim 可有存疑，非开放 claim 必须有证据。 -/
def WellFormed (c : Claim) : Prop :=
  c.status = Status.open ∨ c.evidence ≠ []

/-- A01：每条史料都有出处。 -/
def SourceClosed (s : Source) : Prop :=
  s.archive.isSome

/-- 出处的开放史料清单。 -/
def openSources (ss : List Source) : List Source :=
  ss.filter fun s => !s.archive.isSome

/-- A07：引文可解析为来源编号集合中的一项。 -/
def isResolved (srcIds : List Nat) (c : Citation) : Bool :=
  srcIds.contains c.sourceId

/-- 悬空引文（不能解析到来源）。 -/
def dangling (srcIds : List Nat) (cs : List Citation) : List Citation :=
  cs.filter fun c => !isResolved srcIds c

end Axioms008
