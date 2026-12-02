// 008 一一对应公理模型（Alloy 6）
// 核心：05 大纲填充条目与 claim 库双向一一对应；反向复核"不存在"的填充；去重。
// 身份稳定：子节任意层级标题频繁变动，故 Link 一律以不可变 uid 为键；title/path 为可变属性。

module correspondence

abstract sig Verdict {}
one sig QUALIFIED, NEEDS_EVIDENCE, NEEDS_COMPLETION, UNDECIDED, REJECTED extends Verdict {}

// 稳定身份层
sig Uid {}
sig Path {}
sig TitleVersion {}

sig Target {
  uid: one Uid,
  path: one Path,
  currentTitle: one TitleVersion,
  previousTitles: set TitleVersion
}

// A01 身份唯一：uid 一一对应 Target
fact UidIdentity {
  all disj t1, t2: Target | t1.uid != t2.uid
  all u: Uid | one t: Target | t.uid = u
}

// A02 当前路径唯一（renumber 后旧路径进 Alias）
fact PathUnique { all p: Path | lone t: Target | t.path = p }

// A03 别名表：旧路径唯一且不等于现路径
sig Alias { oldPath: one Path, target: one Target }
fact AliasUnique { all p: Path | lone a: Alias | a.oldPath = p }
fact AliasNotCurrent { all a: Alias | a.oldPath != a.target.path }

// A04 题名可变且不唯一（任意层级改题频繁，题名不得作键）
fact TitleMutable { all t: Target | t.currentTitle not in t.previousTitles }

sig Hash {}
sig Claim { verdict: one Verdict, contentHash: one Hash }

// A05 链接只指 Target（uid 层），不指题名或路径
sig Link { claim: one Claim, target: one Target }

// A06 一一对应：每 claim 至多一条、每 target 至多一条
fact Bijection {
  all c: Claim | lone l: Link | l.claim = c
  all t: Target | lone l: Link | l.target = t
}

// A07 只允许合格条目被填充（拒斥与出让待定不得入纲）
fact Grounded { all l: Link | l.claim.verdict != REJECTED and l.claim.verdict != UNDECIDED }

// A08 去重：同一内容哈希至多一条被链接
fact NoDupHash { all h: Hash | lone l: Link | l.claim.contentHash = h }

// A09 反向复核：已填充标记必须存在真实链接（无幽灵）
sig Filled { target: one Target }
fact NoGhostFilled { all f: Filled | some l: Link | l.target = f.target }

// A10 正向复核：真实链接必须有已填充标记（无漏登）
fact LinkImpliesFilled { all l: Link | some f: Filled | f.target = l.target }

// T1 uid 唯一
assert UidUnique { all disj t1, t2: Target | t1.uid != t2.uid }
check UidUnique for 4

// T2 一一映射（由 A06 蕴含；取反不可满足即成立）
assert Bijective {
  all disj l1, l2: Link | l1.claim != l2.claim and l1.target != l2.target
}
check Bijective for 4

// T3 无幽灵填充
assert NoGhost { all f: Filled | some l: Link | l.target = f.target }
check NoGhost for 4

// T4 无漏登填充
assert NoUnlogged { all l: Link | some f: Filled | f.target = l.target }
check NoUnlogged for 4

// T5 拒斥不入纲
assert NoRejectedUsed { all l: Link | l.claim.verdict != REJECTED }
check NoRejectedUsed for 4

// T6 去重
assert NoDupLink { all h: Hash | lone l: Link | l.claim.contentHash = h }
check NoDupLink for 4

// G3 存在性（预期 SAT）：题名不作键——两目标可同名而 uid 不同
pred titleCollision { some disj t1, t2: Target | t1.currentTitle = t2.currentTitle }
run titleCollision for 4

// G4 存在性（预期 SAT）：改题后链接仍成立——目标有历史题名且仍有链接
pred retitleKeepsLink {
  some t: Target |
    some x: TitleVersion |
      x in t.previousTitles and t.currentTitle != x and (some l: Link | l.target = t)
}
run retitleKeepsLink for 4

// 存在性：一一对应非空
pred someLink { some Link }
run someLink for 4