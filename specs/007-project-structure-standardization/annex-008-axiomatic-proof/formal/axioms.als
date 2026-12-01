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

assert noOrphanClaim {
  all c: Claim | c.state = Open implies some d: Doubt | d.target = c
}

check noOrphanClaim for 3