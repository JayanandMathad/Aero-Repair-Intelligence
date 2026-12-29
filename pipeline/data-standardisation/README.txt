Aero Repair Intelligence | Local standardisation pilot 1.0

START ON WINDOWS
Extract all files. Open demo-results/review.csv to see the eight synthetic observations from examples/Test.pdf. Import CSV columns as text to preserve identifiers. Python 3.10+ suffices for standardisation. No API or installation of AI models is needed.

Drag ARI-stage.sqlite from the PDF extractor onto Start-Windows.cmd. A fresh review folder opens. Double-click without dragging to use output/ARI-stage.sqlite when present or the demo otherwise. This launcher assumes python is on PATH. The package also includes the previous extract.py for convenience. Only PDF extraction requires PyMuPDF and Tesseract for scans. Use authorised local files only. Both SQLite and exports contain plaintext and may include sensitive identifiers.

COMMANDS (open a terminal in this folder)
python normalise.py demo/ARI-stage.sqlite my-review
python review.py my-review
python tests.py

For an existing extractor database replace demo/ARI-stage.sqlite with its path in quotes. Always choose a new output directory. Original files stay unchanged. Review in the terminal with the corresponding PDF open. Approve only after resolving warnings and matching the exact source line. Reject a wrong interpretation or skip ambiguous ones. Decisions are logged in standard.sqlite. Review and count CSVs are initial snapshots and do not update after terminal review. Re-running the classification creates a separate review set. There is no automatic update to the original ARI database.

WHAT EACH FILE MEANS
vocabulary.tsv is a local working vocabulary, not an industry standard. Edit patterns cautiously. Specific entries precede generic entries. Rule order matters where matches overlap. The version column includes a fingerprint of that file. English text only.
review.csv preserves document hash, filename, page, extracted line, source text and interpreted clause. The stage separates reported complaints, findings, proposed work, completed work and disposition. Stated means the source appears to assert something. It does not mean inspected or confirmed by a person. Uncertainty, conditions and negation are separate. A material quantity belongs to its stage. Never add proposed and installed quantities together.
counts.csv counts text mentions and distinct file hashes, not component failures, visits or actual material demand. It includes held and potentially duplicate candidates.
standard.sqlite is the review database. Query SELECT * FROM approved_findings for approved positive inspection findings only. The decisions table is created on terminal review. Never use aggregate mentions as visit-level rates.

TESTS AND LIMITS
The previous extractor generated 36 candidates from six rendered pages of three public report packs. Initial aggregate results are in Public-scan-counts.csv. The original reports and raw OCR are not included. Two documents had conflicting part numbers and one certificate had no detected fields. Repeated OCR can split into several flagged mentions. A duplicate flag is a prompt, never a deletion. Every row starts held. English regex rules can misread negation, mixed clauses, action timing, severity and OCR artefacts. IDs remain as read. No automated correction, station-specific mapping or finding-to-action causal link is implied. These are development tests, not independent accuracy estimates. Test on unseen station layouts with two reviewers before operational use.

Public example links omitted from public distribution. Raw reports are not included.
