# Which reports entered the same pool?

A review can cite every paper from a trial and still count its patients once. We followed one randomised comparison through successive levels of evidence.

* Bibliographies linked nine reviews to at least two reports of INSPIRATION in an exploratory search of indexed systematic reviews and meta-analyses. Six contained a table linking two reports.
* Three of those six grouped references in one trial row, as in [this synthesis](https://pmc.ncbi.nlm.nih.gov/articles/PMC10265420/). [Another review](https://pmc.ncbi.nlm.nih.gov/articles/PMC9111446/) listed separate follow-ups and explicitly described its choice of time point.
* Two displayed separate estimates with full denominators inside the same pooled outcome. For [ST-088](../findings/ST-088.md) and [ST-089](../findings/ST-089.md), ordinary independent-row calculations reproduce the figures. Choosing one follow-up changes precision without reversing the reported direction for thrombosis or bleeding.

We found the first lead by comparing repeated numbers in adjacent or distant rows of review tables. In 8,228 articles we screened 22,537 tables and skipped four with over 500 rows. A candidate pair needed different first-column labels, at least two aligned numeric cells, three distinct numeric values and a shared integer of at least 30 outside a short list of years. We restricted header terms to age, sex or participant counts. There were 1,776 pairs across 382 articles. These include subgroup labels, total rows and multiple analyses of the same sample.

An independent search of 8,595 readable figure records looked for the same event count and denominator on one side of two comparisons. It required at least two events in 25 participants and extracted weights adding to about 100%. Four figures met this rule. One was [ST-090](../findings/ST-090.md). Another matched 4/29 across two unrelated hepatitis C studies. The [Morey study](https://doi.org/10.1111/jvh.13017) had an earlier prison testing programme with four treatment starts among 29 RNA-positive people. Matching that cell alone cannot identify a common comparison group.

The screen is incomplete and the trial was selected after observing a match. The six reviews are a worked example, not a random sample. The repeated denominators are useful for finding candidates, while full texts, dates, trial names, design and plotted weights determine what can be inferred.

[Reconstruction code](../findings/checks/trial_windows.py) · [Registration matching](registration_pairs.py)
