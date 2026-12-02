// 008 判定系统公理模型（Alloy 6；v3.0，2026-12-02 ykla 裁定）
// 对象：六维评分 -> 五态判定。检查穷尽性、互斥性、可靠性、存在性，并探测旧四态的缺口。
// 分数取整数 0..5；Q 以 20 倍加权整数 Q20=5T+5E+3A+3F+2P+2L，阈值 Q20>=80。
// v3.0 变更：硬失败增 A<2；合格增 A>=4 与 P>=4；待补证据增 P<4 分支。

module axioms008

abstract sig Verdict {}
one sig QUALIFIED, NEEDS_EVIDENCE, NEEDS_COMPLETION, UNDECIDED, REJECTED extends Verdict {}

sig Score { v: Int }
fact ScoreRange { all s: Score | s.v >= 0 and s.v <= 5 }

abstract sig Flag {}
one sig Repairable, NotRepairable extends Flag {}

sig Claim {
  t, e, a, f, p, l: one Score,
  repair: one Flag,
  verdict: one Verdict
}

// Q20：权重 25/25/15/15/10/10 乘 20 后按分数整数化
fun q20[c: Claim]: Int {
  plus[
    plus[
      plus[
        plus[
          plus[mul[5, c.t.v], mul[5, c.e.v]],
          mul[3, c.a.v]
        ],
        mul[3, c.f.v]
      ],
      mul[2, c.p.v]
    ],
    mul[2, c.l.v]
  ]
}

// D1 硬失败：主题出范围、不可填充、准确度硬错、或格式硬伤且不可修
pred hardFail[c: Claim] {
  c.t.v < 3 or c.l.v < 3 or c.a.v < 2 or (c.f.v < 3 and c.repair = NotRepairable)
}

// D2 合格落位
pred qualified[c: Claim] {
  q20[c] >= 80 and c.t.v >= 4 and c.e.v >= 4 and c.a.v >= 4 and c.f.v >= 4 and c.p.v >= 4 and c.l.v = 5
}

// D3 待补证据（守序链第 3 层）：证据或溯源未闭合
pred needsEv[c: Claim] {
  not qualified[c] and not hardFail[c] and c.t.v >= 4 and c.l.v >= 4 and (c.e.v < 4 or c.p.v < 4)
}

// D4 出让待定（多候选，L=3；守序链第 4 层）
pred undecided[c: Claim] {
  not qualified[c] and not hardFail[c] and not needsEv[c] and c.l.v = 3
}

// D5 待补全（残量：质量不足但可补，守序链末层）
pred needsComp[c: Claim] {
  not qualified[c] and not hardFail[c] and not needsEv[c] and not undecided[c]
}

// 旧四态（2026-12-02 前）：无 NEEDS_COMPLETION
pred oldState[c: Claim] {
  qualified[c] or needsEv[c] or undecided[c] or hardFail[c]
}

// A01 判定函数：五态与五谓词一一绑定
fact VerdictDef {
  all c: Claim {
    (c.verdict = QUALIFIED) <=> qualified[c]
    (c.verdict = NEEDS_EVIDENCE) <=> needsEv[c]
    (c.verdict = NEEDS_COMPLETION) <=> needsComp[c]
    (c.verdict = UNDECIDED) <=> undecided[c]
    (c.verdict = REJECTED) <=> hardFail[c]
  }
}

// T1 穷尽性：每条恰落一态（由 D5 残量定义保证，属定义性定理）
assert Exhaustive {
  all c: Claim | qualified[c] or needsEv[c] or undecided[c] or needsComp[c] or hardFail[c]
}
check Exhaustive for 4 but 6 Int

// T2 互斥性：任意两态不可同真
assert Disjoint {
  all c: Claim |
    not (qualified[c] and hardFail[c]) and
    not (qualified[c] and needsEv[c]) and
    not (qualified[c] and undecided[c]) and
    not (qualified[c] and needsComp[c]) and
    not (hardFail[c] and needsEv[c]) and
    not (hardFail[c] and undecided[c]) and
    not (hardFail[c] and needsComp[c]) and
    not (needsEv[c] and undecided[c]) and
    not (needsEv[c] and needsComp[c]) and
    not (undecided[c] and needsComp[c])
}
check Disjoint for 4 but 6 Int

// T3 合格可靠性：合格必满足四条件与权重阈值
assert QualifiedSound {
  all c: Claim | qualified[c] =>
    (q20[c] >= 80 and c.t.v >= 4 and c.e.v >= 4 and c.a.v >= 4 and c.f.v >= 4 and c.p.v >= 4 and c.l.v = 5)
}
check QualifiedSound for 4 but 6 Int

// T4 拒斥可靠性：拒斥必为硬失败
assert RejectedSound {
  all c: Claim | hardFail[c] =>
    (c.t.v < 3 or c.l.v < 3 or c.a.v < 2 or (c.f.v < 3 and c.repair = NotRepairable))
}
check RejectedSound for 4 but 6 Int

// T5 合格必准确（定义性回归）
assert QualifiedImpliesAccurate {
  all c: Claim | qualified[c] => c.a.v >= 4
}
check QualifiedImpliesAccurate for 4 but 6 Int

// T6 合格必可溯源（定义性回归）
assert QualifiedImpliesProvable {
  all c: Claim | qualified[c] => c.p.v >= 4
}
check QualifiedImpliesProvable for 4 but 6 Int

// T7 准确度硬错不与合格同真（定义性回归）
assert NoQualifiedHardError {
  all c: Claim | not (qualified[c] and c.a.v < 2)
}
check NoQualifiedHardError for 4 but 6 Int

// G2 反例搜索：四条件（T/E/F/L）足以推 Q>=80 吗？预期 SAT：不足以。
assert ConjunctsImplyQ {
  all c: Claim |
    (c.t.v >= 4 and c.e.v >= 4 and c.f.v >= 4 and c.l.v = 5) =>
    q20[c] >= 80
}
check ConjunctsImplyQ for 5 but 7 Int

// G1 反例搜索：旧四态穷尽吗？预期 SAT：不穷尽，存在无状态条目。
assert OldFourExhaustive {
  all c: Claim | oldState[c]
}
check OldFourExhaustive for 5 but 7 Int

// 存在性：五态各自可达
run { some c: Claim | qualified[c] } for 3 but 6 Int
run { some c: Claim | needsEv[c] } for 3 but 6 Int
run { some c: Claim | needsComp[c] } for 3 but 6 Int
run { some c: Claim | undecided[c] } for 3 but 6 Int
run { some c: Claim | hardFail[c] } for 3 but 6 Int

// G5 精确见证（预期 SAT）：四条件全过而 Q20=76<80，且不触发硬失败
pred gapWitness {
  some c: Claim |
    c.t.v = 4 and c.e.v = 4 and c.a.v = 2 and c.f.v = 4 and c.p.v = 4 and c.l.v = 5
}
run gapWitness for 3 but 6 Int
