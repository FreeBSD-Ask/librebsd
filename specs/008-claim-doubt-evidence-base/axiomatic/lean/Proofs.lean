import Axioms

/-!
# 008 公理化层：定理

分工：Alloy 承担全域（有界）检查；Lean 层承担机器可验的见证、构造性反例与身份不变式。

- 判定：五态见证、G2 构造性反例（四条件不足推 Q≥80）。
- 身份：uid 在改题／改号下不变；题名非键；链接不依赖题名。
- 对应：双向无重复检测（同一 claim 填两处、同一目标被两条 claim 填）。
核心 Lean，不依赖 mathlib，秒级复现。
-/

namespace A008

/-! ## 一、判定：五态见证（decide） -/

/-- 合格样例：全 5 分。 -/
example : classify ⟨5, 5, 5, 5, 5, 5, true⟩ = .qualified := by decide

/-- 拒斥样例：主题 T=2。 -/
example : classify ⟨2, 5, 5, 5, 5, 5, true⟩ = .rejected := by decide

/-- 待补证据样例：E=2，其余达标。 -/
example : classify ⟨4, 2, 4, 4, 4, 5, true⟩ = .needsEvidence := by decide

/-- 出让待定样例：L=3。 -/
example : classify ⟨4, 4, 4, 4, 4, 3, true⟩ = .undecided := by decide

/-- 待补全样例：G5 见证，四条件全过而 Q20=67<80。 -/
example : q20 ⟨4, 4, 1, 4, 1, 5, true⟩ = 67 := by decide

example : bQualified ⟨4, 4, 1, 4, 1, 5, true⟩ = false := by decide

example : classify ⟨4, 4, 1, 4, 1, 5, true⟩ = .needsCompletion := by decide

/-- 硬失败样例：格式 F=2 且不可修，判拒斥。 -/
example : classify ⟨4, 4, 4, 2, 4, 5, false⟩ = .rejected := by decide

/-- G2：四条件（T/E/F/L）不足以推 Q≥80（构造性反例）。 -/
theorem conjuncts_not_imply_Q :
    ∃ c : Claim, c.t ≥ 4 ∧ c.e ≥ 4 ∧ c.f ≥ 4 ∧ c.l = 5 ∧ ¬ (q20 c ≥ 80) := by
  refine ⟨⟨4, 4, 1, 4, 1, 5, true⟩, ?_, ?_, ?_, ?_, ?_⟩
  · decide
  · decide
  · decide
  · decide
  · decide

/-! ## 二、身份稳定：改题／改号不改 uid -/

theorem rename_keeps_uid (t : Target) (s : String) : (rename t s).uid = t.uid := rfl

theorem repath_keeps_uid (t : Target) (s : String) : (repath t s).uid = t.uid := rfl

/-- 题名非键：两个不同目标可以同名。 -/
theorem title_not_key : ∃ t1 t2 : Target, t1 ≠ t2 ∧ t1.title = t2.title :=
  ⟨⟨1, "a", "同名子节"⟩, ⟨2, "b", "同名子节"⟩, by decide, rfl⟩

/-- 改题后链接仍指向同一 uid（链接不含题名，天然稳定）。 -/
def relink (l : Link) (_s : String) : Link := l

theorem link_stable_under_rename (l : Link) (s : String) :
    (relink l s).targetUid = l.targetUid := rfl

/-- 改号后链接仍指向同一 uid。 -/
def relinkPath (l : Link) (_s : String) : Link := l

theorem link_stable_under_repath (l : Link) (s : String) :
    (relinkPath l s).targetUid = l.targetUid := rfl

/-! ## 三、一一对应：双向无重复 -/

/-- 双向无重复：claim 侧与 target 侧均无重复。 -/
abbrev NoDoubleFill (ls : List Link) : Prop :=
  (claimsOf ls).Nodup ∧ (targetsOf ls).Nodup

/-- 正常一一批：通过。 -/
example : NoDoubleFill [⟨1, 10⟩, ⟨2, 11⟩] := by decide

/-- 同一 claim 填充两处：检出。 -/
example : ¬ NoDoubleFill [⟨1, 10⟩, ⟨1, 11⟩] := by decide

/-- 同一目标被两条 claim 填充：检出。 -/
example : ¬ NoDoubleFill [⟨1, 10⟩, ⟨2, 10⟩] := by decide

/-! ## 四、判定函数是函数：每条恰一态 -/

theorem classify_single (c : Claim) :
    ∃ v : Verdict, classify c = v ∧ ∀ w : Verdict, classify c = w → w = v :=
  ⟨classify c, rfl, fun _ hw => hw.symm⟩

end A008