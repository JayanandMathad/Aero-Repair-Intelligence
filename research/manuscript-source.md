# Aero Repair Intelligence
## From Historical Component Inspection Reports to Actionable Aftermarket Intelligence
@ Jayanand Mathad
@ Independent research manuscript | 29 December 2026

# Abstract
Aircraft component repair inspection reports contain visit-specific information about observed conditions, required materials, corrective work and repair outcomes, yet these records may remain dispersed across document repositories. This study proposes Aero Repair Intelligence (ARI), a research framework for converting historical inspection reports into structured, evidence-linked knowledge and investigating its value for six aviation aftermarket decisions. A targeted public-document study informed a relational schema and a prototype for PDF extraction, terminology standardisation, knowledge creation and pattern discovery. A separate fictional dataset of 30,000 repair visits was reused for business application experiments, including material dependency, obsolescence screening, acquisition, demand forecasting, cost prediction and supplier benchmarking. Under simulated reporting assumptions, material requirement visibility increased from 89.65% to 98.75%, while aggregate demand underestimation decreased from 9.65% to 1.35%. Other experiments produced mixed or inconclusive results. An enriched synthetic dataset demonstrated conditional improvements in repair cost prediction and condition-adjusted supplier comparison, including negative-control tests. These results establish a methodological basis for further empirical investigation, not proven commercial savings or real-world predictive performance.
@ Keywords: aviation aftermarket; inspection intelligence; repairability; material dependency; obsolescence; demand forecasting; repair economics; supplier benchmarking.

# 1. Introduction and research background
Aircraft component repair generates a substantial amount of information over the service life of an asset. Each repair visit can involve an initial complaint, workshop findings, inspection or test results, material requirements, a proposed work scope, completed repair activities and a final disposition. Although these documents are essential to individual repair orders, their collective informational value may not be fully realised when they remain accessible primarily as separate attachments.

The aviation aftermarket creates a particularly interesting decision context because the value of a repairable component is often linked to a network of lower-value subcomponents. Organisations acquire used components, including material removed from retired aircraft, and attempt to restore them to a serviceable condition. Acquisition does not guarantee successful repair. A component that appears commercially attractive can later require material that is expensive, scarce or no longer manufactured. The absence of one relatively inexpensive item may jeopardise the value of the entire asset.

At the same time, a strategy of simply holding large inventories of low-demand materials can expose the organisation to carrying costs, write-offs and tied-up working capital. Procurement and lifecycle management therefore need to understand which subcomponents are actually required in repair, how frequently those requirements arise, and which of them create material commercial exposure.

## 1.1 Information beyond transactional records
Conventional enterprise resource planning (ERP) systems provide essential information on purchase orders, stock levels, material consumption, invoices and repair transactions. They may also contain structured workshop findings, depending on the organisation's existing systems and practices. ARI does not assume that ERP lacks these capabilities or that the aviation industry has failed to develop structured repair data exchange.

The question is whether information recorded within historical inspection documents adds commercially relevant knowledge that is not already accessible in the organisation's structured data. A material that was recommended but never ordered, a proposed replacement that could not be completed, or the reason a repair was abandoned may not produce the same transaction history as a successful repair. The distinction between a required material and a consumed material is therefore central to this research.

For example, consider an illustrative €100,000 component whose repair requires a €30 retaining ring. If that ring is unavailable, the component may be commercially compromised. The example does not imply that every missing ring causes scrapping, or that its absence is the only issue. It demonstrates the type of dependency that an inspection history could help identify and that material master data alone may not reveal (see Fig. 1).

~ 1|The business problem: a small material dependency can threaten a valuable component.

## 1.2 Research gap and missing decision capability
Existing approaches to document intelligence, maintenance data exchange, lifecycle management, demand forecasting and supplier performance evaluation offer relevant methodological foundations. The research opportunity investigated here is the integration of these approaches around historical component repair inspection evidence, at the level of an individual repair visit and its affected subcomponents.

The missing capability is not simply the ability to read a PDF or predict a failure. It is the ability to connect what was observed, what was required, what was proposed, what was completed and what prevented completion, across thousands of repairs, and make that knowledge available for future business decisions. Establishing that such a capability is genuinely missing in a particular company would require an audit of its existing systems.

## 1.3 Research question and objectives
**Research question:** How can aviation aftermarket organisations systematically extract, structure and analyse historical repair inspection reports to generate actionable technical, operational and commercial intelligence?

The study has three linked objectives. The first is to establish a traceable information architecture for inspection reports. The second is to demonstrate reproducible analytical methods for discovering repair knowledge. The third is to investigate incremental business value across six applications, using controlled synthetic tests and clearly separating information visibility, analytical performance and verified economic impact (see Fig. 2).

~ 2|Conceptual framework: source information, ARI processing, business applications and decisions.

# 2. Research design and data
The study combines exploratory document analysis, prototype development, computational experiments and a proposed empirical validation framework. Its central principle is that data availability is not equivalent to data accuracy, predictive usefulness or financial value. Inspection-derived information must pass evidence and identity checks before it is eligible for analysis.

! Table 1. Research evidence and experimental datasets
| Evidence branch | Scope | Purpose |
| Public document review | Six component record packages across five categories; two adjacent commercial/estimate examples | Identify fields, documents and distinctions in repair reporting |
| Manual prototype | Four public component packages; 34 structured observations | Demonstrate a traceable relational information model |
| Automated extraction | Three public packages; six rendered pages | Test extraction, standardisation and relationship proposals |
| Fictional graph benchmark | 120 visits for 60 fictional serial numbers | Verify frequency, association, time and sequence calculations |
| Integrated fictional history | 30,000 visits; 100 parent types; 1,000 material codes; 60 months | Compare business applications using existing simulated data |
| Enriched fictional history | Same 30,000 visits; 25,737 simulated completed-repair invoices | Evaluate cost prediction and condition-adjusted station comparison |

The public documents provide examples of what workshop records can contain. They are not a representative sample of industry practice and are not used to estimate real replacement rates. The synthetic datasets are separate from the public evidence and were constructed to test the behaviour of the methodologies under specified assumptions. The enriched history reuses the original visit identifiers instead of creating a second, unrelated repair population.

A comparative experiment uses the same cases and decision horizons for two information conditions: a conventional baseline based on ERP or other operational data and an augmented model using that information plus inspection-derived features. Where possible, analytical methods are held constant to isolate the influence of inspection information. More complex algorithms are treated as candidates rather than assumed improvements (see Fig. 3).

~ 3|Matched experimental design for assessing incremental inspection intelligence.

# 3. Development of the ARI framework
The development process follows five information-processing stages, followed by translation into business decision intelligence and validation (see Fig. 4).

~ 4|Sequential research and development process, including evidence review gates.

! Table 2. Research and prototype workflow
| Stage | Method | Output |
| 1. Document discovery | Targeted review and manual coding | Field dictionary and source register |
| 2. Extraction | Native PDF text and optical character recognition (OCR) | Evidence-linked candidate records |
| 3. Standardisation | Controlled vocabulary and context rules | Consistent terms, status and assertions |
| 4. Knowledge creation | Visit identity and constrained relationship rules | Evidence-linked repair knowledge graph |
| 5. Intelligence discovery | Frequency, association and longitudinal analysis | Reproducible descriptive patterns |
| 6. Business application | Evidence-to-decision mapping | Six decision applications and hypotheses |
| 7. Business validation | Matched comparisons and simulation | Conditional experimental outcomes |

## 3.1 Stage 1: Document discovery and information model
The public-document review examined a range of electrical, mechanical, cabin and auxiliary power unit records. It identified several distinct information classes: parent component and visit identity; incoming complaint or requested service; inspection findings; affected material or subsystem; proposed action; recorded completed action; testing; and final disposition. Where available, quantities, alternative material condition, exclusions and contractual or scheduling conditions were stored separately. A working dictionary of 109 candidate fields was created. It is not a requirement that every report contain all of these fields.

The prototype relational database was designed around the repair visit rather than the PDF page. A visit can have several reports or document revisions. Six linked entities represent repair stations, repair visits, documents, evidence, extracted facts and relationships. This makes it possible to connect a part number and serial number to the correct visit, retain the original evidence location, and distinguish factual observations from inferred or proposed relationships (see Fig. 5).

~ 5|Conceptual repair information database architecture and evidence traceability.

For instance, a workshop report can record an initial unsuccessful functional test, a contamination finding, cleaning and a subsequent successful test. These are separate observations. Another report can list electronic materials while recording a different completed replacement; a listed material should not automatically be counted as installed. Similarly, an empty material table is not proof that no material was consumed. These distinctions informed the information model.

## 3.2 Stage 2: Automated PDF extraction
The extraction prototype uses Python, PyMuPDF and Tesseract for native PDF text retrieval and OCR of rendered pages. An important practical assumption is that individual repair stations may use recurring document formats, although formats can change over time. Layout profiles and rule-based field extraction can therefore be developed incrementally for each supported format. Unseen layouts, orientation problems and missing fields must still be handled explicitly.

The prototype preserves page-level text and identifies candidate component identities, findings, service requests, test results, material references and reported outcomes. Exact-document hashes help detect repeated input files. Candidates retain their source page and extracted-text line, allowing reviewers to return to the original evidence. Conflicting part or serial numbers are held for review rather than silently corrected. The prototype supports a limited set of material layouts and is not a general-purpose table-recognition or production document-processing system. The multi-level evaluation approach of OmniDocBench [1] provides a methodological reference for future evaluation of text, table and layout recognition; the benchmark itself was not applied in this study (see Fig. 6).

~ 6|PDF extraction process and evidence review decision flow.

## 3.3 Stage 3: Data standardisation
Repair reports may use different terminology for comparable conditions, and similar words may describe different states of evidence. A controlled vocabulary of 27 English-language terminology rules was implemented with contextual qualifiers. The same concept can be recorded differently depending on whether it was observed, suspected, explicitly absent or conditional.

! Table 3. Illustrative semantic distinctions
| Source meaning (paraphrased) | Standard concept | Evidence status |
| A corroded surface was observed | CORROSION | Stated finding |
| Corrosion was suspected | CORROSION | Uncertain |
| No corrosion was found | CORROSION | Negated |
| Replacement was recommended | REPLACE | Proposed |
| Replacement was recorded as completed | REPLACE | Performed |
| Replacement depends on further findings | REPLACE | Conditional |

Each interpreted mention retains its original wording in the development database, source location, rule version, category, stage and assertion state. Repeated mentions are flagged for review rather than automatically removed. A stated observation is not the same as a human-verified observation. Proposed, approved and performed actions are kept distinct.

## 3.4 Stage 4: Knowledge creation
The repair knowledge graph represents the relationships between parent components, visits, findings, materials and actions. Its intended evidence path is:

> Repair visit → Parent component → Inspection finding → Affected material → Proposed action → Completed action → Disposition

Figure 7 illustrates the evidence-linked relationships.

~ 7|Illustrative evidence-linked repair knowledge graph. The labels describe a fictional example.

The prototype proposes relationships using bounded text contexts and matching subject, clause or material identifiers where supported. Negated, uncertain and conditional assertions are excluded from positive relationship proposals. A relationship is not accepted merely because two expressions appear near each other. Verified identity, approved mentions and reviewer justification are necessary before a proposed edge is promoted to a confirmed relationship.

The graph is not an authoritative engineering system. It can organise historical evidence, but it does not establish cause, confirm approved interchangeability, release a component to service or supersede engineering and quality procedures.

## 3.5 Stage 5: Intelligence discovery and mathematical modelling
Once a visit has a reviewed identity and eligible observations, several analytical methods become possible. Frequency analysis counts distinct visits rather than repeated text mentions. Association rules measure recurring co-occurrences using the support and confidence framework established by Agrawal and Srikant [2]. Temporal analysis examines recorded changes in rates across comparable periods. Sequential analysis follows eligible successive visits for the same verified part and serial number.

= Recorded frequency: P(A) = n(A) / N
= Support(A, B) = n(A ∩ B) / N
= Confidence(A → B) = n(A ∩ B) / n(A)
= Lift(A → B) = Confidence(A → B) / P(B)

Here, N is the number of eligible comparable visits and n(A) is the number containing event A. A lift greater than one indicates positive co-occurrence in the analysed sample, not cause or a population-level prediction. A missing event cannot be treated as absence unless the relevant inspection coverage is established. Successive recorded visits describe a documented sequence, not necessarily component operating life or failure probability.

# 4. Technical prototype results
The manual reference prototype contained 34 observations from four public workshop packages. Three visit identities were marked checked and one was held because serial readings conflicted. These internal review statuses have not undergone independent double-review validation. The automated test branch was evaluated separately.

! Table 4. Public-document prototype results
| Development measure | Result |
| Candidate fields in dictionary | 109 |
| Manual observations / packages | 34 / 4 |
| Automated test packages / rendered pages | 3 / 6 |
| Extraction candidates | 36 |
| Standardised candidate mentions | 57 |
| Potential duplicate flags / unclassified mentions | 6 / 1 |
| Development terminology checks passed | 25 / 25 |
| Proposed / human-verified graph relationships | 4 / 0 |
| Eligible automated visits for discovery | 0 |

The OCR experiment exposed conflicting part-number readings in two files and missed expected certificate fields on a heater document. A one-character identifier error can wrongly combine unrelated repair histories. Consequently, the public automated branch produced no admissible visit-level pattern results. This is a material limitation, not an extraction accuracy measurement. The test cases were development examples, not held-out documents.

## 4.1 Fictional pattern discovery benchmark
The separate 120-visit dataset contains 60 fictional serial numbers, each with two visits. It includes 754 candidate mentions, repeated entries and 120 held mentions. The deliberately constructed dataset tests whether the analytical implementation handles distinct visits and different event categories correctly.

! Table 5. Fictional benchmark frequency results
| Recorded event | Distinct visits | Share of 120 |
| Wear | 30 | 25.0% |
| Corrosion | 24 | 20.0% |
| KIT-7 proposed | 38 | 31.7% |
| KIT-7 recorded as performed | 32 | 26.7% |

In this constructed benchmark, 24 of 30 wear visits also contain a performed kit event. Support is 20%, confidence is 80% and lift is 3.0. Wear increases from 12 of 60 eligible visits in 2024 to 18 of 60 in 2025, a ten-percentage-point difference. Of 12 first recorded visits containing wear, three have corrosion at the next recorded visit. These values demonstrate the calculation and not an observed industrial repair pattern. The six-count difference between proposed and performed kit events does not establish why work changed.

# 5. Business applications and hypotheses
The strategic objective of ARI is to build a reusable organisational knowledge asset from inspection evidence. Six applications are investigated below. All business examples are hypothetical. Each application requires the inspection data to be assessed together with relevant existing operational and commercial information.

## 5.1 Material dependency intelligence
Material requirements are not always equivalent to fulfilled demand. Inspection reports can potentially identify materials recommended but not ordered, requirements on blocked repairs, proposed work that was not completed and parent-to-child dependencies. A simulated retaining ring required by only a minority of repairs may still be important if the parent component is valuable and the item is difficult to source (see Fig. 8).

~ 8|Illustrative parent-to-subcomponent dependency map; percentages denote hypothetical requirement frequencies.

A material dependency matrix connects each parent component to historically required subcomponents. Frequency and Pareto analysis can prioritise investigation; association rules can identify recurring combinations of materials. Exact part identity and required quantities must be checked before combining records. The working hypothesis is that inspection-derived requirements improve visibility beyond existing structured transactions.

= Pᵢⱼ = Nᵢⱼ / Nᵢ

Nᵢⱼ is the number of comparable visits for parent i recording a requirement for subcomponent j, and Nᵢ is the number with sufficient reporting coverage. This is an observed requirement frequency, not an engineering probability independent of case mix.

## 5.2 Obsolescence intelligence
Aircraft components can remain commercially relevant after the production of individual subcomponents ceases. An inventory system may identify low stock or a discontinued item, whereas inspection history may show how frequently that item is actually needed for repairs and which valuable parent components depend on it. The combined view could inform targeted supply-risk investigation, approved alternative sourcing, last-time purchases and inventory decisions.

The proposed approach evaluates expected future repair volume, material requirement frequency, conditional supply-related repair blockage and incremental commercial loss. The research hypothesis is that inspection-derived dependencies improve the prioritisation of obsolescence exposure. ARI itself does not predict manufacturer discontinuation dates or approve alternative parts.

= Eⱼ = Σᵢ Rᵢ × Pᵢⱼ × Sᵢⱼ × Lᵢⱼ

Rᵢ is expected repair volume; Sᵢⱼ is the conditional probability of a material-related block given requirement; Lᵢⱼ is the incremental loss if blocked. When dependencies overlap, portfolio aggregation must avoid double-counting the same loss.

## 5.3 Repairability and acquisition intelligence
Used-component acquisition requires assessment of purchase cost, likely repair expenditure and expected serviceable market value. Historical inspection evidence could supplement the existing acquisition process by identifying typical repair scope, recurrent material restrictions and reasons for unsuccessful repairs. The intention is to create an informed acquisition risk profile, not to authorise maintenance or predict airworthiness.

Consider two hypothetical components with an expected serviceable value of €45,000. Component A costs €15,000 to acquire, has expected repair expenditure of €12,000 and a 65% successful repair probability. Component B costs €18,000, has expected expenditure of €9,000 and a 90% probability. With zero residual recovery and repair expenditure incurred for every acquisition, expected contributions are €2,250 and €13,500 respectively. The higher-priced opportunity is more attractive under these assumptions.

= EV = pVₛ + (1 − p)Vᵣ − Cₐ − E[Cᵣ] − Cₒ

The expected contribution includes successful resale value Vₛ, residual recovery Vᵣ, acquisition cost Cₐ, expected expenditure E[Cᵣ] and other relevant costs Cₒ. Candidate methods include calibrated probability models and scenario simulation. Predictors must be available before acquisition; current findings discovered afterwards cannot be treated as pre-acquisition information.

## 5.4 Subcomponent demand forecasting
Historical material issuance can understate repair-generated requirements where demand was never fulfilled. Inspection intelligence could supplement consumption-based forecasting through recorded replacement requirements, expected repair volumes and comparable visit characteristics. Forecasting required material is distinct from forecasting actual consumption, customer sales or procurement orders.

= Dⱼ = Σᵢ Rᵢ × Pᵢⱼ × Qᵢⱼ

Qᵢⱼ is average quantity conditional on the material being required. For example, 1,000 anticipated comparable repair visits and a seal-kit requirement rate of 72% imply 720 expected kit requirements if one kit is required per applicable visit. Actual orders depend on stock, commercial approvals and sourcing decisions.

Candidate models include historical averages and intermittent-demand methods, with machine learning considered if it adds value on out-of-time tests. The hypothesis is that combining inspection requirements with conventional data reduces underforecasting and improves forecast accuracy.

## 5.5 Repair cost and pricing intelligence
Identical parent part numbers can have different incoming conditions and work scopes. Historical inspection records can potentially explain part of the resulting cost variation. Linking findings, material requirements and performed work with quotations, invoices, labour and contractual terms could support repair cost estimation and quotation evaluation.

Two prediction points are distinguished: before the current formal quotation but after inspection, and after the quotation is available. Information discovered later, including final invoices and completed labour charges, must not enter the predictors. Regression can provide a simple benchmark, with nonlinear models and prediction intervals investigated when empirical data are sufficient. An unexpectedly high quotation is grounds for a review, not proof of overcharging.

The hypothesis is that inspection-derived characteristics improve repair cost estimation over the existing available data at either decision point. Financial value would further require substantiated commercial action, pricing improvements or validated recovery.

## 5.6 Repair station intelligence
Supplier evaluations commonly use cost, turnaround time and repair outcomes. Differences may partly reflect the mix of components and incoming conditions allocated to each station, rather than supplier efficiency. Inspection-based variables could support comparisons that better account for case complexity, repair scope and material-related restrictions.

The proposed methodology combines descriptive benchmarking with case-adjusted regression and Lean Six Sigma statistical techniques where appropriate. Costs and turnaround times should be compared only after accounting for comparable component types, appropriate repair scopes, reporting quality and contractual terms. Observed differences can trigger supplier development investigations but should not automatically be interpreted as causal supplier effects.

The hypothesis is that adding inspection characteristics improves the ability to separate differences in case complexity from differences in supplier outcomes.

# 6. Integrated business validation
The integrated fictional history contains 500 orders per month for 60 months, across four component families, 100 parent identifiers, 1,000 material codes and 15 originally random station labels. Each parent has one critical simulated material and nine routine codes. The critical item alone constrains supply in the simulation. The historical generator assumes an 8% pre-order commercial decline rate, full ERP visibility on completed repairs, partial line visibility on blocked work and random report availability. Missing reports are not accompanied by realistic extraction errors.

Models use months 1–47 for training, leave month 48 unused and evaluate months 49–60. Material coverage is a descriptive full-history audit. The original acquisition experiment and its independent simulated histories are retained; they are not rerun or counted as a separate financial gain in the secondary experiments.

## 6.1 Material visibility
! Table 6. Simulated material requirements by observed repair status
| Repair status | Required | ERP visible | ERP + reports | Additional |
| Blocked | 10,916 | 7,114 | 10,511 | 3,397 |
| Completed | 125,204 | 125,204 | 125,204 | 0 |
| Declined | 11,473 | 0 | 10,031 | 10,031 |
| Total | 147,593 | 132,318 | 145,746 | 13,428 |

ERP visibility covered 89.65% of generated requirements; combined visibility covered 98.75%, an increase of 9.10 percentage points. The additional observations arise on blocked or commercially declined jobs. They are not necessarily lost sales, justified purchases or preventable scrapping events. The coverage improvement follows from the reporting assumptions in the generator. Real reports may be incomplete, inconsistent or already represented in other structured systems (see Fig. 9).

~ 9|Synthetic material requirement visibility and observed dependency frequencies for six example parent types.

## 6.2 Obsolescence screening
In the evaluation year, the model screened 100 parent-specific critical materials per month and ranked 20 per month using historical requirement probability, contemporaneous simulated sourcing checks and conditional contribution exposure. Identical screening capacity was used for both information conditions. The audit outcome includes potential blockage if every candidate were pursued, including declined cases.

! Table 7. Out-of-time risk screening results
| Evaluation measure | ERP | ERP + reports |
| Parent-month groups flagged | 240 | 240 |
| Potential blockages captured (of 975) | 336 | 333 |
| Simulated exposure captured | €12.372m | €12.152m |

The augmented approach did not improve this ranking. The result illustrates that better requirement visibility and improved probabilistic calibration need not yield better decisions at a restricted investigation threshold. Exposure is a hypothetical loss measure, not actual money recovered or saved.

## 6.3 Acquisition and procurement decisions
The original acquisition experiment evaluated 2,000 purchase opportunities in one reference history under four policies. A and B purchased using spot procurement, while C and D also allowed limited prepaid material reservations. A and C used ERP history; B and D added inspection history. The primary incremental contrast is D minus C, because both policies use the same joint procurement capability.

! Table 8. Reference acquisition experiment (fictional contribution)
| Policy | Acquired | Blocked | Contribution |
| A: ERP, spot procurement | 1,103 | 164 | €11,096,225 |
| B: Reports, spot procurement | 1,096 | 158 | €11,207,814 |
| C: ERP, joint procurement | 1,103 | 48 | €14,226,066 |
| D: Reports, joint procurement | 1,103 | 47 | €14,198,774 |

In the reference run, D minus C was negative €27,292, while the much larger gain from A to C resulted from the simulated joint procurement capability itself. Across 20 additional independent fictional histories, the mean D minus C contrast was +€9,757, with an approximate paired 95% interval from −€7,589 to +€27,102. Thirteen of 20 contrasts were positive. The interval includes zero before extraction and implementation costs.

The model assumes guaranteed advance access to material at the modeled price, no inventory carry-over and certain resale if unblocked, among other simplifications. The reference forecasting scores improved from 0.18858 to 0.18738 for critical material need and 0.12151 to 0.12076 for potential blockage (Brier score, lower is better). Improved probability estimates therefore did not establish reliable incremental contribution.

## 6.4 Subcomponent demand forecasting results
Historical monthly averages were compared on the same 12-month horizon for consumption-based, ERP-based and inspection-enhanced requirement forecasts. Planned repair volume was fixed in the synthetic history. An intermittent-demand benchmark based on the Syntetos–Boylan adjustment (SBA) [3] was also evaluated. Audit truth is the simulated material requirement, not fulfilled sales.

! Table 9. Aggregate held-out requirement forecasting
| Model | Forecast units | WAPE | Signed bias |
| Consumption mean | 25,808 | 38.00% | −12.74% |
| Consumption SBA | 23,633 | 40.25% | −20.10% |
| ERP mean | 26,723 | 37.63% | −9.65% |
| ERP + reports mean | 29,177 | 37.21% | −1.35% |

The true simulated aggregate requirement was 29,578 units. Weighted absolute percentage error (WAPE) is the sum of absolute errors divided by the sum of actual requirements. Signed bias is the sum of forecasts less actual requirements, divided by actual requirements. Thus, the augmentation substantially reduced aggregate underestimation but produced only a small reduction in total absolute error (see Fig. 10).

~ 10|Simulated evaluation-year demand forecasts and aggregate signed bias (percentages in parentheses).

Bootstrap resampling [4] was applied at parent-component level to account for clustering within the simulated history. Across all 12,000 material-month observations, the paired mean absolute error difference was −0.01033 units, with a parent-cluster bootstrap interval of −0.01483 to −0.00618. For the 1,200 critical-material-month observations alone, WAPE moved from 55.45% to 55.65% and the mean absolute error difference was +0.00294 (interval −0.00922 to +0.01454). That comparison does not establish a critical-material forecasting benefit. The resampling intervals reflect parent-mix variation within a single fictional history, not real-world uncertainty.

# 7. Extended experiments: repair economics and supplier intelligence
The initial integrated history used a fixed repair bundle per parent, lacked actual quotation and invoice variation, and assigned stations randomly with identical policies. In the first cost-proxy test, baseline MAE was €729.64 versus €750.16 with reports, and observed station blockage rates varied despite identical policies. These limitations motivated a separate controlled extension, not a replacement of the earlier results.

## 7.1 Dataset enrichment and experimental design
The same 30,000 visit identifiers were retained. Synthetic request scope, severity, additional findings, quotations, invoices, cost components, labour hours and turnaround times were added. Existing material counts and critical-item requirements were reused. The extension records synthetic invoices and turnaround times only for 25,737 completed visits, with 20,686 training completions and 4,646 held-out completions (4,123 having available reports). Analysis therefore conditions on completion and cannot be generalised to failed or abandoned repairs.

Four scenarios were evaluated across ten independently generated augmentations of the same original history: no incremental inspection signal, moderate signal, strong signal and strong signal with no true station effect. The station case mix was intentionally varied; in the stress test, its association with the planted cost effect was deliberately adverse. The log-linear generating model incorporates parent, age, requested scope, month, station effect, inspection characteristics and random noise. Synthetic quotations share the conditional cost structure but have separate noise. Labour, material and bench amounts are a reconciled accounting split of the generated invoice, not independently validated cost functions.

For cost prediction, identical log-linear regression methods were fitted to baseline attributes and to baseline plus visible inspection characteristics. Pre-quotation comparison excludes the current quotation; post-quotation comparison includes it in both models. Models are trained only on historical completed visits. Report absence is preserved, and final invoice, realised work charges and audit-only latent fields are excluded from predictors.

## 7.2 Repair cost prediction
! Table 10. Mean absolute invoice prediction error (ten augmentation seeds)
| Inspection signal | Pre-quote ERP | Pre-quote ARI | Post-quote ERP | Post-quote ARI |
| None | €1,128 | €1,128 | €1,128 | €1,128 |
| Moderate | €1,580 | €1,401 | €1,500 | €1,398 |
| Strong | €2,629 | €1,839 | €2,005 | €1,814 |

The moderate-signal case reduces pre-quotation mean absolute error by 11.3% and post-quotation error by 6.8%. With a strong signal, the corresponding differences are 30.0% and 9.5%. The moderate pre-quotation paired mean difference is −€179 (approximate 95% augmentation-seed interval −€195 to −€163); post-quotation difference is −€102 (−€112 to −€92). All ten moderate-signal replications favour augmentation for both moments. When there is no incremental inspection signal, the difference is practically zero (see Fig. 11).

~ 11|Synthetic repair cost prediction error by inspection signal strength and decision point. Percentages show MAE change relative to ERP.

The result is a conditional feasibility demonstration. The generating relationships were specified by design, and the fitted model matches the generating functional form. The intervals reflect augmentation randomness, not independent industrial histories. A lower prediction error is not equivalent to an invoice saving.

## 7.3 Condition-adjusted repair station benchmarking
The comparison estimates station-level effects in the held-out completed population after normalising for component characteristics, age, requested scope and time. The augmented model also controls for recorded inspection complexity. Because the scenario has known planted station effects, it is possible to compare the estimated ranking against the synthetic truth.

! Table 11. Moderate-signal station effect recovery (ten-seed means)
| Outcome and measure | ERP adjusted | ARI adjusted |
| Repair cost: rank agreement | 0.704 | 0.988 |
| Repair cost: log-effect MAE | 0.0516 | 0.0129 |
| Turnaround time: rank agreement | 0.937 | 0.992 |
| Turnaround time: log-effect MAE | 0.0322 | 0.0146 |

Rank agreement is measured using Spearman correlation. In a separate negative-control scenario, no genuine station cost differences were introduced, but incoming case mix varied. The baseline regression generated an average estimated highest-to-lowest cost effect spread corresponding to approximately 54.0%; the augmented regression produced approximately 8.7%. The true spread is zero. Rank agreement is undefined in that scenario.

The interpretation is that observed supplier cost differences may partly reflect case complexity. Inspection information could help distinguish the two, but the result does not establish that actual suppliers differ, or that a regression adjustment can eliminate all selection bias. The synthetic confounding is deliberately constructed; actual supplier allocation, approved scopes, commercial terms and repair duration drivers require independent evaluation (see Fig. 12).

~ 12|Synthetic condition-adjusted station benchmarking and no-effect negative-control test.

# 8. Discussion and consolidated findings
The research supports the distinction between information, decision and economic value. Increased information coverage can be demonstrated in a controlled simulation. It may improve estimates and reduce bias, but it need not improve the particular operational decision for which the estimate is used. Even an improved decision does not guarantee net financial benefit after implementation costs.

! Table 12. Consolidated application assessment
| Application | Result under tested assumptions | Research priority |
| Material dependency | Additional recorded requirements, not proof of real coverage | Validate matched report/ERP evidence |
| Obsolescence | Screening performance not improved | Examine actual supply histories and thresholds |
| Acquisition | Incremental contribution inconclusive | Validate price, recovery and availability |
| Demand | Lower aggregate underestimation; critical-item benefit unestablished | Test actual requirements and inventory impact |
| Repair economics | Conditional prediction improvement | Obtain dated invoices and quote-stage data |
| Repair station | Conditional case-mix recovery improvement | Validate comparable supplier and scope data |

Material dependency intelligence provides the clearest initial evidence-to-decision pathway because requirements can be reconciled directly against transactional records without requiring complex prediction. Repair economics and condition-adjusted supplier benchmarking are important complementary hypotheses, particularly if actual report characteristics explain commercially relevant differences that are not already captured by conventional systems.

The findings are not uniformly positive. Obsolescence screening did not improve at the selected threshold. Acquisition effects were uncertain, and critical-item aggregate forecast accuracy did not improve. These outcomes are retained because a useful research framework should identify where a new information source helps and where it does not, rather than assume that all applications justify investment.

# 9. Economic assessment and empirical validation
The eventual investment justification should distinguish direct information-retrieval capacity from verified commercial gains. Potential financial mechanisms include avoided unsuccessful acquisitions, avoided material-related repair loss, reduced premium sourcing, lower stock-related costs, substantiated quotation discrepancies and faster analyst investigations (see Fig. 13).

~ 13|Validation pathway from information accuracy to an economically defensible investment decision.

= Annual net benefit = Verified incremental benefits − annual operating costs
= ROI = (Total verified benefits − total costs) / total costs × 100%

Implementation, extraction review, integration, security, exception handling and ongoing governance costs must be included. Labour capacity released is not necessarily a cash saving. Shared benefits must not be added twice, and modeled risk exposure or prediction-error reductions must not be treated as realised financial gains. No empirical ROI is claimed in this study.

## 9.1 Proposed independent validation
An authorised company pilot should begin with one component family for which historical reports and related ERP records can be reconciled. A wider layout test may sample, for example, 300 visits across 15 stations, subject to availability, risk and statistically justified sample sizing. A common subset should be double-annotated by independent reviewers. The later time period and unseen report formats should be reserved for evaluation.

The information validation will measure exact identifier and quantity match, precision, recall and F1 for findings and actions, relationships verified, evidence-location correctness, abstention quality and analyst review time. It should explicitly distinguish missing, illegible, negated, proposed and performed evidence.

The analytical validation will use the same decision dates and cases for conventional and augmented approaches. Forecasts should use chronological splits, with a visit and its revisions kept together. Compare calibration, absolute error, signed bias, supplier case-mix adjustment and decision outcomes. The cost and supplier tests should be based on dated quotes, invoices, work scope and turnaround times; selective repair completion, missing documentation and supplier allocation require analysis.

The economic validation should assess decisions that could realistically change, with dated evidence and a credible comparison group. A prospective trial, counterbalanced analyst study or suitably designed retrospective decision study can establish information-retrieval improvements; stronger designs are required for claims of prevented losses or causal supplier performance improvements.

## 9.2 Limitations
The public-document sample is small and non-random, with limited layout and longitudinal coverage. No independent extraction accuracy benchmark has yet been established and the automated public branch has no eligible visit-level observations. The fictional datasets implement specific reporting, sourcing, market and cost assumptions; they do not represent actual industry distributions. No model incorporates realistic extraction errors or full organisational costs. Several analyses are exploratory and the simulation intervals do not capture uncertainty about underlying assumptions or generalisability. The enriched station effects and cost relationships were deliberately planted.

The research is independent and does not rely on confidential company records. It does not assert that a specific organisation lacks existing capabilities. It does not provide repair authorisation, approved interchangeability, airworthiness decisions, production-grade security validation or demonstrated commercial savings.

# 10. Conclusion
Aero Repair Intelligence proposes a systematic way to transform historical inspection reports from isolated documents into a traceable, reusable knowledge asset. The research develops an information architecture, a PDF extraction prototype, a standardisation method, evidence-linked relationships, descriptive intelligence discovery and six business application experiments.

The strongest initial opportunity lies in identifying the material requirements and repair context that may not be captured by conventional transaction history. The experiments also establish conditional methodologies for inspection-enhanced cost prediction and condition-adjusted repair station evaluation. Other applications produced modest or inconclusive outcomes, underlining the importance of separating information improvement from operational decisions and realised financial gains.

The next step is independent validation with authorised historical repair records and matched operational data. ARI should be evaluated by the accuracy of its evidence, the incremental quality of business decisions and the verified economic benefits it enables, rather than by the complexity of the technology itself.

**Data and code availability.** The independent project holds prototype scripts, structured example exports, source registers and separately identified fictional benchmark archives. The research experiments can be reproduced from the project archives. Access to any future company data would require appropriate authorisation and governance.

**AI assistance.** AI-assisted tools were used.

@ Preliminary independent research manuscript; not peer-reviewed.

# References
[1] Ouyang, L., Qu, Y., Zhou, H., Zhu, J., Zhang, R., Lin, Q., et al. (2025). OmniDocBench: Benchmarking diverse PDF document parsing with comprehensive annotations. Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition. https://doi.org/10.1109/CVPR52734.2025.02313
[2] Agrawal, R., and Srikant, R. (1994). Fast algorithms for mining association rules in large databases. Proceedings of the 20th International Conference on Very Large Data Bases, 487–499. https://vldb.org/dblp/db/conf/vldb/vldb94-487.html
[3] Syntetos, A. A., and Boylan, J. E. (2005). The accuracy of intermittent demand estimates. International Journal of Forecasting, 21(2), 303–314. https://doi.org/10.1016/j.ijforecast.2004.10.001
[4] Efron, B. (1979). Bootstrap methods: Another look at the jackknife. The Annals of Statistics, 7(1), 1–26. https://doi.org/10.1214/aos/1176344552
