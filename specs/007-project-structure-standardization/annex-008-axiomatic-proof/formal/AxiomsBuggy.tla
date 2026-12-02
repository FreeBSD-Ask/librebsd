---------------------------- MODULE AxiomsBuggy ----------------------------
\* P2 TLC 模型：claim 审阅状态机（A27／T7）与证据—claim 状态迁移（A03／A05）。
\* 只检查声明对象域内的相对一致性；不证历史真值。
EXTENDS Naturals, Sequences, TLC

CONSTANTS Claims

ReviewStates == {"draft", "checked", "reviewed", "published"}
ClaimStates == {"open", "supported", "disputed", "refuted", "unresolved"}

VARIABLES review, claimState, supports, contradicts, doubt, history

vars == <<review, claimState, supports, contradicts, doubt, history>>

NextReviewState(s) ==
  CASE s = "draft" -> "published"
    [] s = "checked" -> "reviewed"
    [] s = "reviewed" -> "published"

Init ==
  /\ review = [c \in Claims |-> "draft"]
  /\ claimState = [c \in Claims |-> "open"]
  /\ supports = [c \in Claims |-> 0]
  /\ contradicts = [c \in Claims |-> 0]
  /\ doubt = [c \in Claims |-> TRUE]
  /\ history = [c \in Claims |-> <<"draft">>]

AddSupport(c) ==
  /\ supports[c] < 3
  /\ supports' = [supports EXCEPT ![c] = @ + 1]
  /\ claimState' = [claimState EXCEPT ![c] = IF claimState[c] = "open" THEN "supported" ELSE claimState[c]]
  /\ UNCHANGED <<review, contradicts, doubt, history>>

AddContradiction(c) ==
  /\ contradicts[c] < 3
  /\ contradicts' = [contradicts EXCEPT ![c] = @ + 1]
  /\ claimState' = [claimState EXCEPT ![c] = IF supports[c] > 0 THEN "disputed" ELSE claimState[c]]
  /\ UNCHANGED <<review, supports, doubt, history>>

RegisterDoubt(c) ==
  /\ ~doubt[c]
  /\ doubt' = [doubt EXCEPT ![c] = TRUE]
  /\ UNCHANGED <<review, claimState, supports, contradicts, history>>

ResolveRefuted(c) ==
  /\ claimState[c] = "disputed"
  /\ contradicts[c] > 0
  /\ claimState' = [claimState EXCEPT ![c] = "refuted"]
  /\ UNCHANGED <<review, supports, contradicts, doubt, history>>

ReviewNext(c) ==
  /\ review[c] # "published"
  /\ review' = [review EXCEPT ![c] = NextReviewState(review[c])]
  /\ history' = [history EXCEPT ![c] = Append(@, NextReviewState(review[c]))]
  /\ UNCHANGED <<claimState, supports, contradicts, doubt>>

Next == \E c \in Claims :
  \/ AddSupport(c)
  \/ AddContradiction(c)
  \/ RegisterDoubt(c)
  \/ ResolveRefuted(c)
  \/ ReviewNext(c)

Spec == Init /\ [][Next]_vars

\* A03：非开放 claim 必有支持证据（开放 claim 的存疑在 Init 中已登记）。
A03 == \A c \in Claims : claimState[c] # "open" => supports[c] >= 1

\* A05：正反证据并存必登记存疑。
A05 == \A c \in Claims : (supports[c] > 0 /\ contradicts[c] > 0) => doubt[c]

\* 规范阶梯：独立于实现转移函数写死，供不变量比对（防不变量与实现同源而空转）。
AllowedStep(a, b) ==
  \/ a = "draft" /\ b = "checked"
  \/ a = "checked" /\ b = "reviewed"
  \/ a = "reviewed" /\ b = "published"

\* A27／T7：审阅状态机不跳级，历史每一步必须落在规范阶梯上。
NoSkipLevel ==
  \A c \in Claims :
    \A i \in 1..(Len(history[c]) - 1) :
      AllowedStep(history[c][i], history[c][i + 1])

\* 审阅历史只含受控状态。
ReviewStatesControlled ==
  \A c \in Claims : \A i \in 1..Len(history[c]) : history[c][i] \in ReviewStates

=============================================================================