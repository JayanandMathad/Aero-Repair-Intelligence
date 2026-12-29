# Aero Repair Intelligence | Stage 5
## What patterns can we defend from inspection records?

**Public audit.** Three documents, 57 held mentions, four proposed links, zero verified links and zero identified visits. No rate can be estimated. Header-only outputs in public-audit mean insufficient evidence. No public raw text or commercial records are included.

**Fictional demonstration.** See fictional-demo/results. A controlled example has 60 serials, two visits each, and 120 deliberately invented visits. This tests the arithmetic. It provides no evidence of real-world rates or causal effects. The generator inserts duplicate wear observations, proposals, separate completed work, complaints, uncertain findings and unapproved and negated observations. The tests check exclusions.

| Question | Worked example | File |
|---|---|---|
| How often is wear documented? | 30 distinct visits out of 120, or 25%. Duplicate mentions do not inflate it. | frequency.csv |
| Does kit use appear alongside wear? | 24 of 30 wear visits also record completed KIT-7 use. Across all visits 32 of 120 do. The ratio is 3.0. | associations.csv |
| Does the recorded share change? | Wear appears in 12 of 60 visits in 2024 and 18 of 60 in 2025, up 10 percentage points. | annual.csv |
| What appears on the next recorded visit? | Among 12 first visits with wear, four next visits also record corrosion. Findings can overlap. | sequence.csv |

The example has 38 proposals and 32 performed kit entries across distinct visits. No cause, customer rejection or actual stock movement can be inferred from the difference. A shared visit is weaker evidence than an explicitly reviewed link.

## How to run on your Stage 4 graph

Use Python 3.10+ and a command prompt in the extracted folder. The scripts use the standard library only. Keep the files on an authorised device because source extracts can be sensitive.

1. Run python discover.py "path/to/graph.sqlite" first-check
2. Read first-check/audit.csv. For empty output, check that Stage 3 mentions were approved and Stage 4 visit ID, reviewer, station, parent and serial were recorded. Stage 4 identities and mention approvals are distinct from relationship approvals. Copy date_template.csv and enter the verified inspection date for each known visit in YYYY-MM-DD format. Leave unknown dates blank. Do not substitute PDF print dates.
3. Run python discover.py "path/to/graph.sqlite" dated-check dates.csv with the edited dates file. Always choose a fresh output folder. The graph is read-only.
4. Run python test.py for automated checks. Run python fixture.py in a folder without an existing fictional-demo subfolder to regenerate the example from schema.sql. All scripts work offline.

## Reading the outputs

- audit counts track inputs, held mentions, reviewed links and eligible visits. A visit must have a reviewed identity and at least one approved eligible event. A fully reported visit and a partly reviewed visit can both enter this denominator. Finish document review and check comparable reporting coverage before interpreting shares.
- evidence maps event codes to individual source locations. Filter on the parent and event. Intersect visit IDs for a pair. Repeated mentions remain available for audit. The analysis treats material labels as supplied. Verify harmonised part identifiers before pooling stations.
- frequency counts each event once per eligible visit of the same parent part. Percentages describe recorded mentions. A missing mention is not a verified absence. Quantities are not added.
- associations lists ordered pairs observed in the same visit. Support is both divided by all eligible visits. Confidence is both divided by visits recording A. Lift is confidence divided by the recorded share of B. Tiny samples can produce very high lift. The table is exploratory, without statistical significance testing. Check reviewed_links for individually approved source relationships.
- annual compares each year with the preceding observed year, using dated eligible visits. Check gaps, changes of station, workload and reporting format.
- successive_visits identifies adjacent visits by exact parent part and serial, even across stations. An ambiguous date, unreviewed gap among identified visits or same-day tie excludes the whole serial history. Unidentified visits cannot be linked. Confirm serial uniqueness across manufacturers and record completeness first. Sequence counts next recorded findings, not failure probabilities or elapsed operating life.
- Data quality priority: assign verified visit IDs and dates, confirm the applicable part and serial, resolve replacements versus proposals, then manually check repeated evidence against original PDFs. The four graph links are review candidates, not a population sample.
