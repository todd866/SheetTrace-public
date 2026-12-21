# What does a measurement leave out?

A mortality score can rank patients perfectly by their untreated risk while giving no information about which treatment would help them. Estimating risk requires an outcome under one course of care. Choosing between treatments requires comparing outcomes under alternatives, including harms that matter to the patient.

A useful test of a clinical summary is to ask **which patients it treats as equivalent, and whether those patients face the same decision**.

## One bit per verdict

Fix a hypothesis and a rule for rejecting it. The rule maps the entire observation to one bit. A record made for that one question can store just the verdict. What if tomorrow's question is different?

Take n binary observations. Allow a future investigator to ask about any one of them. If two possible histories share a record but differ at position i, the record must give the same answer for both at i. One answer will be wrong. Hence an exact reusable record needs at least 2ⁿ distinguishable values, or n bits at fixed width. [Lean checks the injectivity argument](Decision.lean) in allChallenges. With arbitrarily many independent choices of coordinates there is no uniform finite bit budget. A single real number of unlimited precision could still encode the history. Counting coordinates alone misses this distinction.

Clinical evidence often travels further than the original question. A trial might settle whether an average exceeds a threshold while leaving open whether a particular subgroup crossed it. To test the adequacy of a summary, specify the later questions and look for two histories it merges that answer one of them differently.

## When is one number enough?

Suppose a clinical state includes the trajectory of illness, previous treatment, comorbidities and the patient's priorities. A measurement assigns each state a value. Once the alternatives, time horizon, outcomes and rule for resolving ties are fixed, suppose we can specify a preferred action in each state.

A rule using only the measurement can recover every preferred action exactly if and only if any two states with the same measurement have the same preferred action. [The formal statement and proof](Decision.lean) apply to a single reading, a panel of tests or a complete time series. They assume the preferred action is specified. They cannot discover it from observational data.

This separates two questions. How much of the clinical state does the measurement retain? How much of the **choice** does it retain? A single bit can suffice for a binary choice. Hundreds of measurements can still omit the factor that changes that choice.

For a practical comparison, quantify the cost of using the summary. For each treatment, estimate expected benefit and harm conditional on the richer information available at decision time. Compare the expected outcome of the best rule using that information with the best rule restricted to the summary. Evaluate both on held-out patients against the same endpoints. A difference in predictive accuracy alone cannot establish a difference in treatment value.

## A decision boundary through the middle of a trial group

The [archived 2024 NIH COVID-19 guidance](https://www.ncbi.nlm.nih.gov/books/NBK570371/pdf/Bookshelf_NBK570371.pdf#page=326) made a weak recommendation (CIIa) for therapeutic heparin in a specific setting. It concerned nonpregnant adults hospitalised with COVID-19 outside ICU-level care, without evidence of venous thromboembolism, requiring low-flow oxygen, without increased bleeding risk and with D-dimer **above the laboratory upper limit of normal**. This is a historical evidence audit, not prescribing advice.

One of the four trials discussed by the panel was the [ATTACC, ACTIV-4a and REMAP-CAP multiplatform trial](https://doi.org/10.1056/NEJMoa2105911). Table 2 put patients below **twice** the upper limit of normal into one group. That category combines normal results with elevated results between one and two times the upper limit. It also does not isolate all the oxygen and bleeding criteria above.

The trial's primary endpoint combined in-hospital death and days free of organ support. For the binary summary of survival to discharge without organ support, the lower D-dimer group had 463 favourable outcomes among 570 assigned therapeutic heparin and 403 among 505 assigned usual-care thromboprophylaxis. The raw difference was about +1.43 percentage points. The trial's adjusted estimate was +3.0 points with a 95% credible interval from −1.2 to +6.3. Its hierarchical model shared information across groups.

### What could be hidden inside those totals?

Imagine that exactly one fifth of each arm was above normal but below twice normal. Fix the usual-care outcomes in this band at 81 of 101. Those are invented subgroup sizes and counts, chosen to make the arithmetic transparent. The two possible allocations below preserve the published totals in both arms.

| Hypothetical allocation | Therapeutic in band | Usual care in band | Difference in band | Therapeutic outside band, still below twice normal | Usual care outside band |
|---|---:|---:|---:|---:|---:|
| A | 96/114 | 81/101 | +4.01 points | 367/456 | 322/404 |
| B | 86/114 | 81/101 | −4.76 points | 377/456 | 322/404 |

Move ten favourable outcomes between the two treated subgroups. The published arm totals stay fixed while the observed difference inside the band changes sign. [Lean checks both allocations](Decision.lean) and proves that the totals cannot determine that sign.

The example concerns the information in two binary totals. It does not reconstruct the trial participants, preserve every covariate or reproduce the ordinal model. Even an observed subgroup difference would have sampling uncertainty. Neither example establishes a causal effect, an optimal threshold or net benefit after bleeding.

## Do the other trials isolate that band?

| Evidence | What the published comparison can tell us |
|---|---|
| [RAPID](https://doi.org/10.1136/bmj.n2400) | The lower band comes close. Table 1 and Figure 2 reverse the stratum sizes, and 11 participants had normal results. [Reconstruct both readings](findings/ST-013.md). |
| [FREEDOM, Figure 2](https://pmc-oa-opendata.s3.amazonaws.com/PMC9987252.1/gr2_lrg.jpg) | The figure splits at a median of 0.57 in the reported assay units. It combines therapeutic enoxaparin and apixaban. The split cannot recover a band defined by each laboratory's normal limit. |
| [HEP-COVID](https://doi.org/10.1001/jamainternmed.2021.6203) | Selection required very elevated D-dimer (over four times normal in the amended criteria) or a sepsis-induced coagulopathy score of at least four. This design does not directly compare both sides of the normal limit. |

A separate [pooled review](https://doi.org/10.1007/s10238-022-00876-3) combined individual D-dimer strata with entire studies classified by average levels. Its subgroup totals cannot recover the missing individual comparison. These checks concern the specified reports and leave open what could be estimated from individual trial data.

## What would resolve the question?

The NIH panel considered FREEDOM, RAPID and HEP-COVID as well. A pragmatic threshold may be justified by baseline risk and bleeding trade-offs even when biology has no discontinuity there. A [secondary analysis in JAMA](https://doi.org/10.1001/jama.2023.3651) used subgroup analyses, a risk model and a causal forest to study variation in heparin effects. Its results suggested differences by baseline organ support and body mass index. That is a reason to test what the coarse category misses. It does not validate an alternative dosing rule.

A stronger audit would use individual randomised data with laboratory-specific limits, oxygen support, bleeding risk and measurement times. Compare the historical rule with simpler and richer alternatives in the same eligible population. Report absolute effects on survival, organ support and major bleeding separately. Vary the weight given to each outcome and test transport to another hospital or period. If a richer rule cannot improve outcomes reliably, the simpler rule has earned a practical defence.
