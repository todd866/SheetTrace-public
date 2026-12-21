# Which questions get priority?

Falsifiability requires an observation that could count against a claim. A whole trajectory can supply such a test. Conversely, a threshold may be easy to test and still erase a difference that would alter the decision.

There are two empirical questions. Do investigators give greater priority to outcomes that are simpler to summarise? When summaries travel from trials to guidance to an AI system, how often do they merge situations in which the preferred action changes? Evidence for either on its own cannot establish the other.

## Exploratory registry comparison

Plan fixed before computing this contrast, 21 December 2026 UTC. Use the existing ClinicalTrials.gov records linked from the COVID literature screen. This is a selected set of trial references, not a random sample of registrations. Keep interventional studies. Use the current registered primary and secondary outcome names and time frames. No historical priority or causal interpretation is assumed.

Define two explicit types from wording. A longitudinal profile explicitly names a trajectory, time course, longitudinal pattern, repeated measures or serial measurements. A fixed-time reading explicitly names one numerical day, week, month or hour and lacks markers of change, interval, accumulation, repeated testing or event timing. Use mutually exclusive categories. Leave all other outcomes unclassified. These are text proxies for reporting structure. A fixed-time reading can be multidimensional and a trajectory can have a single model coefficient.

Within each trial containing both types, calculate the primary fraction in each type and subtract the longitudinal fraction from the fixed-time fraction. Average with equal trial weight. Report positive, negative and tied contrasts, an exact two-sided sign test on non-ties and a percentile interval from 10,000 trial resamples with seed 1400. If fewer than 20 trials contribute, treat the comparison as a feasibility result only. Check sensitivity to allowing repeated numerical time points in the longitudinal definition. Retain a deterministic sample of phrases for error review. Do not optimise the classifier against the direction of the result.

Later work needs blinded validation against protocols, comparison within clinical domains, pre-enrolment versions and a sampling frame that includes unpublished studies. A null or reversed result counts against the proposed pattern within this test. A positive result could also reflect clinical importance, timing, measurement cost or statistical power.

## Results from the linked registry sample

The 21 December 2026 UTC snapshot included 5,957 interventional registrations with 52,847 listed primary and secondary outcomes. The narrow rule classified 9,723 entries as single time and 45 as profiles. The broader rule classified 5,560 as profiles. The unit of analysis below is a trial with both types. The difference is the fraction listed as primary among single-time entries minus that fraction among profile entries.

| Wording rule | Trials | Higher for single time | Tied | Higher for profile | Mean difference in percentage points |
|---|---:|---:|---:|---:|---:|
| Explicit profile terms | 7 | 1 | 1 | 5 | −59.5 |
| Also accept lists of times | 375 | 203 | 127 | 45 | +26.8 |
| Symmetric filters, simple schedules only | 265 | 158 | 93 | 14 | +32.5 |
| Same outcome name within trial | 25 | 20 | 5 | 0 | +75.0 |

The explicit profile comparison fails our feasibility criterion. The trial bootstrap interval was −92.9 to −19.0 points and the sign-test p was 0.219. The two procedures target different quantities. Seven trials give little basis for bootstrap inference. Inspection also revealed that “longitudinal strain” can describe heart mechanics at a single time. That error remains in the original result.

For the prespecified broader sensitivity analysis the interval was +21.8 to +31.8 points and the two-sided sign-test p was approximately 3.8 × 10⁻²⁵. This strong asymmetry concerns how schedules are written. Multiple time points can simply be a list of separate measurements. A lone time frame such as “28 days” can describe an accumulated event count.

### Matching outcome names

The last two comparisons were added after seeing the initial results. We applied the same exclusions to outcome names on both sides and required simple single times or explicit lists of distinct times. For the final row we paired identical names after normalising spaces and case, averaging first across names in each trial. We inspected the matching schedules in all 25 trials. Names can still conceal different descriptions or populations.

* [NCT04404426](https://clinicaltrials.gov/study/NCT04404426) lists SOFA on day 8 as primary and SOFA on days 3, 7, 10 and 14 as secondary.
* [NCT04403269](https://clinicaltrials.gov/study/NCT04403269) lists mortality at day 14 as primary and mortality at three and six months as secondary.
* [NCT04453384](https://clinicaltrials.gov/study/NCT04453384) gives both clinical severity schedules secondary status.

There is an important alternative explanation. A registry can split one prespecified visit out as the primary endpoint and put all remaining visits into one secondary entry. That convention alone could produce the pattern. These studies do collect repeated measurements. Whether the published analysis or an AI system loses useful information from them needs a separate test.

[Original classifier](priority.py) · [Additional comparisons](schedules.py) · [Counts by within-trial difference](contrasts.json). These aggregates preserve the signs and means. They omit registry text, source ordering and identifiers, so they cannot reproduce the exact resampling sequence or validate the source classifications.

### Checking a paper against its registration

[PEP-CoV](https://clinicaltrials.gov/study/NCT04530435) is among the 20 positive contrasts. Its registry names day 30 as primary and days 90 and 180 as secondary for the same symptom score. The [trial report](https://www.bmj.com/content/375/bmj-2021-066952) defines the primary contrast as change to day 30. Yet the authors used repeated-measures models and Figures 2 and 3 show the first month's trajectories for the total score and individual symptoms. Coding this as a single-time primary entry is accurate about the registry schedule. Inferring that the analysis discarded the trajectory would be wrong. This example does not resolve the later follow-up.

### Checking for trajectories in the wider reports

We searched Europe PMC MED for the 25 registry identifiers in titles or abstracts and added indexed non-background references from their registry records. This returned 26 records spanning 12 trials, including protocols and reviews. We separately checked [one missing registry reference](https://pubmed.ncbi.nlm.nih.gov/36238717/), a preclinical vaccine paper. A missing search hit gives no basis for declaring a trial unpublished.

Three of the 25 had results in the registry snapshot. All three had reports with multiple visits. The abstracts differ in how much of that history they preserve.

| Registry | Abstract | Further evidence in the paper |
|---|---|---|
| [NCT05137236](https://clinicaltrials.gov/study/NCT05137236?tab=results) | Day 29 antibody responses are prominent. | [Figure 2](https://doi.org/10.1093/infdis/jiaf022) shows neutralising titres at days 1, 29, 91, 181 and 366 in part A. |
| [NCT05960097](https://clinicaltrials.gov/study/NCT05960097?tab=results) | The abstract explicitly describes later declines. | [Figure 4](https://doi.org/10.1080/21645515.2026.2715900) shows baseline, day 29, day 91 and day 181. |
| [NCT05877508](https://clinicaltrials.gov/study/NCT05877508?tab=results) | The abstract identifies day 90 as primary and reports no significant physical health difference. | [Table 2](https://doi.org/10.1038/s41467-026-77925-y) gives physical and mental scores at days 30, 90 and 180. All 12 displayed arm means agree with the registry. The authors discuss limited power and use repeated measures. |

These examples constrain the interpretation of the registry comparison. Giving one time point primary status can coexist with publishing a trajectory. Even a complete series of group averages can still hide individual histories, as the [separate diary example](../findings/ST-021.md) illustrates.
