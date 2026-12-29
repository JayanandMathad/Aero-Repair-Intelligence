Aero Repair Intelligence | Local PDF intake prototype

Windows
1. Extract the complete ZIP first. Use Python 3.10+ and install Tesseract OCR with English and orientation data (eng and osd) for scans. Place tesseract on PATH or in the standard Program Files location.
2. Copy examples/Test.pdf to inbox. Double-click Run-Windows.cmd. First use needs internet to install PyMuPDF in a local virtual environment. The extraction code sends no documents online.
3. Inspect output/review.csv and output/files.csv. Import identifier columns as text to preserve leading zeroes. The demo folder already contains the expected results. Use a fresh output folder when starting a separate batch. Check the console for skipped documents. The files list only includes successfully staged documents.
4. For authorised documents, use a protected local directory. Raw text and filenames are stored without encryption. Do not mix test and company files. Check each candidate against the source before use.

Manual commands from this directory
python -m pip install PyMuPDF==1.26.6
python extract.py examples my_demo
python extract.py inbox output
python bridge.py ARI.sqlite output/ARI-stage.sqlite review-copy.sqlite

The optional last command needs your earlier ARI v1 database beside these scripts. It creates a new copy with provisional visits and facts on hold. It never replaces the existing database. Tested against a matching table fixture, not your original file. Each distinct PDF is a provisional visit. Review multiple visits, revisions and documents about the same visit before manually reconciling records. The SQLite pages table retains extracted text. Candidates point to page and extracted line, not physical coordinates. The original viewer is a static snapshot. Editing CSV files does not modify SQLite. There is no automatic approval.

Design
Native text is preferred on text-rich pages. Short or image-dominated pages use OCR with orientation detection. English label and keyword rules identify likely IDs, work requests, observations, actions and reported outcomes. Only the explicit pipe-separated example format supports quantity and material stage reliably. Stage tags are tentative. Negation, tables, ambiguous quantities, unlabelled text and multi-line findings require review. Missing is unknown. A document hash prevents exact duplicates in a batch. To repeat after improving OCR or rules use a new output directory. Review duplicate warnings manually.

Tests
One fictional native-text PDF yielded eight candidates including two distinct material stages. A rerun kept eight. For three public reports, six web-rendered pages were wrapped as image PDFs locally. The package excludes the source images and their OCR text. On the generator report and lavatory report, the certificate part number and workshop reading disagreed. Both conflicts triggered review. On the heater report, the certificate page yielded no recognised fields. This is diagnostic testing on development examples, not accuracy validation. No Windows GUI test was run.

Public example links omitted from public distribution. Raw reports are not included.
