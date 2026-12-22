# Check a data file for copied numbers

Two checks. Both run on your own computer and send nothing anywhere. Use them on your own data before you share it, or on a file posted with a paper.

## 1. Copied rows

This one line finds rows that match an earlier row in every column but the first, in any order. One changed cell hides a copy.

```sh
python -m pip install pandas openpyxl pyreadstat
python -c "import pandas as pd; d = pd.read_excel('study.xlsx'); print(d.duplicated(subset=d.columns[1:]).sum(), 'of', len(d))"
```

It prints how many rows repeat an earlier row when the first column (usually an ID) is left out. For SPSS files use `pd.read_spss('study.sav')`.

A few copies are common. We counted them in 137 other SPSS files posted with COVID-19 papers in one journal, picked by size and not at random. The typical file had almost none (0.1% of rows), but 32 had more than 5% and 14 had more than a quarter. Short questionnaires match by chance. Long records with many measurements should not.

## 2. Copied runs of decimals

This finds six or more decimal numbers in a row, down one column, that appear again anywhere in the same workbook or in another one. You need Python 3.11 or later and [Rust](https://www.rust-lang.org/tools/install).

```sh
python -m pip install -r requirements.txt
cargo build --locked --offline
python demo.py
python audit.py demo-run study-a.xlsx study-b.xlsx
```

`demo.py` makes two small workbooks that share one run. The last line should report `"cross_file": 1`. Then use your own file names and a new folder name.

- `counts.json` has the totals. One long copied run counts many times, once for every six-number window in it.
- `trace.tsv` lists where each match sits: file fingerprint, sheet number, column and first row. It holds no data values. Sheet numbers follow the file, which may differ from the order of the tabs.

It reads `.xlsx` files up to 32 MB. It cannot see whole numbers, formulas, reordered rows, rounded or rescaled copies, runs with gaps, or six-number stretches in which any value repeats. **A zero is not a clean bill of health.**

## What each check finds

We ran both on public files behind the findings here.

| File | What is wrong with it | Copied rows | Copied runs |
|---|---|---:|---:|
| [ST-001](findings/ST-001.md), CPR training | 15 records entered twice, in a new order | 15 of 62 | 0 |
| [ST-024](findings/ST-024.md), blood metabolites | Patients share whole sets of values | 87 of 297 (295 patients and two other rows) | 1,230 |
| [ST-026](findings/ST-026.md), troponin | 826 rows, 206 different patients | 4 of 826 | 639 |
| [ST-065](findings/ST-065.md), anxiety survey | The second half repeats the first | 177 of 358 | not an .xlsx file |
| [ST-059](findings/ST-059.md), teaching survey | About 25 questionnaires repeated | 303 of 346 | not an .xlsx file |

Neither finds everything, so run both.

## Before you say anything

Most repeats are harmless: a plot sheet that reuses a results column, a shared control group, dates stored as numbers. Open both places, read the headings, and ask whoever made the file.
