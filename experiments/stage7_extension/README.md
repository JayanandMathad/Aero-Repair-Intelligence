# ARI Stage 7 extension — Repair cost and repair station intelligence

## Purpose
Prior Stage 7 had no actual invoice/TAT variation and no genuine station effects. This secondary synthetic experiment extends the **existing** ARI-Integrated-Pilot.zip by adding commercial and inspection fields to the same 30,000 fictional visit IDs. It does not replace the earlier results or transform the simulated history into empirical evidence. No new repair visits or source PDF extraction are involved.

## Reproduce
Place the existing source archive alongside this extracted folder. Python 3.10+ with pandas, numpy and scipy:
    python analyse.py ../ARI-Integrated-Pilot.zip
Default: 10 augmentation seeds 73101–73110, 4 scenarios each. A source hash and audit counts are in source_manifest.csv. The held-out 12 months are months 49–60; train months 1–47, leave month 48 unused. Only completed repairs are included in cost/TAT modeling (25,737 overall, 20,686 train, 4,646 holdout; 4,123 holdout have reports). This conditions conclusions on completion, not a population-wide prediction before knowing whether repair will proceed. To reproduce the first moderate scenario's joined dataset, use original intake/orders by job and synthetic_augmentation_reference.csv. The augmentation retains all 30,000 keys and contains blank invoices/TAT for non-completed visits. Only derived records are stored in this archive.

## Synthetic assumptions
Baseline fields: parent, repair station, age, month, requested repair/overhaul, report availability, and (post-quote only) received hypothetical quote. Current inspection fields: ordinal condition severity 0–3, routine material count, critical material requirement and additional finding. These are visible only where a report is available. The first, fourth and request fields are newly simulated; material counts and critical requirements come from the old archive (not new data). Original statuses and station labels are unchanged. The generator creates an inspection case-mix shift correlated with station labels and negatively correlated with planted cost effects to stress-test confounding; this is a deliberate simulation assumption, not observed behavior. True station cost log effects have spread 0.30; TAT effects 0.36. An additional scenario removes actual station differences but retains case-mix differences. Random quote and invoice noise are independent conditional on the generating model.

The invoice uses a log-linear synthetic function of prior bundle reference, baseline attributes, true station effect, inspection characteristics multiplied by signal strength, and noise (log SD 0.24). Quote uses the same conditional mean with independent log SD 0.18 noise, not the realized invoice. TAT uses a separate log-linear function with log SD 0.28. Labor, material and bench amounts are a synthetic accounting split of the invoice, not independently validated cost functions. Labor hours derive from labor charge divided by a fictional station hourly rate. No actual charge, quote, labor or supplier performance data were accessed. Real cost distributions, approval bias, contract rates, timing, material shortage, extraction error and selection of repair station need empirical validation.

## Tests
Same log-linear regression and same holdout for conventional ERP vs ERP+report fields. Pre-quote means after current inspection but before formal quote; post-quote includes quote as baseline information for both models. Fit on training data and use training residual smearing to estimate arithmetic invoice amount on holdout. Audit-only latent fields, current final invoice, labor, material charge and TAT are never input predictors. For station benchmarking, estimate retrospective risk-adjusted station effects on the same held-out completed population, using raw normalized cost or baseline- and ARI-adjusted regression. Compare estimated centered log station coefficients to planted truth. Spearman correlation is undefined in the no-station-effect case. This is a case-mix recovery benchmark, not external causal estimation or true supplier ranking.

Scenarios:
* null_report: inspection factors have zero additional influence; station effects remain.
* moderate_report: inspection coefficient multiplier 0.5; station effects remain.
* strong_report: multiplier 1.0; station effects remain.
* strong_report_no_station_effect: multiplier 1.0 and zero true station effects; station case mix varies.

## Outcomes (10-seed averages)
Cost MAE before quote:
* Null EUR 1127.91 ERP vs 1128.14 ARI (no improvement).
* Moderate EUR 1579.75 vs 1400.83 (-11.33%).
* Strong EUR 2628.83 vs 1839.40 (-30.03%).
After quote: moderate EUR 1499.75 vs 1397.60 (-6.81%); strong EUR 2004.99 vs 1814.31 (-9.51%). Null EUR 1128.00 vs 1128.22. Moderate pre-quote paired ARI-minus-ERP MAE -178.92, approximate 95% seed-variation interval [-194.87,-162.98]; moderate post-quote -102.15 [-112.45,-91.85]. These intervals reflect only newly sampled synthetic noise and case-mix variation; not independent real repair histories or uncertainty about assumptions. MAE reductions are accuracy improvements, not financial savings.

Moderate station cost rank agreement with planted truth (Spearman): baseline 0.7043 vs ARI 0.9875. Centered log effect MAE 0.051625 vs 0.012923. TAT rank agreement 0.9368 vs 0.9918; log effect MAE 0.032227 vs 0.014550. With true station effects zero but strong case mix, ERP produces average estimated cost effect spread 0.431966 log points (exp(spread)-1 ~54% ratio); ARI produces spread 0.083848 (~8.7% ratio). This illustrates reduced spurious variation but does NOT establish that actual repair stations differ or that adjustment will work in practice. Rank in a no-effect scenario is undefined. Differences were planted and the model form matches the data generator: favorable conditional feasibility demonstration, not proof.

## Files
* synthetic_augmentation_reference.csv: all 30,000 original job keys with added synthetic data for moderate scenario seed 73101. Audit fields explicitly marked.
* cost_runs.csv, cost_summary.csv, cost_paired.csv: held-out prediction metrics.
* station_runs.csv, station_summary.csv: station effect recovery metrics.
* reference_cost_predictions.csv, reference_station_effects.csv: reference predictions and station diagnostics.
* source_manifest.csv: source SHA, data split.
* analyse.py and run.log: executable analysis and terminal audit.

Next empirical step: obtain paired dated inspection reports, pre-quote data, actual invoices and TAT from authorized company records. Independently validate report extraction and compare models against actual workflow, controlling for repair scope, contracts, supplier assignment, case mix, missing reports and non-completion. No ROI estimate from fictional prediction error.
