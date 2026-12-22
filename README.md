# SheetTrace

A medical paper is a record of patients, and each step away from them can lose something: from a person to a row of data, from rows to a table, from a table to the abstract, from a study to a review, and from there to an AI. SheetTrace looks for places where the loss can be shown. The aim is to learn how well medical papers stand for the patients behind them, and what an AI that learns from those papers will get wrong.

There are two lists. The first is papers whose own posted data cannot be the patients the paper describes: people entered twice, one group copied from another, a column that measures something else, or a headline result that the posted data do not give. The second is numbers printed in papers, mostly about COVID-19, that cannot all be right. Each entry gives the exact rows, table or figure, and says what still holds.

<!-- counts -->
In 42 papers the posted data cannot be the patients the paper describes, or do not give the result it reports. Two separate checks agree on each, and in 29 of them the main result falls or the data cannot carry it.

156 findings about printed numbers were checked again. 146 hold, though 88 of our own pages needed a correction. 8 turned out not to be errors in the paper. 2 concern only the copy at PubMed Central, not the paper. 4 of them are in the first list too.
<!-- /counts -->

## Papers their own posted data contradict

Worst first, by how completely the paper falls. Each page gives the rows and columns, the results with each person counted once, what holds, and how to see it in a spreadsheet.

**Checked by two AI systems separately; no person has checked it yet.** For ST-157 to ST-186 both ran on the same company's model. Another company's model was then asked to refute each page from the file. It overturned none and asked for corrections to six, five of which were made; the sixth asked for a public file that we had already checked. Earlier, shown 8 of these papers without our findings, it found 7 bad and passed one, ST-159, as sound, because it looked only for whole repeated rows. ST-187, ST-188 and ST-190 were checked by two companies' systems, neither shown the other's answer. ST-189 and ST-191 to ST-194 were checked twice by one company's. The other four were found by one company's system and checked by another's. Where their numbers differ, the page gives both.

<!-- data -->
1. A paper saying zinc protects against the lung disease COPD used the answer to a thyroid question as COPD, zinc in single foods as blood zinc, and 4,274 people as 67,502. [ST-157](findings/ST-157.md)
2. A study of 12,566 New York babies says those born in the pandemic weighed 545 grams less at birth than earlier babies, but in its own data file both groups average 3,115 grams. [ST-187](findings/ST-187.md)
3. In a trial of bowel preparation before surgery, the 72 control patients' blood results are the other arm's results shifted by a fixed number: exactly in four columns, and in most rows of nine more. [ST-158](findings/ST-158.md)
4. In a study of a blood test for stroke, all 31 healthy controls are copies of stroke or mini-stroke patients in the same file with some values changed, so there is no healthy group to compare with. [ST-159](findings/ST-159.md)
5. A study of 45 women in three posture groups holds 22: one group of 15 is three women, another is five, and with each woman counted once no result is left. [ST-160](findings/ST-160.md)
6. A study of 261 COVID deaths holds 45 different patient records, entered up to 11 times with the age changed, and 19 of them are both an early and a late death, which is what the study compares. [ST-063](findings/ST-063.md)
7. A chest drain trial counts 114 patients twice, and its headline, 36 hours of drainage against 51, uses hours exactly 10 lower than the file's own days column gives, in every row of the new-tube arm. [ST-161](findings/ST-161.md)
8. A COVID study of 826 patients holds 206 different patient records, each repeated four or five times. [ST-026](findings/ST-026.md)
9. A trial says ibuprofen eased illness in 16 calves infected with the virus RSV, but in its own data the treated calves were no less ill, 179.8 against 170.9 on its score, and the one that had to be put down was on ibuprofen. [ST-188](findings/ST-188.md)
10. A trial of Schroth exercises for scoliosis prints the change inside the exercise group as if it were the gain over the control group; between the groups its posted data show no clear difference (P=0.11). [ST-189](findings/ST-189.md)
11. A statin trial in prostate cancer analyses 70 men who are 35 men entered twice, so its 18 deaths are 9 and most of its differences between the arms go. [ST-162](findings/ST-162.md)
12. A study of metformin and vitamin B12 counts 412 patients who are fewer than 180, some entered up to 13 times with a new B12 intake each time, and its headline link is no longer significant. [ST-163](findings/ST-163.md)
13. In an intensive care study of 123 patients, the last 48 have the same albumin, coma score, cough strength and secretions, in the same order, as the first 48, beside different ages and days on the ventilator. [ST-164](findings/ST-164.md)
14. In a study of 223 people with diabetes, long runs of blood results are copied from one set of patients to another, up to 49 patients in a row, in six laboratory columns. [ST-165](findings/ST-165.md)
15. In a trial of 72 women, three of the four groups have the same 18 heights in the same order, and nobody's BMI fits her own height and weight. [ST-166](findings/ST-166.md)
16. A gene study of 70 COVID-19 samples publishes a table where 54 of the 70 columns are copies of three others. [ST-124](findings/ST-124.md)
17. A study saying eyes in Gaucher's disease are no different from healthy eyes lists one patient's eyes again as a healthy control, and its own numbers show a large difference. [ST-167](findings/ST-167.md)
18. A model to predict fatty liver scored 0.85 when 'verified' in 11,562 other people, but that score comes from fitting a new model to those people; the original model, tested on them, scores about 0.70. [ST-190](findings/ST-190.md)
19. A study testing whether patients give the same answers a week later used the first week's answers again: 175 of 195 second-round rows are copies, and 117 of the 208 'male' patients are marked female. [ST-168](findings/ST-168.md)
20. In a study of 406 back surgery patients, disability scores repeat every 147 rows and hospital bills every 95, so the scores are not each patient's own. [ST-169](findings/ST-169.md)
21. A study of 1,348 pupils says heavier only children are protected from depression, with an odds ratio of 0.19 and an interval of 0.34 to 0.86 that does not contain it; long runs of its blood results are copied between pupils. [ST-191](findings/ST-191.md)
22. A catheter trial of 300 women holds between 182 and 193, at least four of them in both arms, and women entered as free of infection reappear as infected. [ST-170](findings/ST-170.md)
23. An exercise trial of 39 people holds at most 31 or 32, with identical results filed under two different exercise arms and five of the 13 controls copied from other controls. [ST-171](findings/ST-171.md)
24. In a trial of vibration for back pain, the 32 patients share 13 and 17 sets of 'before' readings for the two back muscles, so the reported gains start from other patients' numbers. [ST-172](findings/ST-172.md)
25. A study of 1,300 newborns holds between 716 and 741, with blocks of up to 150 babies pasted again in the same order, and its finding about girls goes. [ST-173](findings/ST-173.md)
26. A study of 1,745 pupils entered three schools twice, and with the 228 copies removed the difference in school grades in its abstract is no longer significant. [ST-174](findings/ST-174.md)
27. In a study of 250 stroke patients the last 73 are copies of earlier ones, and nine who died in the first copy were discharged in the second. [ST-175](findings/ST-175.md)
28. A survey of 255 tuberculosis patients holds 182, and one of its risk factors for late care, being underweight, disappears. [ST-176](findings/ST-176.md)
29. A trial of phone support for new mothers says it raised postnatal visits, but its own Table 5 shows the opposite, 54.8% with support against 79.6% without, and 27 of the 743 women are copies. [ST-177](findings/ST-177.md)
30. A vaccine survey of 874 women is one file entered twice over, so they are at most 437, and the direction of its result holds. [ST-064](findings/ST-064.md)
31. In a study of 209 cancer patients, at least 31 are earlier patients again with the same weight at five time points and a slightly different age and hospital bill. [ST-178](findings/ST-178.md)
32. A study setting blood pressure targets in sepsis counts 2,203 of its patients twice, and in 889 of them the two copies disagree on whether the patient had atrial fibrillation. [ST-179](findings/ST-179.md)
33. A study of 717 operations on the neck artery lists 86 of them twice, so 631 were done, and its rate of re-narrowing changes little. [ST-180](findings/ST-180.md)
34. In a CPR trial, the group that used the feedback device in both training and testing is 16 people entered twice, and the main result stands without the copies. [ST-181](findings/ST-181.md)
35. In a contraception trial of 764 women, the last 27 carry the household details of 27 earlier women, 13 of them with a different outcome, and the main result stands without them. [ST-182](findings/ST-182.md)
36. In a Brazilian study of hepatitis in people with HIV, the 1,098 patients in the comparison group have only 376 different virus counts between them, so its comparison of virus levels is empty; the hepatitis rates stand. [ST-192](findings/ST-192.md)
37. A survey of the cervical cancer virus HPV in 500 women repeats 9 interviews exactly under new codes and about 12 to 30 more nearly so, and the overall rate hardly moves. [ST-183](findings/ST-183.md)
38. A COVID study of 819 patients lists 5 of them twice exactly and about 22 more with a few fields changed, at least one as a survivor in one row and dead in the other, and its main risk factors stand. [ST-184](findings/ST-184.md)
39. A study of 500 consecutive thyroid surgery patients includes 21 to 24 repeats, some with the age changed by decades, and its main finding stands. [ST-185](findings/ST-185.md)
40. In a trial of writing lessons in 20 classes, one whole control class of 14 pupils is made of pupils from two other classes with a few scores changed, and the main result stands. [ST-193](findings/ST-193.md)
41. In a dialysis trial, the last 38 of 89 patients have the ages of the first 38 in the same order, so its table of starting ages is not right, and the infection results do not use them. [ST-186](findings/ST-186.md)
42. In a nerve block trial of 84 women, about 43 have the weight of another woman, once for 17 in a row, so its table of the groups at the start and its painkiller doses are unreliable, while its blood results stand. [ST-194](findings/ST-194.md)
<!-- /data -->

A double paste or a wrong table join would explain several of these files, and the pages say where. The data are still wrong.

## Printed numbers that cannot all be right

**Checked by AI systems from two companies. Not yet by a person.** OpenAI's Codex found these findings on 21 December 2026. Anthropic's Claude then went back to every source paper, recalculated each one and looked for an ordinary explanation. Of the 64 findings that change a main result, 60 were then attacked by a further check that tried to refute them, and so were 19 of the rest. None fell. Eleven moved down a rank. A search for further contradictions in the same papers added some, each read by a second checker.

Nothing here says why a number is wrong. Many look like copying slips.

### Errors that change an answer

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

In the JSON, `people` marks the papers in the first list. `status` is the result of the second check and `matters` runs from 3 (care or policy could rest on it) to 0 (nothing changes for a reader). `dois` are the papers in question. `sources` are papers we only compared them with.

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
