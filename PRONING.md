# Where did 2.8 hours a day come from?

The [June 2025 WHO COVID-19 guideline, pp. 30–32](https://iris.who.int/handle/10665/381920) makes a conditional recommendation for awake prone positioning in selected severely ill hospital patients receiving oxygen or non-invasive ventilation. In its practical advice the panel suggests **2.8 hours per day** as a reasonable target. On the same page it lists the optimal duration as an open question.

These statements fit together. A clinician can use what patients managed in trials to set an initial goal. Establishing that this particular duration improves outcomes relative to another requires a different comparison.

## The effect of offering prone positioning

Page 31 links to an [updated review for WHO](https://files.magicapp.org/guideline/be40cb35-5101-4307-8ae6-06b5694bf575/files/Proning_systematic_review_-_FINAL_r581736.docx) with a search dated 30 January 2023. Section 3 plots 326 intubations among 1,538 intervention participants and 376 among 1,470 controls. Pooling the 17 trial risk ratios gives **0.836 (95% CI 0.740–0.944)**, matching the guideline after rounding. This comparison estimates the effect of assignment to the strategies studied.

One row merits a sensitivity check. The WHO review uses 6 versus 5 for COVID-PRONE. The [trial](https://doi.org/10.1136/bmj-2021-068585) reports those counts for ventilation, which includes bilevel pressure support. The reviewers might have obtained additional information. With only the published ventilation limits and matching time windows, allowing all 42 intubation pairs changes the pooled risk ratio to anywhere from **0.829 to 0.839**. This calculation holds all other rows fixed. [Other reviews used different counts](findings/ST-014.md).

## The duration patients achieved

The [original BMJ review](https://doi.org/10.1136/bmj-2022-071966) reports 2.8 hours per day with an interquartile range of 2.2–5. Its Table 1 describes 13 trials with duration information. Ten give daily figures, two give totals over 72 hours and one gives the longest session. Converting the longest session into daily time would require knowing how often patients turned prone and how long the other sessions lasted.

Here are four ways to summarize the published rows. Each study row gets one vote, including each of the six national trials in the Ehrmann collaboration.

| Rows included | Rows | Median hours per day |
|---|---:|---:|
| Original daily figures plus both 72-hour totals divided by three | 12 | 2.80 |
| Same, using COVID-PRONE’s own daily estimate of 2.5 hours | 12 | 2.80 |
| WHO update, all rows explicitly reporting hours per day or per 24 hours | 12 | 3.65 |
| Same daily rows restricted to those in WHO’s intubation plot | 10 | 3.05 |

The first two calculations both put 2.5 and 3.1 in the middle. Taking medians of the lower and upper halves gives quartiles of 2.0 and 4.95 in the first scenario, 2.2 and 4.95 in the second. The latter reproduces the reported summary to one decimal. This is one possible reconstruction. The review does not specify that exact recipe. Early discharge shortens observation, and the [Johnson trial](https://doi.org/10.1513/AnnalsATS.202011-1466RL) reports a mean with a confidence interval. Dividing its total by three is a fixed-window convention.

The updated daily rows add Fezzi and Gopalakrishnan and leave out both 72-hour totals. Restricting to the plot also drops Kharat and Qian. These summaries mix means and medians over different follow-up periods. None recovers the median patient's daily experience. The differences illustrate sensitivity to the choice of summary and provide no reason to replace the guideline target with another number.

## The effect of prescribing a longer duration

The BMJ review tested a five-hour split between trials (interaction p = 0.22). Its trial-level regression gave p = 0.19. Neither test locates an optimum. Patients who deteriorate early can have fewer hours available to spend prone.

A [later randomized trial](https://doi.org/10.1007/s00134-024-07545-x), published after the WHO evidence search, assigned patients to a prolonged strategy or shorter usual care. The groups achieved medians of 12 and 5 hours per day. Intubation occurred in 35/205 versus 56/204 participants (risk ratio 0.62, 95% CI 0.42–0.90). This directly informs that choice of strategy. It leaves open what would happen if patients were assigned targets of two versus three hours.

[Calculation and pinned sources](findings/checks/target.py) · [What does a measurement leave out?](DECISIONS.md)

The calculation extracts the duration column from the linked WHO update and uses a manual transcription of the intubation plot. It pools log risk ratios by inverse variance with zero between-study variance, adds 0.5 to each cell of single-zero trials and omits double-zero trials. The sensitivity range describes possible point estimates under those assumptions. It is separate from sampling uncertainty.
