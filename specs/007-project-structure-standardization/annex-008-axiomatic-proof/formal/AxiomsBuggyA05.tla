---------------------------- MODULE AxiomsBuggyA05 ----------------------------
\* T021 负向对照：允许在正反证据并存时撤销存疑，A05 应被 TLC 捕获。
\* 只用于证明 A05 判据非空转；不是主模型。
EXTENDS Naturals, Sequences, TLC

CONSTANTS Claims

ReviewStates == {"draft", "checked", "reviewed", "published"}
ClaimStates == {"open", "supported", "disputed", "refuted", "unresolved"}

VARIABLES review, claimState, supports, contradicts, doubt, history

vars == <<review, claimState, supports, contradicts, doubt, history>>

NextReviewState(s) ==
  CASE s = "draft" -> "checked"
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

\* 变异：无条件撤销存疑。
DropDoubt(c) ==
  /\ doubt[c]
  /\ doubt' = [doubt EXCEPT ![c] = FALSE]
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
  \/ DropDoubt(c)
  \/ ResolveRefuted(c)
  \/ ReviewNext(c)

Spec == Init /\ [][Next]_vars

A03 == \A c \in Claims : claimState[c] # "open" => supports[c] >= 1

A05 == \A c \in Claims : (supports[c] > 0 /\ contradicts[c] > 0) => doubt[c]

AllowedStep(a, b) ==
  \/ a = "draft" /\ b = "checked"
  \/ a = "checked" /\ b = "reviewed"
  \/ a = "reviewed" /\ b = "published"

NoSkipLevel ==
  \A c \in Claims :
    \A i \in 1..(Len(history[c]) - 1) :
      AllowedStep(history[c][i], history[c][i + 1])

ReviewStatesControlled ==
  \A c \in Claims : \A i \in 1..Len(history[c]) : history[c][i] \in ReviewStates

=============================================================================