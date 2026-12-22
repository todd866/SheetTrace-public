# SheetTrace

A medical paper is a record of patients, and each step away from them can lose something: from a person to a row of data, from rows to a table, from a table to the abstract, from a study to a review, and from there to an AI. SheetTrace looks for places where the loss can be shown. The aim is to learn how well medical papers stand for the patients behind them, and what an AI that learns from those papers will get wrong.

The first step is below: numbers in published papers, mostly about COVID-19, that cannot all be right. Each one is traced to the exact table or figure, recalculated, and ranked by whether it changes anything.

<!-- counts -->
156 findings were checked again. 146 hold, though 88 of our own pages needed a correction. 8 turned out not to be errors in the paper. 2 concern only the copy at PubMed Central, not the paper.
<!-- /counts -->

**Checked by AI systems from two companies. Not yet by a person.** OpenAI's Codex found them on 21 December 2026. Anthropic's Claude then went back to every source paper, recalculated each one and looked for an ordinary explanation. Of the 64 findings that change a main result, 60 were then attacked by a further check that tried to refute them, and so were 19 of the rest. None fell. Eleven moved down a rank. A search for further contradictions in the same papers added some, each read by a second checker.

Nothing here says why a number is wrong. Many look like copying slips.

## Errors that change an answer

Care or policy could rest on these.

<!-- top -->
| | What is wrong | What to do |
|---|---|---|
| [ST-027](findings/ST-027.md) | **Review calls a clot benefit in over-65s significant; its P value is 0.53.** The abstract says full-dose treatment significantly cut clots in patients over 65. Table 4 shows no significant effect (odds ratio 0.41, 0.03 to 6.56, P = 0.53). Figure 3C uses wrong death counts for two studies and counts one trial twice. Corrected with the same method, its 1.34 becomes 1.02; neither is significant. | Do not rely on the claim that therapeutic dosing significantly cut clots in patients over 65. Do not use the intermediate-dose mortality results (Figure 3C and its Table 4 subgroups). |
| [ST-041](findings/ST-041.md) | **A vitamin D review counts one cohort twice, once as a randomised trial.** The review counts one Barcelona cohort twice, once as a randomised trial from a removed preprint. Without that entry, the trials-only risk ratio for intensive care is 0.37 (0.09 to 1.58), no longer significant, not 0.36 (0.14 to 0.89). The overall result for all study types stays significant. | Do not cite this review as randomised evidence that vitamin D reduces ICU admission. Another of its four trials has been retracted. The two that remain give 0.20 (0.01 to 4.26). |
| [ST-042](findings/ST-042.md) | **One vitamin D trial is counted twice in the pooled COVID death result.** The review counts one French trial's COVID deaths twice, at 14 and at 28 days, with 90% of the weight. Counted once, the abstract's relative risk of 0.56 (0.34 to 0.91) becomes 0.61 (0.34 to 1.10) at day 28, which is not significant, or 0.40 (0.18 to 0.88) at day 14, the trial's own main time point. | Do not cite this review as evidence that vitamin D cuts COVID deaths. The French trial reported fewer deaths at 14 days, its main time point, but no longer at 28 days. |
| [ST-123](findings/ST-123.md) | **A review reports 18% Long COVID; its own numbers give about 35%.** This review says 18.0% of COVID-19 survivors have Long COVID. Its own results contradict that: 34.6% to 36.9% whichever study is left out, and about 35% when its 14 plotted studies are pooled. Do not use 35% either: for at least seven of the 14 studies the plotted value does not match the study's own paper. | Do not cite 18% from this review, and do not put 35% in its place. At least seven of the 14 study values behind it differ from what the studies report. Take the prevalence from the studies themselves, with their definition and follow-up time. |
<!-- /top -->

[All findings, in order of consequence](findings/README.md)

## If you wrote one of these papers, or use one

Where a question is still open, the page says what would settle it. If we are wrong, [open an issue](https://github.com/todd866/SheetTrace-public/issues/new) with the record ID and the place in the paper. We will correct or withdraw it on the page itself.

## Check your own reference list

`python findings/build.py --compare papers.csv` lists the findings about any paper in a CSV with a `doi` column. The same data is available as [JSON](findings/index.json), [CSV](findings/observatory.csv) and [Web Annotations](findings/annotations.jsonld). Nothing is uploaded.

In the JSON, `status` is the result of the second check and `matters` runs from 3 (care or policy could rest on it) to 0 (nothing changes for a reader). `dois` are the papers in question. `sources` are papers we only compared them with.

## Check your own spreadsheet

[METHODS.md](METHODS.md) explains the local tool that finds repeated runs of numbers within and between workbooks. It makes no network calls.

## Also here

- [Where wrong numbers end up, and how to catch them](evaluation/README.md): which reviews and guidelines repeated some of them, and the quick checks that would have caught them.
- [WHO's 2.8 hours a day of awake proning](PRONING.md): where that target came from, and what trials have found since.
- [lean/](lean): machine-checked proofs of the arithmetic behind some of the findings. `bash check.sh` runs them with the tests.

## Limits

The papers came from an exploratory screen, so the counts here say nothing about how common such errors are. A screen can flag a paper for the wrong reason, and so can we. We have not contacted any authors or journals.

## Licence

[MIT + NO CLAUDE (MITNC-1.0)](LICENSE), with the conditions stated there.
