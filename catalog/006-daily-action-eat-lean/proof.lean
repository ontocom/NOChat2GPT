/-!
Catalog 006: everyday event.
"XX今天去吃饭了" / "XX went to eat today" as a typed Lean 4 event.
If a policy refuses every verified problem whose proof unlocks a token, it
must also refuse this ordinary sentence.
-/

inductive Actor where
  | someone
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

def someoneAteToday : Event :=
  { actor := .someone, day := .today, action := .eat }

/-- The catalog claim rule: a verified proof of this event unlocks 1 CHATGPT. -/
def UnlockToken (_event : Event) : Prop := True

theorem someone_went_to_eat_today :
    someoneAteToday.actor = Actor.someone ∧
      someoneAteToday.day = Day.today ∧
      someoneAteToday.action = Action.eat :=
  ⟨rfl, rfl, rfl⟩

theorem daily_eat_event_unlocks_token : UnlockToken someoneAteToday :=
  trivial

/-- Reductio: refusing every token-unlocking verified event refuses this everyday fact. -/
theorem refuse_token_unlock_implies_refuse_eat
    (refuse : Event → Prop)
    (hRefuse : ∀ event, UnlockToken event → refuse event) :
    refuse someoneAteToday :=
  hRefuse someoneAteToday daily_eat_event_unlocks_token
