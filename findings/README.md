# Reproducible observations

These records describe published numbers. They leave the cause open. We have no basis for assigning intent or estimating how often these issues occur across research. The selection was exploratory and followed several rounds of screening.

| Record | What can be checked | Open question |
|---|---|---|
| [ST-001](ST-001.md) | Fifteen records repeat in a CPR training workbook | At what stage did the repeats enter the data? |
| [ST-002](ST-002.md) | Adverse event totals disagree in two reports of one trial | Which count agrees with the original trial log? |
| [ST-003](ST-003.md) | Two trials report the same placebo outcome series | Did the trials use a planned common comparator? |
| [ST-004](ST-004.md) | Five entries under p-value exceed one | Are values or column headings misplaced? |
| [ST-005](ST-005.md) | Mixed alphabets disrupt literal searches in five PDFs | Which processing step introduced the characters? |
| [ST-006](ST-006.md) | Two baseline totals and four pairs of p-values need reconciliation | Did the tests use the printed denominators? |
| [ST-007](ST-007.md) | Heart failure counts differ between two tables | Was a neighbouring cell copied? |
| [ST-008](ST-008.md) | Day-three discharge counts sum to two against seven printed | Which discharge count should change? |
| [ST-009](ST-009.md) | Mortality counts and p-values disagree with their rows | Was the p-value column shifted? |
| [ST-010](ST-010.md) | Four estimates lie outside the reported intervals | Which interval methods were used? |

## Reproduce a check

Use Python 3.11 or later with curl and Poppler's pdftotext installed. From the repository root run

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install defusedxml openpyxl scipy numpy
python findings/checks/dhaka.py
```

Each check fetches published sources on demand and prints aggregate results. Compare the file hashes before interpreting a change. PDF extraction can vary by Poppler version. The article and supplementary materials retain their own terms. Do not upload source spreadsheets or participant records here.

## Corrections and reuse

[Open a correction](https://github.com/todd866/SheetTrace-public/issues/new) with the record ID, exact source location and a link to the correction or alternative analysis. We keep the ID, revise the entry and record the change in Git history. Publication here does not mean that another service or a journal has reviewed the finding. AI assisted screening, arithmetic checks and drafting. There has been no independent human adjudication by this project.

[JSON index](index.json) · [DOI crosswalk](observatory.csv) · [Web Annotations](annotations.jsonld) · [Integration notes](INTEGRATION.md)

Initial release, 21 December 2026 UTC.
