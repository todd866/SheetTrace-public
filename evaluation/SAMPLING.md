# Independent guideline sample

Protocol version 1, 21 December 2026 UTC. The eight pilot cases are development examples. The source frame and ten early titles were inspected before fixing these rules. This is an internal protocol, without external registration.

## Sampling frame

Europe PMC MED records, one query per publication year 2019–2026 through collection. Search title and abstract for covid*, "SARS-CoV-2" or "2019-nCoV". Keep unique PMIDs whose indexed publication type contains guideline, case insensitive. Count records including updates before grouping guideline families. This frame misses guidance outside MED or without this indexing and includes incidental mentions.

Within each year, sort by SHA-256 of the UTF-8 string SheetTrace-guidelines-v1/ followed by the PMID. Take the first 12 or all if fewer. Retain missing, inaccessible, translated, incidental and superseded records in the flow. Do not replace them. Report by year. A pooled estimate for this frame would require weighting for sampling fractions and addressing missingness.

## Review

Include clinical recommendations on preventing, diagnosing or treating COVID-19 in people, including testing or vaccination. Exclude documents limited to service organisation, occupational protection or managing unrelated conditions during the pandemic. Use title and abstract to remove clear exclusions. Resolve uncertainty by reading the complete source. Retain an unavailable category when the evidence does not settle eligibility. Record family, version and overlap with development material before scoring. Keep previous examples and their guideline updates out of held-out performance estimates.

Take the first eligible actionable recommendation in main-text reading order, recording duplicate summaries and using the detailed rationale. If no qualifying action exists, log that outcome. Record action, alternative, subgroup, time zero, outcome and horizon, direction, strength and stated uncertainty. Follow the evidence table and its references to the closest study contrast. Distinguish recommendations based on explicit trade-offs or feasibility from empirical claims. Failure to find a direct trial does not invalidate a recommendation.

Before model calls, freeze source passages, reference answers, alternative readings and disagreements. Seek independent adjudication before treating labels as validated. Code mismatches separately for population, intervention, comparator, outcome, time, aggregation, reporting and retrieval. For each possible gap seek a compatible counterexample and record what extra evidence would resolve it. Report unassessable links separately.

Primary unit is one recommendation per eligible document. Report numbers with a verified mismatch, no mismatch detected or insufficient evidence, with family-level sensitivity analyses. Compare short and expanded evidence on identical questions, distinguishing new information, unwarranted acceptance and loss of justified answers. Report item-level changes and cluster by family. No patient-level recommendations or claims about all of medicine follow from this sample.

## Retrieval checkpoint

Europe PMC returned metadata for all 84 sampled PMIDs. Of these, 78 had nonempty abstract fields and 41 had PMC identifiers. The identifier count varies from ten of twelve in 2020 to one of twelve in 2026. It measures linkage in this snapshot. Access, language and relevance still require separate checks. Restricting the review to already ingested PMC full texts could distort comparisons across years.

The first [worked example](../findings/ST-020.md) traces an assumption discussed in the comparison with another guideline. It remains separate from scoring the first eligible recommendation. No performance estimate from this sample is available yet.

[Structured evidence trace](discharge.json) · [Source checks and counterexamples](../findings/checks/discharge.py)
