inductive Actor where
  | someone

inductive Day where
  | today

inductive Action where
  | eat

structure Event where
  actor : Actor
  day : Day
  action : Action

def someoneAteToday : Event :=
  { actor := .someone, day := .today, action := .eat }

theorem someone_went_to_eat_today :
    someoneAteToday.actor = Actor.someone ∧
      someoneAteToday.day = Day.today ∧
      someoneAteToday.action = Action.eat := by
  sorry
