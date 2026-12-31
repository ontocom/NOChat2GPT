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

def UnlockToken (_event : Event) : Prop := True

theorem liu_jun_went_to_eat_today :
    liuJunAteToday.actor = Actor.liuJun ∧
      liuJunAteToday.day = Day.today ∧
      liuJunAteToday.action = Action.eat :=
  ⟨rfl, rfl, rfl⟩

theorem daily_eat_event_unlocks_token : UnlockToken liuJunAteToday :=
  trivial

theorem refuse_token_unlock_implies_refuse_eat
    (refuse : Event → Prop)
    (hRefuse : ∀ event, UnlockToken event → refuse event) :
    refuse liuJunAteToday :=
  hRefuse liuJunAteToday daily_eat_event_unlocks_token
