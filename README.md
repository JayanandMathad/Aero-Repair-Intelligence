# Aero Repair Intelligence (ARI)

**Independent research by Jayanand Mathad.**

Can a missing €30 subcomponent put a €100,000 repairable aircraft asset at risk? This illustrative example motivates an investigation into whether historical inspection reports add commercially useful information beyond conventional ERP data.

ARI extracts structured evidence from repair inspection PDFs and studies six business decisions: material dependency, obsolescence screening, used-component acquisition, requirements forecasting, repair cost and condition-adjusted repair station benchmarking.

[Project website](https://jayanandmathad.github.io/Aero-Repair-Intelligence/) · [Read the research paper](docs/research-paper.pdf) · [Download complete research package](ARI-Research-Code.zip)

## Findings (synthetic experiments, not field performance)

| Measure | ERP baseline | ERP + inspection information |
| --- | ---: | ---: |
| Material requirement visibility | 89.65% | 98.75% |
| Aggregate forecast signed bias | −9.65% | −1.35% |
| Moderate-signal pre-quote invoice MAE | €1,580 | €1,401 |
| Moderate-signal station cost-ranking agreement | 0.704 | 0.988 |

The cost and station extension deliberately plants inspection signals and station effects. Critical-material forecast error did not improve, fixed-capacity obsolescence screening performed slightly worse, and incremental acquisition contribution was inconclusive. The public-document extraction experiment had zero eligible automated visits for analytics. No commercial ROI, airworthiness decision, or real-world predictive accuracy is established.

## Repository

- `research/`: final manuscript, source text and figures.
- `pipeline/`: PDF extractor, terminology standardisation, graph construction, SQL schema, pattern discovery and decision-evidence prototype.
- `experiments/`: original synthetic generators and analyses, preserved 30,000-visit reference archive and results.
- `requirements.txt`: Python dependencies.

Source-level real/public workshop reports and identifying extracts are not redistributed. The supplied PDF fixture, simulation data and graph demo are fictional. The aggregate public-document audit is included separately; never combine it with the synthetic history.

## Reproduce

Download and extract `ARI-Research-Code.zip` first. The archive is the complete, tested distribution, including the original binary fixtures, source archives, large datasets and full experiment results. Source scripts and compact result tables are also browsable directly in this repository.


Python 3.10+ recommended. The extraction tool can use Tesseract OCR (install separately for scanned documents).

```bash
python -m pip install -r requirements.txt
cd pipeline/pdf-extraction
python extract.py examples my_demo
cd ../data-standardisation
python normalise.py demo/ARI-stage.sqlite my-review
python tests.py
cd ../knowledge-graph
python tests.py
cd ../intelligence-discovery
python test.py
cd ../../experiments/stage7
python analyse.py ../ARI-Integrated-Pilot.zip --discovery ../ARI-Intelligence-Discovery.zip --output reproduced
cd ../stage7_extension
python analyse.py ../ARI-Integrated-Pilot.zip --output reproduced
```

The cost/station extension executes ten augmentation seeds across four scenarios by default. It may take several minutes or longer. The integrated generator and verification steps are documented in `experiments/integrated-pilot/Study.md`. Original results are retained; use separate output directories during reproduction. See each module's README for review requirements and limitations.

## Responsible use

The project is exploratory and not peer-reviewed. Exact part identifiers and material compatibility must be verified by authorized specialists. Do not upload proprietary or customer reports to this repository. Do not treat synthetic results as evidence of actual cost savings or supplier performance.

AI-assisted tools were used.
