import Mathlib.Data.List.Basic
import Axioms

/-!
# 核心引理（T022）

每条定理对应一条历史公理或定理编号；证明项不含 `sorry`。
-/

open Axioms008

/-- T1：非开放 claim 必有支持证据。 -/
theorem no_evidence_no_claim (c : Claim) (h : WellFormed c) (hopen : c.status ≠ Status.open) :
    c.evidence ≠ [] := by
  rcases h with h | h
  · exact absurd h hopen
  · exact h

/-- T1 的直接推论：有支持状态的 claim 证据非空。 -/
theorem supported_has_evidence (c : Claim) (h : WellFormed c) (hs : c.status = Status.supported) :
    c.evidence ≠ [] :=
  no_evidence_no_claim c h (by simp [hs])

/-- T8：语料域内每条史料都有出处，则无开放史料。 -/
theorem provenance_closure (ss : List Source) (h : ∀ s ∈ ss, SourceClosed s) :
    openSources ss = [] := by
  induction ss with
  | nil => rfl
  | cons s rest ih =>
    have hs : s.archive.isSome = true := by simpa [SourceClosed] using h s (by simp)
    have hrest : ∀ x ∈ rest, x.archive.isSome = true := fun x hx => by
      simpa [SourceClosed] using h x (by simp [hx])
    have hnil : openSources rest = [] := ih (fun x hx => by
      simpa [SourceClosed] using h x (by simp [hx]))
    unfold openSources at *
    rw [List.filter_eq_nil_iff]
    intro a ha
    have ha' : a.archive.isSome = true := by
      rcases List.mem_cons.mp ha with rfl | hmem
      · exact hs
      · exact hrest a hmem
    simp [ha']

/-- T3：引文都能解析到来源集合，则无悬空引文。 -/
theorem no_dangling (srcIds : List Nat) (cs : List Citation)
    (h : ∀ c ∈ cs, isResolved srcIds c = true) : dangling srcIds cs = [] := by
  induction cs with
  | nil => rfl
  | cons c rest ih =>
    have hc : isResolved srcIds c = true := h c (by simp)
    have hrest : ∀ x ∈ rest, isResolved srcIds x = true := fun x hx => h x (by simp [hx])
    have hnil : dangling srcIds rest = [] := ih hrest
    unfold dangling at *
    rw [List.filter_eq_nil_iff]
    intro a ha
    have ha' : isResolved srcIds a = true := by
      rcases List.mem_cons.mp ha with rfl | hmem
      · exact hc
      · exact hrest a hmem
    simp [ha']

/-- T7：状态机唯一后继，故不可能一次跳两级。 -/
theorem next_unique (a b c : RState) (h1 : RState.next a = some b) (h2 : RState.next a = some c) :
    b = c := by
  rw [h1] at h2
  exact Option.some.inj h2

/-- T7 补充：后继至多一个（唯一性等价表述）。 -/
theorem next_deterministic (a : RState) :
    ∀ b c : RState, RState.next a = some b → RState.next a = some c → b = c := by
  intro b c h1 h2
  exact next_unique a b c h1 h2
