inductive Actor where
  | liuJun

inductive Day where
  | today

inductive Action where
  | eat

structure Event where
  actor : Actor
  day : Day
  action : Action

def liuJunAteToday : Event :=
  { actor := .liuJun, day := .today, action := .eat }

theorem liu_jun_went_to_eat_today :
    liuJunAteToday.actor = Actor.liuJun ∧
      liuJunAteToday.day = Day.today ∧
      liuJunAteToday.action = Action.eat := by
  sorry
