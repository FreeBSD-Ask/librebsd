module axioms

// P2 Alloy 模型：史料—证据—claim 的最小关系。
// 只检查 A01（出处）、A03（无证据不 claim）、A05（矛盾必登记）的相对一致性。

sig Archive {}
sig Source {}
sig Provenance { source: one Source, archive: one Archive }
sig Evidence { level: one Level }
sig Doubt { target: one Claim }
sig Review { target: one Claim }

sig Claim {
  state: one State,
  supports: set Evidence,
  contradicts: set Evidence
}

abstract sig Level {}
one sig L1, L2, L3, L4, L5 extends Level {}

abstract sig State {}
one sig Open, Supported, Disputed, Refuted, Unresolved extends State {}

fact A01 {
  all s: Source | some p: Provenance | p.source = s
}

fact A03_open {
  all c: Claim | c.state = Open implies some d: Doubt | d.target = c
}

fact A03_nonopen {
  all c: Claim | c.state != Open implies some e: Evidence | e in c.supports
}

fact A05 {
  all c: Claim |
    ((some e: Evidence | e in c.supports) and (some e2: Evidence | e2 in c.contradicts))
    implies (some d: Doubt | d.target = c)
}

pred show {}

run show for 3

// 派生性质：由 A03_open 与 A03_nonopen 联合蕴含“每个 claim 或有存疑或有证据”。
// check 的 UNSAT 说明两 fact 联合蕴含该性质，属蕴含检查；它不是独立的反例搜索。
assert everyClaimGrounded {
  all c: Claim | (some d: Doubt | d.target = c) or (some e: Evidence | e in c.supports)
}

check everyClaimGrounded for 3