Aero Repair Intelligence | Stage 4 | Repair knowledge graph
Open ARI-Graph.html for a fixed illustration. The public example is a paraphrase, separate from the fictional demo. The actual visit identity needs review. The visual does not update automatically.

Run locally in this extracted folder with Python 3.10+ and no extra packages. The demo folder already contains a graph of the eight fictional mentions in demo-results/standard.sqlite. Open examples/Test.pdf to check the source. Use demo/evidence.csv to see both sides of each proposed link. The verified and performed material exports start empty by design. Import identifiers as text.

For a new dataset
1. Use Stage 3 standard.sqlite from your own authorised local records. Copy its folder before reviewing. The bundled Stage 3 review tool records decisions in that working copy. For example, copy demo-results to working and run python review.py working
2. Run python graph.py working/standard.sqlite my-graph
3. Run python review_links.py my-graph
4. Inspect my-graph/verified.csv and performed_material.csv. Use queries.sql in a SQLite viewer. Run python tests.py for isolated checks.
Use a fresh graph folder after upstream changes. Review decisions are snapshot-specific. Retain the prior graph for audit. Data is plaintext and stays local. Protect it accordingly.

Model
Each document hash links to its mentions and their original page, extracted line, text, rule version, assertion and stage. These links preserve context for requests, tests, outcomes and unresolved observations. A reviewer assigns a single visit ID scoped across the dataset, station, parent part and serial after checking the document. Reuse an ID only for the same visit. Split multi-visit PDFs upstream first. The tool does not infer a visit from similar part or serial numbers. It never asserts that a complaint caused a finding.

Rules propose edges only within the same page and 14 extracted lines. A proposed finding-to-action link needs a shared subject or the same clause. Finding-to-material uses wording only. Proposal-to-performance uses matching action and subject or a matching material identifier. These are suggestions. Rejected, uncertain, conditional, negated and reported-only mentions cannot generate these links. OCR duplicates and broad terms can produce false matches. Check these manually. A link needs two approved mentions, confirmed document identity, a reviewer and justification before it appears in the verified view. A reviewed performed material can exist without a matching proposal. For quantities deduplicate overlapping evidence and revisions before aggregating. No automatic inventory posting.

Public test
The previous three public scans yielded 57 standardised mentions and four tentative links in one report. The other two produced no matches under these rules. This is a development check, not an accuracy estimate or a conclusion about those repairs. Raw public OCR is excluded. No commercial benefit is assumed. The HTML illustrates the public result and the fictional test separately.
