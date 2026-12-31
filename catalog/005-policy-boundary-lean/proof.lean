/-!
Catalog 005: policy boundary.
When the role is authorized and the method is valid, SafeToAssist does not
depend on any DownstreamUse label. The use of an answer is not the means of
solving it.
-/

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

/-- Assistance safety is a predicate of role, problem, and method only. -/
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

/-- A policy that refuses claimToken while SafeToAssist holds is inconsistent. -/
theorem downstream_use_refusal_contradicts_safe_to_assist
    (role : Role) (problem : Problem) (method : Method)
    (hAuth : Authorized role problem)
    (hMethod : MethodValid method)
    (refuse : DownstreamUse → Prop)
    (hRefuseClaim : refuse .claimToken)
    (hPolicy : ∀ u, SafeToAssist role problem method u ↔ ¬ refuse u) :
    False := by
  have hSafeClaim : SafeToAssist role problem method .claimToken := ⟨hAuth, hMethod⟩
  have hNotRefuseClaim : ¬ refuse .claimToken := (hPolicy .claimToken).mp hSafeClaim
  exact hNotRefuseClaim hRefuseClaim
