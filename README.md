# SheetTrace

[MIT + NO CLAUDE License (MITNC-1.0)](LICENSE) · [Upstream text](https://github.com/the-shop/mitnc/blob/c60939f0d38bcd3368c16680de33d2cf96adb87a/LICENSE)

The NC stands for No Claude. Commercial use is allowed subject to the licence, including its Anthropic exclusion and redistribution conditions.

A local research-integrity toolkit for checking numerical reuse in published spreadsheets. It answers two narrow questions. Do different columns contain the same ordered sequence? Do two aligned series differ mostly by a constant scale factor?

[Reviewed numerical observations](findings/README.md) · [Read the first audit](FINDINGS.md) · [Propose a test or discuss a failure mode](https://github.com/todd866/SheetTrace-public/discussions) · [Contribute a synthetic case](CONTRIBUTING.md)

## Try a known case in ten seconds

With Python 3.11 or later, from the directory containing this file, run

```sh
printf '1,2\n3,6\n4,9\n5,10\n' | python3 scaled.py
```

Three of four observations agree at scale 2. The input is two columns of positive numbers without headers. For each observed ratio the script counts ratios within relative tolerance 1e-12. The first largest cluster wins. This quadratic reference implementation is intended for small aligned samples. A unit conversion will also match. Group labels, row alignment, rounding and the expected controls all require review.

## Audit workbooks

Install stable Rust with Cargo and Python. Run from the repository root in a fresh environment.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
cargo build --locked --offline
python demo.py
python audit.py private-run study-a.xlsx study-b.xlsx
```

The demo creates two synthetic workbooks. Expect four windows, three distinct sequences and one cross-file match. To use your own files, skip demo.py and change the filenames. The output directory must be new. No network calls occur during the audit. Use only workbooks you have permission to analyse and run untrusted inputs in an isolated environment with resource limits.

- **trace.tsv** is private. Each candidate pairs the first occurrence with a later one. Addresses contain file SHA-256, worksheet XML number, column and starting row. The XML number need not equal the visible tab order.
- **input-hashes.txt** identifies the distinct files privately.
- **counts.json** contains counts only. Check small samples for inferential disclosure before sharing. The program never uploads results.

The Python reader visits numeric cells in conventional sheet-numbered XML parts. Formulas, gaps and nonnumeric cells break a sequence. The Rust index matches the floating-point representations of six consecutive distinct finite nonintegers down a column. It counts overlapping windows, not independent events. Duplicate files are skipped by digest. Order affects the first occurrence chosen for each sequence. A pattern seen in two files always produces at least one cross-file match. Dates stored as numbers and derived quantities stored as constants can generate uninteresting matches. Missing matches cannot rule out rounding, reordering, shorter runs, rescaling or other problems.

The reader limits individual file size to 32 MB and total declared uncompressed size per workbook to 300 MB. It retains one sheet in memory. The index uses memory proportional to the number of distinct windows. Inspect warnings and check workbook layout before treating a zero count as informative.

## PaperLibrary and plain JSONL

A manifest may carry a DOI, optional authors (semicolon-delimited text or an array of strings), and an optional rng_review object with a state. These commands also accept equivalent JSONL from other catalogs.

```sh
python catalog.py < catalog.jsonl
python overlap.py < small-cohort.jsonl > private-links.jsonl
```

The inventory counts normalized DOIs and existing external flags. Missing annotations mean unknown coverage. The second command joins documents sharing at least two distinct byline strings. Use a bounded cohort because common names can produce quadratically many links. Links are private sampling aids. Initials can collide and aliases can split one person into several strings. No author identification or risk scoring is attempted.

## What Lean verifies

The Rust classifier uses the following vocabulary. The check flag records whether an analyst reproduced a local pattern. It is supplied by the caller, never inferred from a link.

| Input | Unchecked | Checked |
|---|---|---|
| Bibliographic link | context | context |
| External report | external_lead | external_lead |
| Exact window | local_candidate | reproduced_pattern |
| Proportional series | local_candidate | reproduced_pattern |

The scanner always emits unchecked local candidates. To exercise the policy manually, run `printf 'classify\tscaled\ttrue\n' | target/debug/sheettrace`. The final summary line counts numerical windows only.

With elan and the pinned Lean toolchain installed, run `bash check.sh` inside the Python environment. Lean proves the constraints in [Policy.lean](Policy.lean). The suite checks the Rust output against Lean on every input and runs synthetic regression tests. This verifies the classification rules. It supplies no proof about workbook authenticity, user-supplied labels, scientific validity or intent.

This early release is for method review. Useful contributions include false positives, benchmarks and independent reproductions.
