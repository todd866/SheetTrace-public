inductive Evidence where
  | link | external | window | scaled
  deriving DecidableEq, Repr
inductive Stage where
  | context | externalLead | localCandidate | reproducedPattern
  deriving DecidableEq, Repr

def classify : Evidence → Bool → Stage
  | .link, _ => .context
  | .external, _ => .externalLead
  | _, false => .localCandidate
  | _, true => .reproducedPattern

theorem link_is_only_context (b : Bool) : classify .link b = .context := rfl
theorem external_stays_external (b : Bool) :
    classify .external b = .externalLead := rfl
theorem reproduced_requires_check (e : Evidence) (b : Bool)
    (h : classify e b = .reproducedPattern) :
    b = true ∧ (e = .window ∨ e = .scaled) := by
  cases e <;> cases b <;> simp_all [classify]

def label : Stage → String
  | .context => "context"
  | .externalLead => "external_lead"
  | .localCandidate => "local_candidate"
  | .reproducedPattern => "reproduced_pattern"

def main : IO Unit := do
  for e in [Evidence.link, .external, .window, .scaled] do
    for b in [false,true] do
      IO.println (label (classify e b))
