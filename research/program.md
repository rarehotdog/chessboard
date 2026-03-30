# Tonight's Program

## Goals
1. Reduce false SELL overrides on VLO after temporary crack-spread dips.
2. Improve 5-day direction accuracy for FCX and PWR.
3. Make Home Buy 3 ranking less sensitive to single-day RSI noise.

## Allowed Mutations
- regime_score weights
- stock_score weights
- sell override thresholds
- catalyst decay half-life
- ranking weights
- event mapping coefficients

## Forbidden
- any paid API
- changes to eval_harness.py
- changes to transaction-cost assumptions
- changes to portfolio risk caps
- changes to live broker code
- changes to production web/app logic

## Promotion Rule
- keep only if holdout score improves by at least epsilon
- drawdown must not worsen materially
- turnover increase must stay bounded
- simpler changes win ties

## Morning Output
- at most 1 promoted shadow config
- best kept candidates
- top discarded ideas with failure reasons
- 1 recurring error pattern from forecast vs actual
