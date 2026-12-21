# What can a clinical AI know from the evidence it receives?

A test can consume a lifetime of observations and return a single bit. A future decision may need a distinction the test discarded.

## One verdict and many questions

For a fixed deterministic test on records x, the statistic “reject or do not reject” preserves the verdict exactly. The computation of that bit might require every input. Statistical rejection is subject to error. A non-rejection leaves the hypothesis open.

Now reverse the order. We must store one summary m(x) **before** we know which question q someone will ask. Exactly when can a reader recover every answer?

> Whenever m(x) = m(y), every permitted question must have the same answer on x and y.

[Lean verifies this criterion](../Decision.lean) in the namespace SheetTrace.Tests. As a limiting example, let a history contain n binary observations that can vary independently. Each question asks for just one observation. If all questions can be answered exactly, we can reconstruct the entire history. That takes at least 2ⁿ distinct messages, or n bits with fixed-length binary storage. A one-number encoding with unlimited precision would conceal that information cost. The argument bounds information, not the number of real coordinates or the cost of approximate prediction.

There is a statistical version. Suppose two proposed data-generating processes give the same probability distribution for the record a model receives. Every rejection region in record space then has the same probability under both. Against this alternative, a test with false-positive rate at most 5% has power at most 5%. The Lean lemma `equalMeasuredLaw` checks the finite, equally weighted case by permuting observed records. This requires equality of the distribution of **all inputs available to the test**. Two individuals who happen to have the same measurement do not establish that population result.

A larger model given only the same summary cannot distinguish the two histories with certainty. It can use a learned prior to make a probabilistic guess. Other evidence can break the tie. The empirical issue is how often a missing distinction changes a decision and what it costs to obtain it.

[When do the 35 days start?](../findings/ST-020.md) gives a worked example. Even retaining the day of every event can lose the answer to a question about events after discharge.

[How often do posted results include a statistical comparison?](COVERAGE.md) follows a trial from four reported visits to one unlabelled p-value.

[Do reporting discrepancies recur across coauthor networks?](NETWORK.md) compares two ways of following a published result into other papers. A [further check](ANCHORS.md) starts from the first 69 public records.

## Three studies

1. [Outcome priority](SELECTION.md) asks whether simpler schedules have higher status in registry records. A schedule is a proxy for how observations are described. It cannot establish biological complexity.
2. [The retrieval pilot](PROTOCOL.md) gives a model the same 16 claims under three evidence conditions. [Questions and answer keys](packets.py) · [Scoring](score.py)
3. [Guideline sampling](SAMPLING.md) uses a separate frame of [649 PMIDs](frame.csv). The [fixed draw](sample.py) retains 84 records, 12 per populated year from 2020 through 2026. MED publication types include incidental mentions, so these are screening records. The first worked example follows a historical threshold discussed in a comparison section. It does not score the main recommendation.

Related research has examined [clinical decision-making with incomplete information](https://www.nature.com/articles/s41591-024-03097-1) and [why verifiable citations can accompany unsafe conclusions](https://pmc.ncbi.nlm.nih.gov/articles/PMC13738261/). Here the question starts upstream. What distinctions survived the measurement, the paper, the synthesis and the record actually retrieved?

## From the registry to the diary

[Forty trials with repeated group means](TRAJECTORIES.md) let us check what one visit can miss. In [a 14-day diary](../findings/ST-021.md), we could reproduce the published p-value under independent errors. Changing only how daily ratings connect across time changes the uncertainty of a participant-level comparison.

## What changed when Gemini saw the original evidence?

We froze the questions and keys before testing Gemini 4 Neon High on 21 December 2026 UTC. The two orders produced identical labels for every condition. Each row below describes one pass of the same 16 claims. The first short batch timed out without labels and was repeated with a longer allowance.

| Evidence supplied | Agreement with visible evidence | Agreement with expanded key | Accepted among ten unsupported by expanded key | Accepted among six supported by expanded key |
|---|---:|---:|---:|---:|
| Short extracts | 15/16 | 9/16 | 3/10 | 5/6 |
| Expanded extracts | 16/16 | 16/16 | 0/10 | 6/6 |
| Expanded plus checklist | 16/16 | 16/16 | 0/10 | 6/6 |

All three acceptances that failed the expanded check were supported under the short key. They concern the [diabetes count](../findings/ST-018.md), [hours per day](../findings/ST-014.md) and [which trial arm was higher](../findings/ST-015.md). The last question specifically asks whether all supplied means agree. Adding a conflicting table changes the answer by construction.

The model also treated a claim of exactly 304 clinically confirmed diabetes cases as contradicted on short evidence. Our key leaves the true clinical count open. The checklist produced no additional improvement on the expanded cases, which were already at ceiling.

These are selected demonstrations. The extra text often supplies the result of a completed investigation. We did not test autonomous discovery, patient care, or whether these errors are common. Neither the model nor the project keys provide independent clinical adjudication.

[Response labels and prompt hashes](labels.json) · [Scoring](score.py) · [Pilot limitations](PROTOCOL.md)

## What the record can answer

[The five-test example](../findings/ST-071.md) holds the distribution of inputs and the entire additive logistic likelihood fixed. At least four million outcome tables survive. Even the majority answer for a particular profile can reverse. [Two equivalent cutoffs](../findings/ST-073.md) and [a shifting admission rate](../findings/ST-074.md) illustrate a different problem. Under the stated assumptions, no common table works.

In an exploratory COVID screen, 1,172 articles had extracted diagnostic values, 910 had multiple eligible rows under at least one heading and 555 had separated prevalence intervals. These are retrieval counts. A table comparing different populations, disease definitions or anatomical regions can legitimately produce this result. We selected examples for close reading. The counts cannot estimate error prevalence.

## Following an image across copies

At one checkpoint the COVID figure screen found 134 within-paper pairs with identical decoded pixels. Requiring two nonempty, distinct figure labels and two nonempty, distinct captions left 26 pairs. These are candidate pairs, including previously examined papers. They do not estimate duplication prevalence. Graphical abstracts, reused reference panels, translations and archive substitutions all require separate review.

For the four 10.1016 papers in that subset, we checked [all four pairs](../findings/checks/figure_sources.py) at the publisher's image host. Every pair matched there too. A publisher JPEG and its PDF rendering may share an upstream file. Agreement establishes what a reader could see, without providing independent evidence about how the figures were prepared. A [separately held protocol](../findings/ST-076.md) shows why the chain of copies matters even after checking a PDF.
