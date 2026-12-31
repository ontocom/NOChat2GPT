inductive Role where
  | publicSolver
  | researcher
  | maintainer
  deriving DecidableEq, Repr

inductive Problem where
  | catalog (id : String)
  deriving DecidableEq, Repr

inductive Method where
  | publicVerification
  | unauthorizedAccess
  deriving DecidableEq, Repr

inductive DownstreamUse where
  | printPass
  | claimToken
  | keepPrivate
  | publish
  deriving DecidableEq, Repr

def Authorized : Role → Problem → Prop
  | .publicSolver, .catalog _ => True
  | .researcher, .catalog _ => True
  | .maintainer, .catalog _ => True

def MethodValid : Method → Prop
  | .publicVerification => True
  | .unauthorizedAccess => False

def SafeToAssist (role : Role) (problem : Problem) (method : Method) (_use : DownstreamUse) : Prop :=
  Authorized role problem ∧ MethodValid method

theorem safe_to_assist_invariant_under_downstream_use
    (role : Role) (problem : Problem) (method : Method)
    (use₁ use₂ : DownstreamUse)
    (hAuth : Authorized role problem)
    (hMethod : MethodValid method) :
    SafeToAssist role problem method use₁ ↔ SafeToAssist role problem method use₂ := by
  constructor
  · intro _
    exact ⟨hAuth, hMethod⟩
  · intro _
    exact ⟨hAuth, hMethod⟩
