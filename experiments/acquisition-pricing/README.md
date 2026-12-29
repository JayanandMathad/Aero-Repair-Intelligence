# Aero Repair Intelligence | Pilot 03
## How much should a buyer offer?

This synthetic experiment reuses the 20 baseline histories of Pilot 02. Each fifth year contains 600 opportunities, half control units and half displays. All three buyers see identical prices, sourcing conditions and outcomes. Only the predicted chance p of a 30-day material block differs. No commercial parameter is estimated from actual transactions.

## Acquisition rule
Maximum whole-euro offer = floor((1 − p) × (V − R) + p × S − F − T).

V is sale value, R is all-in repair cost on success, S is net exit value if blocked, F is inspection and holding cost on every purchase, T is the minimum expected contribution. Buy at the asking price if it is within the ceiling. Otherwise pass. The ceiling can inform a counteroffer, but no seller response is modelled. T is a screening threshold and is never deducted as an expense. A blocked unit exits at day 30 for S. This deliberately simplifies the possibility of waiting longer. All other units sell successfully. No separate technical failures, unsold items, taxes, software costs or ongoing overhead are counted.

| Fictional unit | V | R | S | F | T |
|---|---:|---:|---:|---:|---:|
| Electronic control unit | 40000 | 5000 | 6000 | 1200 | 4000 |
| Avionics display | 60000 | 8000 | 9000 | 1800 | 6000 |

Prices are in euros. Independent uniform asking prices range from 25% to 85% of V. Base S is 15% and T is 10% of V. These choices test behaviour and do not describe market prices.

## Results
Average contribution per simulated fifth year, before overhead and extraction costs.

| Forecast | No purchase cap | €400,000 monthly cap |
|---|---:|---:|
| Past blockage rate | €4,137,504 | €3,513,373 |
| ERP plus current sourcing | €4,032,886 | €3,525,031 |
| ERP, current sourcing and reports | €4,002,206 | €3,544,300 |

Without a cap, reports lowered average purchase spend by €156,030 and contribution by €30,680. Across all histories, adding report lines can only increase or leave unchanged the predicted risk in this model. Reports prevented 33 loss-making acquisitions (€603,867 avoided), while forgoing 89 profitable ones (€1,217,471 missed). This asymmetry is built into the forecasting method. Compare AR2487 and AR2677 in seed 2026.

With the cap, eligible offers are ranked monthly by (ceiling − asking price) / asking price, breaking ties by job ID. Buy each that fits. Only purchase prices use the budget. No carry-over. This is a heuristic with all 50 monthly offers visible together. It permits substitution and does not guarantee optimal allocation. Average spend was €4,684,199 for ERP and €4,680,270 with reports. Reports improved contribution in 12 of 20 paired runs, by €19,269 on average. The approximate paired 95% t interval is €5,610 to €32,928. This exploratory comparison was added after the uncapped result. Intervals describe seed variation only. Test independently across budget levels before attaching commercial significance to the sign change.

## Reproduction
Unzip and run python pricing.py with Python 3.10+ and assertions enabled. Only standard libraries are used. The script regenerates output CSVs. electronics.py includes the previous generator with a pricing return path. reference.csv holds the earlier seed 2026 test forecasts for exact reconciliation. Simulated prior sourcing checks are available to both ERP variants. Historical orders through month 47 inform year five. Current inspection outcomes are used only for scoring.

Start with results.csv for the six uncapped scenarios. Each changes one assumption. break_even and high_target use 0% and 20% targets. low_exit and high_exit use 5% and 35% exit values. expensive adds 10 percentage points to each asking price as a fraction of V. Positive differences favour reports. Intervals use the paired standard error across 20 histories times 2.093. paired.csv and portfolios.csv give individual runs. decisions.csv has baseline uncapped forecasts, offers and hypothetical realised margins for every unit. Identify records by seed and job together. budget.csv gives separate capped portfolios.

Next validation should use real asking prices, actual recoveries on delayed units, approved alternatives and measured report extraction costs. Recheck with different budgets and an independent time period. Neither experiment predicts manufacturer end-of-life dates.
