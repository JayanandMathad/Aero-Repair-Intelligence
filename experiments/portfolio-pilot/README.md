# Aero Repair Intelligence | Pilot 04
## Should a buyer reserve a scarce bearing before buying the assemblies?

This standalone synthetic study revisits the €30 bearing. It isolates procurement timing and portfolio selection. It uses no real aircraft compatibility information or fitted estimates from the earlier pilots. All amounts are euros per 30-day planning period.

### Decisions and timing
Two already-owned assemblies O1 and O2 enter every plan. Select any subset of six fictional compatible offers A–F and zero to four guaranteed bearings before inspection. The €52,000 limit covers new acquisitions and advance purchases only. All other costs are charged against contribution. Acquisition costs of owned units are sunk. Each selected unit incurs €800 for inspection and holding. The final result includes recoveries from existing assets, so differences between policies are more informative than absolute returns.

Each unit independently needs either zero or one bearing with probability given in assemblies.csv. A common disruption affects all on-demand orders with probability 0.50, independently of demand. If the source works, unlimited bearings are available at €30 each within the deadline. Use reserved stock first. In a disruption allocate scarce bearings in descending order of sale value minus repair cost minus exit proceeds. Every supported unit sells. Other units realise net exit proceeds at day 30. A delay is not assumed to establish obsolescence. Repair costs exclude the bearing. Unused prepaid bearings incur €5 each with no terminal credit or later reuse.

For each plan the program sums across all demand combinations and both supply states using their exact probabilities. Contribution equals successful sales less repair costs, plus exit proceeds, less new acquisitions, inspection, advance and spot procurement and unused inventory charges. The objective maximises expected contribution. It does not impose a target service level. The joint policy can always reproduce the other policies, so its in-model advantage is expected by construction.

### Reading the results
- policies.csv compares the best spot-only acquisitions, the best advance stock for that fixed basket (sequential), and simultaneous choice of both (joint). The 13 scenarios change one base input at a time. See the scenarios dictionary in model.py for exact values.
- frontier.csv fixes the order quantity and reselects the acquisitions. The switch from B to D occurs at two bearings.
- fixed_basket.csv keeps C, D and F plus the two owned units for every row. The fifth bearing requires relaxing the four-unit limit. Its net gain of €82.22 includes its €30 price and the cost of unused stock. The first bearing protects a riskier portfolio than the optimised spot basket. Do not mix the two tables.
- stress.csv holds each original decision fixed while varying actual conditions. Regret is the gap to the best decision under the revised assumptions. With reliable supply the base joint plan trails the revised optimum by €555.49.
- The model favours reserving several bearings because the assumed exposure dwarfs the price. With guaranteed timely sourcing the optimal advance quantity falls to zero. At an advance price of €2,500 and unchanged spot price, it falls to two. These are illustrative stress tests.

### Reproduce and validate
Run python model.py in this folder with Python 3.10+ and assertions enabled. It regenerates all CSVs. Checks cover probability totals, policy ordering, full coverage, guaranteed on-demand supply and complete disruption. No sampling error arises from enumeration. Parameter uncertainty remains. Validate configuration compatibility, joint replacement patterns, disruption rates, timing, recovery prices, carrying costs and resale demand with dated records before using any amount commercially. A future study should estimate demand with and without inspection history, freeze both policies and evaluate on unseen orders.
