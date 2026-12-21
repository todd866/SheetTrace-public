# How four apparent interval problems disappeared

We checked whether a table of deaths by sex could support the precision of a sex coefficient in a survival model. Of 26,060 COVID corpus articles with indexed ratio rows, 2,869 had a candidate row in the first Cox screen. We found 643 with sex terms in apparent mortality or survival rows. Excluding the previous ST-047, ST-082 and ST-083 papers and requiring a parsable sex count under an explicit death heading left 105 articles.

We ranked each article by the largest ratio of information required by an interval to the [ceiling from its death counts](../findings/ST-082.md#why-the-group-counts-matter). Eighteen ratios exceeded 1.01. Before examining the ranking we fixed a review of the highest eight. Each was paired without replacement with a paper below the screen threshold, requiring the same COVID title indicator, at most two years apart and no more than a twofold difference in extracted deaths. We minimised absolute log count ratio plus 0.25 per year, in rank order. The first matching baseline row was used, which sometimes picked the wrong denominator.

| Rank | Initially extracted deaths, flagged / comparison | What source review changed |
|---|---:|---|
| 1 | 50 / 50 | [ST-086](../findings/ST-086.md) retains a conditional width problem. Both adjusted models warrant checking the age and gender labels. |
| 2 | 278 / 317 | The paper mixes Cox, bootstrap and logistic methods. Without the variance procedure we set this aside. |
| 3 | 101 / 98 | A side-by-side table put the adjusted MELD score next to unadjusted sex. The sex flag fails. Separately, [ST-084](../findings/ST-084.md) addresses the survival populations. |
| 4 | 28 / 26 | [ST-085](../findings/ST-085.md) retains a conditional width problem even allowing all reported deaths. |
| 5 | 157 / 183 | The first table used complete records. Even allowing 507 deaths from the full sample leaves two conditional width problems in [ST-087](../findings/ST-087.md). |
| 6 | 22 / 22 | The full model covers 80 deaths across two groups. The 22 are one subgroup. The interval requires at least 49. |
| 7 | 226 / 239 | The fitted outcome adds 294 post-discharge deaths. The combined 520 can accommodate the width on the total-event check. |
| 8 | 89 / 93 | A two-level header placed survivors before deaths. There were 163 deaths, enough for the total-event check. |

Three flags survived under stated assumptions, one remained unresolved and four failed source alignment. Comparison papers also needed inspection. Five had broadly compatible population and endpoint descriptions, two had unclear follow-up or subgroup scope and one mixed a logistic title with HR labels. One comparison required reading past an intervening p-value to identify the point estimate. The width calculation used the correct interval in that case.

The matching exercise tests the retrieval procedure. It cannot estimate misconduct, prevalence or network effects. Selection already used the interval widths and some source corrections invalidate the original matching variable. All 16 original assignments were retained. No participant data were used.
