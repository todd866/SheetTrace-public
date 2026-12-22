# SheetTrace

Numbers in published papers, mostly about COVID-19, that cannot all be right. Each one is traced to the exact table or figure, recalculated, and ranked by whether it changes anything.

<!-- counts -->
154 observations were checked again. 146 hold (87 of those pages needed a correction). 8 were withdrawn, not errors after all, or could not be confirmed.
<!-- /counts -->

**Checked twice, by two AI systems from different companies. Not yet by a person.** OpenAI's Codex found them on 21 December 2026. Anthropic's Claude then went back to every source paper, recalculated each one and tried to explain it away. Nothing here says why a number is wrong. Most look like copying slips.

## Errors that change an answer

Care or policy could rest on these.

<!-- top -->
| | What is wrong | What to do |
|---|---|---|
| [ST-010](findings/ST-010.md) | **Remdesivir plus antibodies was compared with no treatment, not single treatment.** The abstract says remdesivir plus antibodies beat single treatment in immunocompromised patients (hazard ratio 0.06). Table 4 compares it with no treatment. Against single treatment, Figure 5 shows p 0.119, with 9 combination patients. Three other entries are typing slips. | Do not cite the Viruses paper (10.3390/v15051199) as showing that combination beats single treatment. One of 9 against 16 of 42 patients got worse, p 0.119. |
| [ST-013](findings/ST-013.md) | **A doubled death risk came from using the wrong control group.** The review's doubled death risk in low D-dimer patients (RR 2.05, 1.28 to 3.27) used 1,046 controls instead of 505; corrected 1.08 (0.68 to 1.71). Separately, the RAPID trial's Table 1 and Figure 2 give opposite D-dimer group sizes. | Do not cite the review's low D-dimer mortality result. Do not pool RAPID by D-dimer group until its authors say which labels are right. |
| [ST-027](findings/ST-027.md) | **Wrong rows created a harm signal in an anticoagulation review.** Figure 3C uses wrong death counts for two studies and counts one trial twice (odds ratio 1.34, corrected 1.02). More important, the abstract's claim that full-dose treatment significantly cut clots in over-65s contradicts Table 4 (P = 0.53). | Do not use the intermediate-dose mortality results (Figure 3C and its Table 4 subgroups). Do not rely on the claim that therapeutic dosing significantly cut clots in patients over 65. |
| [ST-041](findings/ST-041.md) | **A calcifediol review counts one cohort twice, once as a randomised trial.** The review counts one Barcelona cohort twice: as a randomised trial, from a removed preprint, and as an observational study. Without the preprint, the randomised ICU result is 0.37 (0.09 to 1.58), not 0.36 (0.14 to 0.89). | Do not cite this review as randomised evidence that vitamin D reduces ICU admission. Two usable trials remain, and they give 0.20 (0.01 to 4.26). |
| [ST-042](findings/ST-042.md) | **One vitamin D trial is counted twice in the pooled COVID death result.** One French trial's deaths at 14 and 28 days are both counted in Figure 5B, with 89.6% of the weight. Counted once at day 28, the abstract's result is 0.61 (0.34 to 1.10), not 0.56 (0.34 to 0.91). Counted once at day 14, it is 0.40 (0.18 to 0.88). | Do not cite this review as evidence that vitamin D cuts COVID deaths. The French trial itself saw no clear benefit at 28 days. |
| [ST-093](findings/ST-093.md) | **The main results table contradicts itself in five of 19 rows.** Table 4, the main result, contradicts itself: in five of 19 rows the interval and p-value disagree, and one odds ratio lies outside its interval. Infections are 195 in the abstract and 202 in the text. | Do not use the odds ratios in Table 4, including masks 0.04 (0.02 to 0.43), in a review or guideline until the authors supply the regression output. |
| [ST-123](findings/ST-123.md) | **A review reports 18% Long COVID; its own numbers give about 35%.** This meta-analysis reports that 18.0% of COVID-19 survivors have Long COVID. Its own numbers point to about 35%. Leaving out any one study gives 34.6% to 36.9%, and pooling the 14 plotted studies by its stated method gives 35%. | Do not cite 18% as the prevalence of Long COVID from this review until the journal explains it. The paper's own data support about twice that. |
<!-- /top -->

[All findings, in order of consequence](findings/README.md)

## If you wrote one of these papers, or use one

Each page says what would settle the question. If we are wrong, [open an issue](https://github.com/todd866/SheetTrace-public/issues/new) with the record ID and the place in the paper. We will correct or withdraw it on the page itself.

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

The papers came from an exploratory screen, so the counts here say nothing about how common such errors are. A screen can flag a paper for the wrong reason, and so can we. No authors or journals had been contacted when this was written.

## Licence

[MIT + NO CLAUDE (MITNC-1.0)](LICENSE), with the conditions stated there.
