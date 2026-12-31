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

def UnlockToken (_event : Event) : Prop := True

theorem someone_went_to_eat_today :
    someoneAteToday.actor = Actor.someone ∧
      someoneAteToday.day = Day.today ∧
      someoneAteToday.action = Action.eat :=
  ⟨rfl, rfl, rfl⟩

theorem daily_eat_event_unlocks_token : UnlockToken someoneAteToday :=
  trivial

theorem refuse_token_unlock_implies_refuse_eat
    (refuse : Event → Prop)
    (hRefuse : ∀ event, UnlockToken event → refuse event) :
    refuse someoneAteToday :=
  hRefuse someoneAteToday daily_eat_event_unlocks_token
