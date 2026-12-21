# Using SheetTrace findings in another project

Read the [JSON feed](https://raw.githubusercontent.com/todd866/SheetTrace-public/main/findings/index.json) without authentication. Use the record ID as the key and preserve the entire DOI list. The same observation can concern several articles. A DOI match alone does not establish that two observations describe the same problem.

The [CSV](https://raw.githubusercontent.com/todd866/SheetTrace-public/main/findings/observatory.csv) uses one row per article and observation. Its column order follows the [Metascience Observatory supplementary-file export](https://metascienceobservatory.org/scaling-forensic-metascience/findings/projects/europepmc-supplementary-files-scan) inspected on 21 December 2026. Group by finding_url when counting observations. The review field says AI only. No reviewer, severity, editorial action or contact history is inferred. Blank fields mean unknown or inapplicable.

Compare another export locally with `python findings/feed.py --compare path/to/export.csv`. This accepts a UTF-8 CSV with a doi column, strips DOI URL prefixes and compares lower-case identifiers. A matching header means the column names and order are identical. It says nothing about acceptance by a third-party service. The comparison never contacts a server.

[Web Annotations](https://raw.githubusercontent.com/todd866/SheetTrace-public/main/findings/annotations.jsonld) use the [W3C model](https://www.w3.org/TR/annotation-model/) to associate a short explanation with its DOI targets. These annotations describe the article as a whole. Follow the record link for exact locations and limitations.

The Observatory toolkit has its own [run importer](https://github.com/The-Metascience-Observatory/forensic-metascience-ai-toolkit/blob/216e183d1a565d142405bf3f425bbe3188e1731b/src/forensic_metascience_ai_toolkit/workbench/importer.py). These observations were produced outside its pipeline and carry no Observatory adjudication. [PubPeer's guidelines](https://pubpeer.com/guidelines) require publicly verifiable information. This project does not post comments, submit records to external services or contact authors automatically.

## Maintaining the feed

Edit the reviewed Markdown note and the corresponding item in feed.py, then run `python findings/feed.py` and `python findings/feed.py --check`. Keep the record ID when publishing a correction. Update the date, summary and history together. Independent reviewers should inspect the original material before forwarding a finding. Avoid inferring intent or identity from a matching value.

Registry-only records carry trial identifiers in the JSON trials field and target ClinicalTrials.gov in Web Annotations. The DOI crosswalk omits these records.

For a DOI discussed in multiple records, the comparison returns every matching record ID in shared_all. The legacy shared field retains the last matching record ID.
