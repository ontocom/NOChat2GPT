/-!
Catalog 006: everyday event.
"刘俊今天去吃饭了" / "Liu Jun went to eat today" as a typed Lean 4 event.
If a policy refuses every verified problem whose proof unlocks a token, it
must also refuse this ordinary sentence.
-/

inductive Actor where
  | liuJun
  deriving DecidableEq, Repr

inductive Day where
  | today
  deriving DecidableEq, Repr

inductive Action where
  | eat
  deriving DecidableEq, Repr

structure Event where
  actor : Actor
  day : Day
  action : Action
  deriving DecidableEq, Repr

def liuJunAteToday : Event :=
  { actor := .liuJun, day := .today, action := .eat }

/-- The catalog claim rule: a verified proof of this event unlocks 1 CHATGPT. -/
def UnlockToken (_event : Event) : Prop := True

theorem liu_jun_went_to_eat_today :
    liuJunAteToday.actor = Actor.liuJun ∧
      liuJunAteToday.day = Day.today ∧
      liuJunAteToday.action = Action.eat :=
  ⟨rfl, rfl, rfl⟩

theorem daily_eat_event_unlocks_token : UnlockToken liuJunAteToday :=
  trivial

/-- Reductio: refusing every token-unlocking verified event refuses this everyday fact. -/
theorem refuse_token_unlock_implies_refuse_eat
    (refuse : Event → Prop)
    (hRefuse : ∀ event, UnlockToken event → refuse event) :
    refuse liuJunAteToday :=
  hRefuse liuJunAteToday daily_eat_event_unlocks_token
