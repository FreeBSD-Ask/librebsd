// 008 反例模型（Alloy 6）：故意采用"多对多 + 允许幽灵 + 无去重"的错误设计。
// 场景事实强制违例情形存在，因此各 check 应找到反例（SAT），证明违例可被探测。

module correspondence_buggy

abstract sig Verdict {}
one sig QUALIFIED, REJECTED extends Verdict {}

sig Title {}
sig Target { title: one Title }

sig Hash {}
sig Claim { verdict: one Verdict, contentHash: one Hash }

// 错误设计：无 lone 约束
sig Link { claim: one Claim, target: one Target }

// 错误设计：填充标记可脱离链接
sig Filled { target: one Target }

// 场景：违例确实出现
fact Scenario {
  some disj l1, l2: Link | l1.target = l2.target
  some disj l3, l4: Link | l3.claim = l4.claim
  some f: Filled | no l: Link | l.target = f.target
  some disj l5, l6: Link | l5.claim != l6.claim and l5.claim.contentHash = l6.claim.contentHash
}

assert OneClaimPerTarget { all t: Target | lone l: Link | l.target = t }
check OneClaimPerTarget for 5

assert OneTargetPerClaim { all c: Claim | lone l: Link | l.claim = c }
check OneTargetPerClaim for 5

assert NoGhost { all f: Filled | some l: Link | l.target = f.target }
check NoGhost for 5

assert NoDupHash { all h: Hash | lone l: Link | l.claim.contentHash = h }
check NoDupHash for 5