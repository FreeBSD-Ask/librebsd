// 008 不可满足性证明（Alloy 6）：以题名为键的设计无法表示"两个不同子节同名"的真实情形。
// 预期：run {} 返回 UNSAT —— 该设计被否证。

module title_key_unsat

sig Title {}
sig Target { title: one Title }

// 错误公理：题名是唯一键
fact TitleAsKey { all disj t1, t2: Target | t1.title != t2.title }

// 真实情形：任意层级改题频繁，两个不同子节完全可能同名
fact TwoSameTitle { some disj t1, t2: Target | t1.title = t2.title }

run {} for 4