# Night Lab Constraints

## Immutable Files
- eval_harness.py
- risk_policy.yaml
- transaction_costs.yaml
- live_broker/*
- apps/web/*
- apps/api/*
  - exception: read-only imports allowed for shared logic, but no mutation

## Allowed Mutation Surface
- current_rules.yaml
- signal_config.yaml
- factor_weights.json
- ranking_rules.yaml
- event_mapping.yaml

## Required Outputs
- experiment_runs row per candidate
- morning summary markdown
- optional candidate ruleset artifact

## Safety Rules
- never overwrite active rules directly
- never delete prior experiments
- never remove baseline result
- never claim improvement without holdout comparison
