# Aero Repair Intelligence | Pilot 05
## Do historical inspection reports improve acquisition decisions?

Joint purchasing and inventory planning produced most of the simulated gain. The incremental financial contribution of inspection history remained uncertain. These results concern a fictional aftermarket with severe material exposure. They do not measure company performance.

### Reference experiment

Each policy faced the same 2,000 purchase opportunities. Amounts are total euros for the evaluated lots. Contribution deducts purchase prices, inspection and holding charges, repair and material costs, with residual proceeds on blocked jobs. It excludes extraction, software, overhead and tax. Spending covers acquisitions and prepaid inventory only.

| Strategy | Acquired | Blocked | Prepaid / unused | Spending | Contribution | Contribution per euro spent |
|---|---:|---:|---:|---:|---:|---:|
| A ERP and spot procurement | 1,103 | 164 | 0 / 0 | 16,032,485 | 11,096,225 | 0.692 |
| B Add reports to A | 1,096 | 158 | 0 / 0 | 15,918,076 | 11,207,814 | 0.704 |
| C ERP and joint procurement | 1,103 | 48 | 476 / 256 | 16,378,614 | 14,226,066 | 0.869 |
| D Add reports to C | 1,103 | 47 | 491 / 266 | 16,423,774 | 14,198,774 | 0.865 |

D gained €3,102,549 over A. C alone gained €3,129,841 over A. The €27,292 shortfall of D against C shows why the full improvement cannot be attributed to reports. D reserved 15 more items and had ten more unused. The purchased sets can differ, so blocked counts alone cannot explain the difference.

### Replication

Twenty additional independent synthetic histories used identical assumptions and different seeds. Each contrast subtracts paired contributions within a history. The approximate 95% interval uses the mean difference plus or minus 2.093 standard errors across 20 histories.

| Comparison | Mean change (€) | 95% interval (€) | Positive runs |
|---|---:|---:|---:|
| B minus A | 8,541 | −22,140 to 39,221 | 9/20 |
| C minus A | 3,106,973 | 2,966,139 to 3,247,807 | 20/20 |
| D minus C | 9,757 | −7,589 to 27,102 | 13/20 |
| D minus A | 3,116,730 | 2,970,402 to 3,263,057 | 20/20 |

D minus C is the primary comparison for the incremental value of reports. Its interval includes zero before extraction costs. The other comparisons are exploratory. Replication measures random variation within the simulator, not uncertainty about the assumptions. Separately, comparisons.csv resamples 100 parent identifiers with replacement 10,000 times within the reference history, retaining each parent's four lots. Those intervals address variation across parent mixes.

### Mechanism and assumptions

A new integrated generator combines the earlier four pilot methods. It does not concatenate their CSVs. The reference seed 51001 creates 500 orders per month for 60 months. Four families have 25 parent identifiers each. Fifteen stations are labels with identical policies. Each parent has one critical item and nine routine kit codes. Only the critical item constrains supply. Routine costs are bundled. These codes are hypothetical and do not establish compatibility.

Critical materials are a €30 actuator bearing, €4,600 wheel half, €3,200 logic board and €520 backlight. Each parent has a baseline need probability drawn uniformly from 12–48%, multiplied by 0.7 below age 15 or 1.4 otherwise. Ages range from 3 to 25. Four fifths of parent types experience discontinuation between months 19 and 58. A common monthly spot outage probability rises from 6% to 25% at discontinuation, then by 3.5 percentage points monthly up to 80%. The model does not predict discontinuation dates.

Of 147,593 generated lines, 125,204 were issued, 132,318 visible in ERP and 145,746 visible after adding reports. A line is a unique job and material pair. The generator assumes 8% commercial declines before ordering, full ERP visibility on completions, 65% line capture on blocked jobs and 88% complete report availability. Missing reports are random. No PDF parsing or false-positive extraction is modelled.

The matched forecast is (visible positive jobs + 1)/(all comparable jobs + 2), by parent and age band. Missing lines therefore understate demand. Both models estimate sourcing risk from 24 prior simulated checks using (misses + 1)/26. Multiplying the two rates forecasts potential material blockage if pursued. Year four uses months 1–35 and year five uses 1–47, leaving one month for maturity. Year-five Brier scores across 6,000 units improved from 0.18858 to 0.18738 for material need and 0.12151 to 0.12076 for blockage. Lower is better.

### Commercial decision

Months 50, 53, 56 and 59 supply 400 five-unit lots drawn from year five. Each lot has a budget of 1.45 times its parent's serviceable price. No transfers between lots are permitted. Ask prices are 27–78% of sale value. Repair, fixed costs and net exit proceeds are respectively 14%, 3% and 13% of that value. Sale is certain if unblocked. Commercial declines only affect historical documentation. The buyer independently chooses among all candidates.

For a spot-only unit the ceiling equals sale less repair and fixed costs, minus need probability times the expected cost of needing the part. That cost is its price if available or the lost net recovery if blocked. All policies enumerate the 32 acquisition subsets. A and B source after inspection. C and D can also prepay for zero to two guaranteed items at the same unit price. Demand counts use an exact distribution assuming conditional independence. Reserved items serve demand first. Unused inventory incurs 10% holding cost with no residual credit. No carry-over is modelled. The scenario maximising expected contribution under budget is chosen before outcomes are revealed.

### Implications and checks

In the reference run D minus C varied from +€40,655 with a budget multiplier of 1.0 to −€44,760 at 2.2. With complete ERP capture the difference was zero by design. High assumed disruption, guaranteed advance access at spot prices and certain resale favour reservation. Before deployment, measure actual pre-order premiums, salvage proceeds, resale delays and report quality. Compare feasible alternatives using dated supplier records and historical quotations. Prioritise a reservation test on scarce shared items. Approve an extraction investment only if incremental gains persist after costs.

### Reproduce

Use Python 3.10+ and NumPy. Run python run.py, python repeat.py and python verify.py from the extracted directory. The scripts replace generated CSVs. Reference outputs and replication results are included. Use job to join intake, orders and lines_audit. Join sourcing by parent and month. Every line in lines_audit is synthetic truth. Filter on visibility before using it. Never supply the current outage or current inspection to a buyer. The standalone bids file covers A and B. Portfolios lists purchased jobs and reservations for all four policies. The verification script independently recalculates all 6,400 portfolio cash flows and 16 totals.
