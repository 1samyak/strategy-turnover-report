# Strategy Turnover Report

A rebalance's turnover can be misstated by comparing the new target with last month's target instead of the actual drifted holdings. This report measures gross traded weights and a separate cash-inclusive turnover convention against a common supplied NAV, then applies a user-selected linear transaction cost.

## Run the synthetic rebalance

```sh
python tool.py example.json
```

For the first rebalance, a 20% sell and a 10% buy leave 10 percentage points of additional cash. Gross noncash turnover is 30% (30,000 of NAV 100,000). Cash-inclusive one-way turnover is 20%. At 10 bps on actual traded notional, modeled cost is 30. The second rebalance adds 2.04, bringing the cost total to 32.04.

## Choose the weight basis

Each record contains timestamp, positive `nav`, and before/after maps of **long-only** NAV fractions. Both maps must sum to 1 within `weight_tolerance`. Use `CASH` for cash. Before weights should be marked immediately before that rebalance; after weights represent the target on the same NAV basis.

Gross traded weight is the sum of absolute noncash weight changes. Cash-inclusive one-way turnover is half the sum of absolute changes across all keys, including cash. Estimated cost = NAV × gross traded weight × cost_bps / 10,000. The report supplies signed changes by symbol so the turnover can be reconciled.

The fixed cost rate is synthetic, no orders are placed, and costs are not automatically debited from weights or future NAVs. Shorts, leverage, derivatives, rounded trade lots, FX and nonlinear/slippage costs are out of scope.

Import `analyze(payload)` to integrate with your own simulation. The CLI returns JSON with Decimal strings, 0 for a calculation and 2 for malformed input.

## Tests

Python 3.10+; no external dependencies.

```sh
python -m unittest discover -v
```

[MIT license](LICENSE).
