"""Generate public records or compare a findings CSV locally. No uploads."""

import argparse
import csv
import io
import json
import re
from pathlib import Path
from urllib.parse import unquote

HERE = Path(__file__).resolve().parent
BASE = "https://github.com/todd866/SheetTrace-public/blob/main/findings/"
FIELDS = "minor,doi,finding_url,authors,title,journal,volume,issue,pages,year,citations,badges,severity,review,reviewed_by,reviewed_on,ai_model,source,added,pubpeer_date,email_dates,repo_url,finding,card_markdown".split(
    ","
)
ITEMS = [
    (
        "ST-001",
        "cpr",
        "10.1371/journal.pone.0251277",
        "S1 workbook and Table 3",
        "Ignoring serial numbers, 15 of 62 records repeat earlier patterns. The origin and number of distinct participants remain unresolved.",
    ),
    (
        "ST-002",
        "dhaka",
        "10.1007/s12070-021-02616-7 10.1007/s12070-022-03106-0",
        "First report Tables 1–2 and second report Table 2",
        "Two reports describe one trial. The later report's seven adverse event counts sum to four while the printed total is two. The correct count is unresolved.",
    ),
    (
        "ST-003",
        "shanghai",
        "10.7150/ijbs.76699 10.1016/j.imr.2023.100950",
        "Both Table 2 entries and supplements S3 and 1",
        "Two studies report matching control fractions for 13 symptoms and six daily PCR counts. A shared comparator is plausible. Participant overlap is unresolved.",
    ),
    (
        "ST-004",
        "hospital",
        "10.3389/fpubh.2022.921953",
        "Tables 3 and 4",
        "Five entries under p-value headings exceed one. The intended labels or values need clarification.",
    ),
    (
        "ST-005",
        "mixed",
        "10.1002/iid3.517 10.1016/j.amsu.2022.104026 10.1016/j.amsu.2022.104105 10.1016/j.amsu.2022.104748 10.1177/10760296221131802",
        "Archived PDF text",
        "Latin and Cyrillic letters occur in the same words in five PDFs. The origin is unknown. This observation concerns search reliability only.",
    ),
    (
        "ST-006",
        "arms",
        "10.1097/mjt.0000000000002118",
        "Table 1, pages e125–e126",
        "Two baseline totals disagree with the arm counts. Four pairs of rows have the same printed counts and differing p-values. The test comparison assumes equal denominators across rows.",
    ),
    (
        "ST-007",
        "arms",
        "10.1016/j.chest.2022.05.009",
        "Tables 1 and 2",
        "Baseline heart failure counts sum to 15 against 18 printed. Table 2 subgroup denominators support 18. A transcription error is plausible.",
    ),
    (
        "ST-008",
        "arms",
        "10.1186/s12879-023-08856-y",
        "Table 1, study day of discharge",
        "Day three lists seven overall and one in each arm. The original tabulation would clarify the five-person difference.",
    ),
    (
        "ST-009",
        "intervals",
        "10.1093/jacamr/dlaf262",
        "Table 1, pages 4–5",
        "Group death counts sum to 334 against 274 overall. Three mortality p-values match the preceding line under a Pearson check. A layout error is plausible.",
    ),
    (
        "ST-010",
        "intervals",
        "10.3390/jof9080838 10.3390/v15051199 10.1513/annalsats.202106-705oc 10.1007/s12072-021-10181-y",
        "Tables 1, 4, 4 and 7 respectively",
        "Four selected point estimates fall outside the paired 95% intervals after allowing for rounding. The original interval methods and intended entries are unresolved.",
    ),
    (
        "ST-011",
        "outcomes",
        "10.1038/s41598-021-04511-1",
        "Plan pp. 11 and 16–17, NCT04542213 and paper p. 3",
        "The filed plan sizes the trial on glucose and the paper on clinical events. Outcome priorities differ between the current registry and paper. The timing of any amendment is unresolved.",
    ),
    (
        "ST-012",
        "icu",
        "10.7759/cureus.57551 10.7759/cureus.77602",
        "2024 Table 8 and 2025 Table 5",
        "Six ROC rows coincide across reports with different cohort sizes. Five predictive-value and accuracy triples each imply 150 deaths and 103 discharges under ordinary rounding. The analysis populations remain unresolved.",
    ),
    (
        "ST-013",
        "rapid",
        "10.1007/s10238-022-00876-3 10.1136/bmj.n2400",
        "Review pp. 2–4, RAPID Table 1, Figure 2 and Figure S6",
        "The review mixes trial averages and individual measurements. RAPID contributes 227 or 238 participants below the cutoff to the high group of 1,348. The trial table and figures reverse the subgroup sizes.",
    ),
    (
        "ST-014",
        "prone",
        "10.1186/s12890-023-02442-3 10.1136/bmj-2021-068585 10.1007/s11739-023-03434-1",
        "Review Table 1 and Figure 3, COVID-PRONE Methods, Results and Table 2, second review Table 1 and Figure 3",
        "The review lists a 72-hour total as daily exposure and plots 35 events as intubations where the trial reports 11 ventilations. Omitting the trial changes the pooled odds ratio from 0.77 to 0.75.",
    ),
    (
        "ST-015",
        "lsalt",
        "10.1136/bmjopen-2023-076142",
        "Abstract, Results, Tables 2 and 3, NCT04402957 results",
        "Two tables assign the same ventilation-free means to opposite arms. The registry agrees with Table 3. The last adjusted analysis includes 28 of 61 people.",
    ),
    (
        "ST-016",
        "denominators",
        "10.2144/fsoa-2022-0082 10.3389/fimmu.2023.1145840",
        "First report Tables 1 and 4–6, second report Tables 1–2",
        "The first report describes mortality curves for 120 patients. Exact binomial intervals fit 13 deaths and 47 survivors. Its Pearson table also fits 60 observations. The analysis populations remain unresolved.",
    ),
    (
        "ST-017",
        "burnout",
        "10.1177/23779608261504114",
        "Methods, Results, Tables 3 and 4",
        "Under conventional two-predictor ordinary least squares, the reported standardized slopes, R-squared and sample limit imply an absolute burnout t statistic at most 5.405. Table 4 prints 5.88 in magnitude.",
    ),
    (
        "ST-018",
        "bogota",
        "10.1371/journal.pone.0344866 10.1371/journal.pone.0293476",
        "Secondary analysis Table 1 and Figure 1, both cohort workbooks",
        "Table 1 reports diabetes in 26 patients. The matched parent records flag 304 for diabetes and 26 for malignancy. Six P/F centres labelled as medians agree with means.",
    ),
    (
        "ST-019",
        "archive",
        "10.1038/s44319-024-00216-4",
        "PMC11387833.1 XML and JPEG attachments, PDF pages 5 and 12",
        "The archived JPEG files for Figure EV1 and Figure 3 are identical. The PDF and journal HTML show distinct experiments. This is a retrieval discrepancy.",
    ),
    (
        "ST-020",
        "discharge",
        "10.1016/j.chest.2020.05.559 10.1055/s-0040-1705137 10.1177/1076029619886022 10.1007/s11239-011-0549-x 10.1371/journal.pmed.1002797 10.1182/bloodadvances.2021005945",
        "CHEST postdischarge prophylaxis reasoning and references 52–53, MAGELLAN trial design and safety tables",
        "The historical risk threshold uses a discharge-relative bleeding risk. The cited trial counted from the first dose. The two windows can give different decisions under the same assumptions.",
    ),
    (
        "ST-021",
        "diary",
        "10.31488/EJRM.121",
        "Active COVID-19 cohort, Table 1 and Figure 2C, NCT04824365 outcome 7 and protocol section 18.2",
        "With a decimal correction hypothesis, an independent-observation calculation reproduces the cough statistic. Identical daily distributions permit different participant-level intervals.",
    ),
    (
        "ST-022",
        "stroke",
        "10.3389/fcvm.2022.978420",
        "Methods and Table 3, panels A and B",
        "Zero reference strokes preclude two identified finite contrasts under an ordinary categorical Cox fit to the displayed events. Two other interval entries need reconciliation.",
    ),
    (
        "ST-023",
        "duration",
        "NCT04870606",
        "Registry outcomes 1–4, analysis plan pages 6 and 25–28, sponsor release of 5 April 2022",
        "A duration restriction removes 37 people and half the events. Identical arm marginals permit different outcomes among those who would continue on either assignment.",
    ),
    (
        "ST-024",
        "metabolites",
        "10.1371/journal.pone.0302977 10.1371/journal.pone.0302977.s015 10.1371/journal.pone.0302977.s020",
        "Section 3.3.2.2, Table 2, S1 and S6 Tables",
        "Among 96 severe or critical entries, 24 distinct metabolite profiles remain. Our random forest averaged 92.4% accuracy splitting rows and 50.5% holding profiles together. Original folds unknown.",
    ),
    (
        "ST-025",
        "support",
        "10.1371/journal.pone.0293476 10.1186/s12877-024-05411-5 10.1371/journal.pone.0344866",
        "Cohort supplements, ventilation Results and Figure 1",
        "Two subsets share 1,231 records. Ventilated patients were younger before weighting in both releases. Comparator availability changes with the precision of matching.",
    ),
    (
        "ST-026",
        "troponin",
        "10.1097/md.0000000000035553",
        "Supplement A2:AQ413 and A414:AQ825, abstract, Tables 1 and 3",
        "Two 412-row blocks agree in 43 fields. Six comparisons cross p = 0.05 when retaining one row per pair. Respiratory failure counts in the workbook reverse the published direction.",
    ),
    (
        "ST-027",
        "inspiration",
        "10.3389/fcvm.2024.1381408",
        "Figure 3C and Table 2, intermediate versus standard dosing",
        "Mortality counts cross populations in one row and disagree with a trial in another. Two reports share one trial. The pooled odds ratio moves from 1.34 to 1.02 in a sensitivity analysis.",
    ),
    (
        "ST-028",
        "prone_units",
        "10.1186/s12871-026-03963-0",
        "Figures 10 and 3, statistical methods and source Table 4",
        "A row with 57.8% of ventilation weight uses percentages as event counts. Its omission moves the fixed odds ratio from 0.42 to 0.91. The Methods specify random effects.",
    ),
    (
        "ST-029",
        "prone_overlap",
        "10.1186/s40001-022-00953-z 10.3389/fmed.2023.1120837 10.1186/s12879-023-08393-8 10.1186/s12871-026-03963-0",
        "Lee Figures 2 and 5, Peng Figures 4 and 5, Cao Figures 3 and 4, Alsarayreh Figures 3 and 5",
        "Four reviews weight a Mexican component trial separately from its international parent. One also weights a journal summary alongside the original. All eight intervals retain their relation to 1.",
    ),
    (
        "ST-030",
        "transfer",
        "10.3390/ijerph17176268 10.1016/j.drugalcdep.2021.109150 10.2147/ijgm.s381070 10.1371/journal.pone.0299743 10.3389/fpubh.2022.841906 10.1097/md.0000000000034405",
        "Three original Table 3 entries and the corresponding review Tables 1, 1 and 4",
        "Three reviews repeat an odds ratio and both confidence limits from the study cited in the same row. Each estimate falls below its lower limit.",
    ),
    (
        "ST-031",
        "figure_pairs",
        "10.7759/cureus.24190 10.1371/journal.pone.0282045 10.2196/19091",
        "CT Figures 2 and 3, stroke Figures 1 and 2, ICU survey Figures 5 and 6",
        "Three pairs of identical images have different captions in journal PDFs. One CT image illustrates both 6/25 and 11/25. The printed severity ranges also leave score 8 unassigned.",
    ),
    (
        "ST-032",
        "profile_overlap",
        "10.7717/peerj.9945",
        "Supplementary files 4, 6, 7 and 9, Figure 2",
        "All 20 test deaths match training profiles on all 11 predictors. No test survivor matches. Training membership alone scores AUC 1.00.",
    ),
    (
        "ST-033",
        "validation_bounds",
        "10.3389/fimmu.2026.1789048",
        "Table 2, RandomOverSampler LGBM row, Table S1 and reference 53",
        "Under per-run binary scoring with ten equally weighted runs and at most 16% deaths in each, neither positive class fits all four metrics. The averaging convention remains unresolved.",
    ),
    (
        "ST-034",
        "cabins",
        "10.3389/fmed.2021.696976 10.3389/fmed.2021.728055 10.1016/j.medntd.2022.100139 10.1016/j.heliyon.2024.e35081 10.1371/journal.pone.0318892",
        "Zhao Figure 1 and Table 3, An Table 5, review Figures 3C, 3a and 2b",
        "A two-cabin lottery contributes 13.2% to 27.3% of three analyses. In a separate trial two denominators give the same rounded risk ratio and different absolute differences.",
    ),
    (
        "ST-035",
        "trial_labels",
        "10.1016/j.imr.2020.100644 10.1016/j.phymed.2020.153242",
        "Review Table 1 and Figure 3, primary report Table 2",
        "Two panels assign a capsule trial’s counts to a granule trial. Relabelling leaves the pooled estimates unchanged.",
    ),
    (
        "ST-036",
        "mortality_rows",
        "10.1371/journal.pone.0318892 10.4014/jmb.2009.09029 10.1016/j.phymed.2021.153612",
        "Figure 2c and Tables S4, S7 and S8",
        "Two treatment arms share 15 controls counted twice. Ten plotted mortality comparisons become eleven in the subgroup tables. Rounded estimates cannot identify the extra input.",
    ),
    (
        "ST-037",
        "vitamin_panels",
        "10.3389/fnut.2024.1441847 10.3389/fnut.2022.979667 10.1001/jama.2020.26848",
        "Table 1, Figures 3, 5, 6, 11, 15 and 18",
        "Three cohorts supply 87.8% of the lower-dose mortality weight. Regrouping changes counts. Two hospital stay rows draw from the same trial.",
    ),
    (
        "ST-038",
        "icu_endpoints",
        "10.3389/fnut.2024.1441847",
        "Figures 5, 7 and 9, ICU admission by dose",
        "All six lower-dose ICU rows match the review’s mortality cells. Using its ICU counts and restoring a seventh row changes the dose comparison from Q = 13.04 to 5.01.",
    ),
    (
        "ST-039",
        "ward_scores",
        "10.1186/s40359-022-00920-7",
        "Methods, outcome measurements and Table 3",
        "Three coping means exceed stated limits. The reported total SD exceeds the sum of the component SDs. Three of 40 t statistics conflict with ordinary two-group calculations.",
    ),
    (
        "ST-040",
        "icu_matches",
        "10.1136/bmjopen-2024-091903",
        "Figure 2, need for ICU",
        "Each control denominator equals the source total plus the ICU events. Using source totals moves the risk ratio from 0.88 to 0.75.",
    ),
    (
        "ST-041",
        "barcelona",
        "10.3390/nu14102134 10.2139/ssrn.3771318 10.1210/clinem/dgab405",
        "Figures 3a and 4, references 25 and 33",
        "Two reports from the same Barcelona cohort appear in different design groups. Removing the preprint widens the ICU interval in the randomised subgroup.",
    ),
    (
        "ST-042",
        "repeated_followup",
        "10.3390/nu16101402 10.3390/nu16223794",
        "Figures 3A and 5A in the first review and Figure 3 in the second",
        "Three follow-ups of one trial account for 39.5% of the mortality weight. The deficiency or insufficiency subgroup interval spans 1 when any one visit is retained alone.",
    ),
    (
        "ST-043",
        "survival_counts",
        "10.3390/nu16101402 10.3390/nu15051234",
        "Figure 5A and trial Table 2",
        "The day-60 review row counts 69 deaths. The trial reports 83 survivors among 125 observed. The 27 unaccounted outcomes can change the direction of the trial risk difference.",
    ),
    (
        "ST-044",
        "raas",
        "10.7759/cureus.13124",
        "Figure 2, mortality",
        "Two control totals exceed the original comparison groups by exactly their death counts. Restoring those denominators moves the pooled odds ratio from 0.99 to 0.90.",
    ),
    (
        "ST-045",
        "raas_influence",
        "10.1186/s43044-021-00135-y 10.1002/clc.23421 10.1038/s41598-021-84678-9",
        "Figures 2A and 3B, Figure 2C and Figure 2 respectively",
        "In the first review only the retracted row moves the overall hazard ratio interval across 1 on deletion. Its highlighted subgroup still excludes 1.",
    ),
    (
        "ST-046",
        "liver_tables",
        "10.3390/diagnostics13040600 10.3390/cancers17101660",
        "Table 4 in both papers",
        "Two studies report mortality hazard ratios below their lower confidence limits. Independent rounding cannot account for either gap.",
    ),
    (
        "ST-047",
        "survival_reuse",
        "10.1007/s00277-021-04644-3 10.1007/s12288-022-01558-6",
        "Table 4 and Table 3",
        "Five adjusted hazard ratios and intervals recur, three under different predictors. With seven deaths none of the six later p values fits a conventional binary Cox Wald calculation.",
    ),
    (
        "ST-048",
        "limb_outcomes",
        "10.1016/j.surg.2021.10.016 10.1016/j.avsg.2022.04.006",
        "Tables IV and V, then II, V and VI",
        "A ten-number row recurs across limb loss and mortality models. In the acute study, seven deaths in 23 and eight in 49 give Pearson p = .169 versus .04 printed.",
    ),
    (
        "ST-049",
        "dose_labels",
        "10.3390/jcm12062242 10.3389/fpubh.2025.1460324",
        "Tables 2 and 5 of both reports",
        "Three pairs of estimates and the reference category shift by one dose between two national reports. An adjusted odds ratio of 0.72 changes sex labels.",
    ),
    (
        "ST-050",
        "cardiac_tables",
        "10.1155/2021/3440714 10.3390/v14102149",
        "Tables 1 and 3 in the first paper, Tables 2 and 3 in the second",
        "Two reports describing 157 and 500 patients share 24 of 28 univariable odds ratios and both limits. The same printed severity statistic fits only the first displayed count table.",
    ),
    (
        "ST-051",
        "valladolid",
        "10.1186/s12889-021-11051-w",
        "Table 1 and Figure 2A",
        "Two reports of 576 consecutive admissions with the same dates, hospital and protocol each receive 0.9% weight. Omitting either changes the reconstructed pooled odds ratio by about 0.002.",
    ),
    (
        "ST-052",
        "admission_precision",
        "10.3390/ijerph18031174 10.5498/wjp.v11.i11.1095",
        "Geneva Table 2 and Bologna Tables 3 and 5",
        "Four odds ratios and intervals recur across different predictors. With ordinary binary logistic Wald intervals, each requires more observations than the corresponding listed admissions.",
    ),
    (
        "ST-053",
        "worker_precision",
        "10.3390/nu15040912",
        "Tables 5 and 6, Men column",
        "All 34 sex comparisons exceed the precision available from 1,964 independent workers under ordinary model-based Wald assumptions, allowing for rounding.",
    ),
    (
        "ST-054",
        "pediatric_overlap",
        "10.2147/IDR.S479580 10.21037/tp-2025-480",
        "Both Tables 1 and 3",
        "Six odds ratios and both limits match across two reports of 119 children. The later paper prints 8 of 119 as 67.22% and an IL-6 estimate above its upper limit.",
    ),
    (
        "ST-055",
        "ventilation",
        "10.3390/jcm15166476 10.1186/s13054-021-03710-6 10.3389/fmed.2021.725265",
        "Review Table 3 references 23–24, both primary Tables 1 and supplementary flowcharts",
        "At least 457 patients appear in both ventilation analyses. The review lists 94 women where the source counts imply 194 under binary coding.",
    ),
    (
        "ST-056",
        "scan_followup",
        "10.3390/diagnostics14060621 10.1186/s12931-022-02166-8 10.1165/rcmb.2022-0474OC",
        "Supplement Figure S1 page 15 and source Tables 4 and 2",
        "Repeat scans were selected by earlier abnormalities. Among returning patients abnormality fell from 100% to 78.8%. The full group trajectory remains unresolved.",
    ),
    (
        "ST-057",
        "pe_screening",
        "10.1371/journal.pone.0283459",
        "Results, S1 Figure and S1 File",
        "Both continuous AUCs reproduce. The information ordering of two binary test flags changes after accounting for screening status.",
    ),
    (
        "ST-058",
        "survey_order",
        "10.7717/peerj.11584",
        "Supplemental Information 2 and Tables 1 and 2",
        "The second 160 rows repeat the first 160 across all 48 fields. The full sample reproduces the reported group counts.",
    ),
    (
        "ST-059",
        "survey_order",
        "10.1371/journal.pone.0248758",
        "S1 Dataset and Table 5",
        "Across 66 fields the 346 rows contain 43 profiles. All six crude odds ratios reproduce using the full file.",
    ),
    (
        "ST-060",
        "survey_order",
        "10.1371/journal.pone.0234850",
        "S1 Data and Table 3",
        "All 12 positive self-care records occur in six pairs after removing only the serial field. Estimated precision varies with the weighting assumption.",
    ),
    (
        "ST-061",
        "eq_variance",
        "10.1371/journal.pgph.0002137 10.1186/s12913-021-06240-7 10.1371/journal.pone.0234850",
        "Review Table 2 and Figure 3, original country estimates Table 3",
        "Two original confidence intervals imply a lower bound on Q above the published value under conventional inverse-variance assumptions.",
    ),
    (
        "ST-062",
        "speech_files",
        "10.1371/journal.pone.0253441 10.1371/journal.pone.0262498",
        "Both S1 files, both demographic tables and clinician Figure 3",
        "Both files match byte for byte and reproduce caregiver counts. The clinician figure needs item denominators smaller than 30 under ordinary rounding.",
    ),
    (
        "ST-063",
        "icu_profiles",
        "10.1371/journal.pone.0275131",
        "S1 data and Tables 2 and 5",
        "A 37-row block repeats across 87 fields. Cardiovascular counts agree with Table 2 and conflict with Table 5.",
    ),
    (
        "ST-064",
        "paired_surveys",
        "10.1371/journal.pone.0286289",
        "S1 File (attachment 5) and Tables 1 and 3",
        "A block of 34 repeats. All 216 profiles after omitting three fields have even frequencies. Halving retains the group difference.",
    ),
    (
        "ST-065",
        "paired_surveys",
        "10.1371/journal.pone.0264916",
        "S1 file, Table 2 and 2025 correction",
        "177 of 179 aligned pairs match across all 43 fields. Pair averaging changes precision.",
    ),
    (
        "ST-066",
        "paired_surveys",
        "10.1371/journal.pone.0282627",
        "S1 file and Tables 1, 2 and 4",
        "Vaccination counts agree. Baselines and a test statistic conflict. Only four rows have opposite-arm support on eight exact fields.",
    ),
    (
        "ST-067",
        "cardiac_plots",
        "10.1017/S0950268820002587",
        "Figures 11 and 12, results on page 8",
        "Both plots reproduce the seven ICU risk ratios and weights. Mortality in the text has a different estimate.",
    ),
    (
        "ST-068",
        "collection_ranks",
        "10.1371/journal.pone.0257016",
        "Figures 2 and 4 and S1 Table",
        "The chart repeats. The supplement reproduces the pooled comparison, with only 189 of 1,599 pairs within collection groups.",
    ),
    (
        "ST-069",
        "figure_pairs",
        "10.1016/j.sjbs.2021.09.072",
        "Figures 3 and 10, PDF pages 5 and 7",
        "One displayed PDF object occurs under captions specifying different comparisons.",
    ),
    (
        "ST-070",
        "prone_endpoint",
        "10.1177/17534666231164536 10.1007/s11739-023-03434-1",
        "Cohort pages 5, 6 and 13, review Table 1 and Figure 3",
        "The cohort reports 60 ICU admissions. The review uses 71 intubations. The mapping is unresolved and the row has the largest effect on Q.",
    ),
    (
        "ST-071",
        "score_space",
        "10.3390/diagnostics14222557",
        "Figures 1 and 2 and Table 4",
        "Two synthetic profile tables reproduce the five binary component margins and score performance with 9 versus 125 classification errors.",
    ),
    (
        "ST-072",
        "linked_tables",
        "10.5578/tt.202402929 10.1177/17534666231164536 10.3390/diagnostics14222557 10.1007/s15010-021-01624-7 10.3390/vaccines10101731 10.3390/jcm12113821 10.3390/ijerph18178924 10.3390/pathogens11060652 10.1002/hsr2.699 10.3390/nu14061237 10.3390/antibiotics11111519 10.3390/v13030371 10.3390/jcm10173784 10.1111/ajt.17141 10.3390/ijerph192114585",
        "Fifteen archived PDFs, individual pages listed in the record",
        "Twelve totals disagree with their parts and nine estimates fall outside adjacent intervals after allowing for rounding.",
    ),
    (
        "ST-073",
        "integer_score",
        "10.3390/ijms27041770",
        "Tables 5, 7 and 8",
        "Two equivalent thresholds on an integer score have different reported performance.",
    ),
    (
        "ST-074",
        "prevalence",
        "10.1371/journal.pone.0261508",
        "Table 7",
        "Seven thresholds imply disjoint admission rates under ordinary single-cohort ratios.",
    ),
    (
        "ST-075",
        "figure_pairs",
        "10.1016/j.compbiomed.2021.104753",
        "Figures 4–6, PDF pages 7–8",
        "Six panels repeat for the five-profile negative group in the PDF and publisher files.",
    ),
    (
        "ST-076",
        "figure_sources",
        "10.1136/bmjopen-2021-051284",
        "Figures 1 and 2, pages 3–4",
        "The map repeats in one archived copy. Another copy contains the study design.",
    ),
    (
        "ST-077",
        "figure_sources",
        "10.1016/j.oooo.2021.09.011",
        "Figures 2 and 3 and Table III",
        "A repeated morale chart and a response denominator that only fits one block.",
    ),
    (
        "ST-078",
        "figure_pairs",
        "10.1093/hmg/ddac007",
        "Figures 2 and 4, PDF pages 4–5",
        "Two selection procedures share one displayed diagram.",
    ),
    (
        "ST-079",
        "figure_sources",
        "10.1016/j.ohx.2021.e00223",
        "Figures 2 and 21, PDF pages 4 and 17",
        "The assembled device repeats in place of a labelled sequence.",
    ),
    (
        "ST-080",
        "periods",
        "10.1007/s00404-022-06838-0 10.1186/s12890-023-02643-w",
        "Table 1 and Results, page 3 and Table 2, page 5 respectively",
        "The significant gravidity row is described as miscarriage history. A second study has two adjusted estimates outside their intervals.",
    ),
    (
        "ST-081",
        "cova",
        "10.1016/j.eclinm.2023.102383",
        "Methods page 5, Table 2 page 9 and Supplementary Figure S2",
        "Three participants are mentioned for missing data. With observed binary outcomes fixed, the primary means require at least five participants overall and seven across disjoint protocol groups under common coding.",
    ),
    (
        "ST-082",
        "cox_events",
        "10.1136/bmjopen-2021-049949",
        "Abstract, Methods and Results page 3, Table 1 page 4 and Table 3 page 6",
        "With 107 deaths, eight confidence intervals are too narrow for ordinary binary Cox inverse-information Wald intervals. Five more exceed the bound if group death counts carry across tables.",
    ),
    (
        "ST-083",
        "followup_events",
        "10.3390/covid5060076",
        "Methods pages 3–4, Table 1, Figure 4, Supplementary Table S1 and Figure S2",
        "The cohort has 557 deaths. The follow-up plot labels 1,549 events. Its male versus female interval requires at least 996 events under standard binary Cox information assumptions.",
    ),
    (
        "ST-084",
        "mortality_pairs",
        "10.1002/jgh3.70142",
        "Abstract, Methods, Table 1, section 5.4 and Figure 2C–D",
        "Losses counted as deaths account for 20.21 of 20.85 percentage points under the reported margins. The risk table rises from 92 to 96 and the abstract combines full rates with the matched plot p-value.",
    ),
    (
        "ST-085",
        "mortality_pairs",
        "10.3389/fimmu.2023.1122510",
        "Tables 1 and 3 and Results page 6",
        "A male hazard interval needs at least 107 events under standard Cox information assumptions in a cohort with 28 deaths. The unadjusted NET p-value differs between text and table.",
    ),
    (
        "ST-086",
        "mortality_pairs",
        "10.2147/IJGM.S313757",
        "Tables 1, 5 and 6",
        "The adjusted gender interval needs at least 296 deaths under standard binary Cox assumptions, against 50 reported. Both models show a reversal of age and gender precision.",
    ),
    (
        "ST-087",
        "mortality_pairs",
        "10.18632/aging.202456",
        "Tables 1 and 3",
        "Three p-values exceed the limits from the corresponding intervals under a common log-Wald test. Two interval widths also exceed the information from 507 deaths under standard binary Cox assumptions.",
    ),
    (
        "ST-088",
        "trial_windows",
        "10.3389/fcvm.2024.1381408",
        "Table 1 and Figures 3 and 6",
        "The 30-day and 90-day results from INSPIRATION enter three pooled comparisons separately. The two mortality rows carry 36.8% of the displayed weight.",
    ),
    (
        "ST-089",
        "trial_windows",
        "10.21037/jtd-24-744",
        "Table 1 and Figure 3A–C",
        "Two follow-ups contribute 562 participant entries each to a 6,342-entry comparison. The pooled contrast includes intermediate-dose regimens.",
    ),
    (
        "ST-090",
        "trial_windows",
        "10.1007/s43465-021-00386-6",
        "Table 2 and Figures 4, 5 and 9",
        "Two reports of overlapping New York hip-fracture admissions receive separate weights. Figure 9 pairs nine confirmed deaths with the combined denominator of 31.",
    ),
    (
        "ST-091",
        "recognition",
        "10.3389/fmed.2021.719472",
        "Table 2 and Figure 2A",
        "A second estimate retains the same 59 controls and omits 22 injuries without documented recognition. Removing it leaves the pooled odds ratio at 1.37 after rounding.",
    ),
    (
        "ST-092",
        "vaccine_type",
        "10.1177/20552076261416313",
        "Abstract, Results, reference 22 and Figure 5",
        "The sole COVID-19 vaccine comparison cites a 2018–19 influenza trial. The influenza subtotal also counts a shared control group twice.",
    ),
    (
        "ST-093",
        "partitions",
        "10.1371/journal.pone.0260287",
        "Abstract, Results, Tables 1, 3 and 4",
        "Seven age bands require a standard deviation of at least 8.54 years. The text gives 34 ± 3.9. Sex counts also vary by grouping.",
    ),
    (
        "ST-094",
        "partitions",
        "10.3390/nu14235029",
        "Tables 2 and 4",
        "Zinc recoveries exceed the user total from sex rows. Two minimum-edit reconciliations of vitamin D counts give opposite crude mortality contrasts.",
    ),
    (
        "ST-095",
        "coinfection",
        "10.1093/ofid/ofaf039",
        "Results and Tables 1–4",
        "All participants are described as COVID-19 positive, yet two models compare positive and negative status. The reported coinfection age counts also sum to 796 for 763 people.",
    ),
    (
        "ST-096",
        "access",
        "10.1093/ofid/ofaf039",
        "Table 1, access to health services",
        "Six counts and six percentages also appear under different headings in a vaccine study. They fit the vaccine groups and exceed the infection groups by 63 and 160.",
    ),
    (
        "ST-097",
        "nested_counts",
        "10.1016/j.dsx.2021.05.005",
        "Results and Table 2",
        "The disease-specific counts imply at least 341 deaths against 318 reported. Even assigning all 195 patients with both conditions to the overlap leaves 330 deaths.",
    ),
    (
        "ST-098",
        "nested_counts",
        "10.3389/fpubh.2023.1222868",
        "Tables 1–3",
        "The oldest group contains 41 acute long COVID cases but 56 with two additional conditions. At least 214 people would need both duration labels to reconcile the comorbidity counts.",
    ),
    (
        "ST-099",
        "nested_counts",
        "10.1016/j.dsx.2021.05.021",
        "Tables 2, 3 and 4b",
        "Under unweighted binary logistic regression, no common subset omitting fewer than 444 of 966 participants can yield the 11 checked univariate odds ratios.",
    ),
    (
        "ST-100",
        "icu_block",
        "10.3390/jpm13020195",
        "Table 2, signs and symptoms and treatment",
        "Fourteen rows recur under new group sizes. All 28 percentages disagree with the ICU denominators and fatigue is reported for 72 of 71 cases.",
    ),
    (
        "ST-101",
        "il8_threshold",
        "10.7150/ijms.50039",
        "Table 3, interleukin-8 before invasive ventilation",
        "The median allows at most 11 of 23 measurements at or above 62. The table reports 14. No split at the given group sizes yields the printed p-value under three standard tests.",
    ),
    (
        "ST-102",
        "survey_margins",
        "10.3389/fpsyg.2021.805790",
        "Table 1",
        "The Italian column is headed 920 but its sex counts total 944. One combined residence count is 88 for groups of 730 and 150.",
    ),
    (
        "ST-103",
        "paired_rates",
        "10.1016/j.ccell.2021.01.001",
        "Table 1",
        "The control column lists lymphoma as 4/9 (55.6%) and leukemia as 5/9 (44.4%). The two percentages fit the opposite fractions.",
    ),
    (
        "ST-104",
        "paired_rates",
        "10.1002/cti2.1369",
        "Table 5",
        "The vaccination group lists male as 31% (33/48) and female as 69% (15/48). The two percentages fit the opposite fractions.",
    ),
    (
        "ST-105",
        "paired_rates",
        "10.1016/j.ijid.2022.02.034",
        "Table 3",
        "In the propensity-score section, worsening is listed as 3/67 (6.0%) with HCQ/CQ and 4/67 (4.5%) without. The two percentages fit the opposite fractions.",
    ),
    (
        "ST-106",
        "paired_rates",
        "10.3389/fimmu.2022.923017",
        "Table 1",
        "Both the IBFD PIS and MGSTI score sections list 6/11 (45.5%) followed by 5/11 (54.5%) in the worsening column. The two percentages fit the opposite fractions.",
    ),
    (
        "ST-107",
        "paired_rates",
        "10.1016/j.idnow.2022.09.012",
        "Table 3",
        "Period 2 lists yes as 1,091/1,332 (18.1%) and no as 241/1,332 (81.9%). The two percentages fit the opposite fractions.",
    ),
    (
        "ST-108",
        "paired_rates",
        "10.11606/s1518-8787.2022056004045",
        "Table 1",
        "The female row gives 21,875/49,197 (55.5%) and the male row gives 27,322/49,197 (44.5%). The two percentages fit the opposite fractions.",
    ),
    (
        "ST-109",
        "stroke_periods",
        "10.1016/j.jstrokecerebrovasdis.2020.105321",
        "Table 1, mortality and disability",
        "Five rows recover the published percentages when the last column uses non-events as the second number. Three exact p-values also agree.",
    ),
    (
        "ST-110",
        "pain_visits",
        "10.1097/PR9.0000000000001336",
        "Table 2 and Results",
        "The reported 22.93% implies 567 visits with 130 events. The surrounding rows allow at most 538. Direct division reverses the crude comparison.",
    ),
    (
        "ST-111",
        "group_totals",
        "10.1136/bmjopen-2022-065568",
        "Table 1, two or more vaccination doses",
        "Both PCR groups account for 55 vaccinated participants out of 94. The overall column reports 80 of 94.",
    ),
    (
        "ST-112",
        "group_totals",
        "10.1016/S1470-2045(20)30314-4",
        "Table 2, complications",
        "Hospitalised and non-hospitalised counts sum to 106 cases of pneumonia or pneumonitis. The overall column gives 125.",
    ),
    (
        "ST-113",
        "group_totals",
        "10.1093/ehjopen/oeaf130",
        "Table 1, acute myocardial infarction",
        "Subgroup counts total 640, consistent with the overall percentage. The printed total is 340.",
    ),
    (
        "ST-114",
        "conditioning",
        "10.14740/jocmr4218",
        "Tables 1–3, study 7 and source Table 3",
        "The review reports ICU admission by condition under headings for condition prevalence by severity. Transposition preserves the odds ratio and Peto inputs.",
    ),
    (
        "ST-115",
        "partition_witnesses",
        "10.1016/j.heliyon.2024.e39044",
        "Tables 5–1 and 5–2",
        "Two subgroup counts and the survival table support 54 deaths among 75 ventilated patients. The overall cell gives 31.",
    ),
    (
        "ST-116",
        "partition_witnesses",
        "10.3390/v13122445",
        "Table 1, two hemoglobin thresholds",
        "Two published totals equal the complements of the subgroup counts. The reported tests fit both orientations.",
    ),
    (
        "ST-117",
        "partition_witnesses",
        "10.3389/fpubh.2022.925519",
        "Table 3, C-reactive protein",
        "The total column gives ten of 45 values below four. The median requires at least 23 and the subgroups give 28.",
    ),
    (
        "ST-118",
        "partition_witnesses",
        "10.3390/jcm14145136",
        "Tables 2 and 5",
        "The admission groups give eight cases of bilateral pneumonia. The overall cell gives 25.",
    ),
    (
        "ST-119",
        "diabetes_pair",
        "10.3390/microorganisms12112149",
        "Table 1, diabetes by HIV status",
        "The two papers report identical diabetes fractions. The later p-value does not follow from the printed counts or any counts consistent with its percentages under three standard tests.",
    ),
    (
        "ST-120",
        "plasma_clock",
        "NCT04340050",
        "Outcome 10 and adverse events, all-cause mortality",
        "Two fields labelled 28 days report zero and two deaths among ten people. Only the survival outcome specifies plasma administration as time zero.",
    ),
    (
        "ST-121",
        "ordinal_groups",
        "10.4235/agmr.23.0071",
        "Results and Tables 1 and 2, diabetes and solid cancer",
        "The diabetes total of 267 is the complement of the 106 cases in the outcome groups. The grouped counts recover the crude odds ratio and both limits. Solid cancer totals zero versus 29.",
    ),
    (
        "ST-122",
        "long_column",
        "10.3390/v16121955",
        "Table 1, persistent Long COVID column, BMI through vaccination",
        "Five BMI entries total 150 for 74 people. Six counts run from 28 to 33 at 38.4% each. One of 13,400 bounded BMI allocations matches the printed Pearson p-value under stated assumptions.",
    ),
    (
        "ST-123",
        "long_forest",
        "10.3390/biomedicines13122859",
        "Table 1, Figures 2 and 3, sections 2.8 and 3.1–3.5",
        "With the plotted proportions, tabulated sample sizes and specified random-effects method, a conservative lower bound exceeds 30% against the printed 18%. The actual analysis denominators need confirmation.",
    ),
    (
        "ST-124",
        "shifted_profiles",
        "10.3389/fimmu.2021.789317",
        "Supplementary Table 2, COVID-19 sheet, sample columns 14–70",
        "Across 11,663 rows, 57 columns reduce to three profiles plus systematic offsets. Which matrix was analysed remains unresolved.",
    ),
    (
        "ST-125",
        "count_break",
        "10.3389/fimmu.2021.789317",
        "Supplementary Table 1, count columns, 87 data rows",
        "Six clean counts and three raw counts reach 26.5 million. Reordering cannot reconcile the columns under common-unit subset counting. Same study as ST-124.",
    ),
    (
        "ST-126",
        "fixed_fraction",
        "10.3389/fgene.2021.753839 10.3389/fimmu.2021.789317",
        "Supplementary Table 1 in each article, all 43 rows versus the first 33 of 87",
        "One retention fraction reproduces all 43 clean counts to the nearest integer. A different fraction fits the first 33 rows of ST-125. Exploratory comparison.",
    ),
    (
        "ST-127",
        "sorted_counts",
        "10.3389/fgene.2021.741858",
        "Data Sheet 1, first worksheet, rows 3–212 and total row 214",
        "All three totals reconcile, but 100 clean counts exceed raw counts. A permutation can restore nesting in many ways. Plant genetics comparator.",
    ),
    (
        "ST-128",
        "paired_clock",
        "10.3389/froh.2026.1943222",
        "Abstract, Tables 1 and 2, Methods and ClinicalTrials.gov NCT07068282",
        "Only 13 baseline positives are reported. The claimed 17 conversions and p = 0.0016 cannot be recovered from any complete-case paired table. ClinicalTrials.gov submission followed completion.",
    ),
    (
        "ST-129",
        "matched_reports",
        "10.1016/j.jcrc.2023.154291",
        "Table 3, secondary infections in 56 matched pairs",
        "All four rows report p < 0.001. The smallest possible two-sided exact McNemar p-value across all four is 0.015625, assuming complete pairs.",
    ),
    (
        "ST-130",
        "matched_reports",
        "10.1016/j.jcv.2020.104577",
        "Table 2, prevalence at diagnosis and follow-up",
        "Five printed comparisons conflict with the paired margins under both stated and percentage-implied cohort sizes. Different subsets can reconcile some rows.",
    ),
    (
        "ST-131",
        "complement_odds",
        "10.1093/ofid/ofad532",
        "Table 2 therapy rows and Table 1 totals",
        "Two second-column cells complete the first group. Unique alternative counts reproduce both crude odds ratios and Pearson p-values given fixed group sizes.",
    ),
    (
        "ST-132",
        "one_group",
        "10.1002/emp2.13061",
        "Table 3, ICU admission by 48 hours and floor-only reference",
        "The counts give 0.87. Exchanging 767 and 333 in one column reproduces 4.61 and both confidence limits.",
    ),
    (
        "ST-133",
        "one_group",
        "10.1186/s12866-026-05175-5",
        "Tables 3 and 5 and results text",
        "The leukocytosis counts give 0.20 against 3.95. The text gives ICU admission the interval displayed for ventilation.",
    ),
    (
        "ST-134",
        "arm_partition",
        "10.1186/s12955-026-02518-8",
        "Table 1, baseline subgroups across three arms of EPIC-IC",
        "Three categories add across arms but disagree across complementary severity groups. An earlier report of the same trial provides a comparison.",
    ),
    (
        "ST-135",
        "cardiac_margins",
        "10.34172/jcvtr.33107",
        "Tables 2 and 3, unadjusted death and composite outcomes",
        "No common denominators reproduce the two unadjusted odds ratios with the displayed event counts. The four-component counts sum to 74 against 69.",
    ),
    (
        "ST-136",
        "cardiac_margins",
        "10.1016/j.jacadv.2023.100440",
        "Table 1, coronary artery disease and obesity",
        "The coronary disease row reports 378 overall against 68 across subgroups. None of 20 compatible denominator pairs gives the obesity p-value under ordinary chi-square analysis.",
    ),
    (
        "ST-137",
        "repeated_split",
        "10.3389/fcvm.2022.950952",
        "Table 1, transfers and in-hospital deaths, and Results",
        "The two death counts repeat the transfer counts and sum to 81 against 38 overall. Only 10 and 28 recover p = 0.218 under uncorrected Pearson testing.",
    ),
    (
        "ST-138",
        "repeated_split",
        "10.1016/j.lana.2022.100244",
        "Tables 1 and 3, shortness of breath at admission",
        "The post-discharge subset contains 680 admission cases against 317 in the larger group. The published correction concerns authorship.",
    ),
    (
        "ST-139",
        "repeated_split",
        "10.7759/cureus.41527",
        "Table 5, acute kidney injury and cardiogenic shock",
        "The two kidney injury counts add to 21 against 153. The smaller group cannot absorb the 132 missing cases.",
    ),
    (
        "ST-140",
        "proxy_weight",
        "10.7759/cureus.14279",
        "Figure 5 and the Mei and Zhou source tables",
        "Two rows carrying 78.5% of the mortality analysis match admission laboratory counts. Zhou separately reports different chronic kidney disease counts. Excluding both widens the interval from 3.27–9.54 to 1.58–15.99.",
    ),
    (
        "ST-141",
        "control_fields",
        "10.3389/fimmu.2022.1025500 10.3390/vaccines10030435",
        "Figures 1 and 2 in both papers, especially panels C and E in the later paper",
        "In each of two figures, Alpha D28 and Delta D28 controls share a microscopic field that also appears in an earlier Alpha panel. The correct assignment needs verification.",
    ),
    (
        "ST-142",
        "cell_grid",
        "10.1186/s12974-022-02514-x 10.1186/s12868-022-00728-6",
        "Figure 1A and the associated Results paragraphs in both papers",
        "All four fields match across papers attributing the grid to different cell types. The December 2026 correction addresses Figure 6B.",
    ),
    (
        "ST-143",
        "ginger_trial",
        "10.1097/MD.0000000000038289 10.1186/s13063-020-04765-6",
        "Registry revisions 135711 and 203344, Tables 3 and 5",
        "The endpoint list changed. Of 30 symptom p-values, 28 match the smaller one-sided Fisher tail.",
    ),
    (
        "ST-144",
        "nano_discharge",
        "10.1155/2023/5734675",
        "Figure 1, Results and Tables 1 and 2",
        "Eight losses in one arm affect discharge comparisons differently. Four baseline p-values match the next binary row.",
    ),
    (
        "ST-145",
        "epithelium",
        "10.3390/vaccines11111727",
        "Page 9, Figure 4, panels c and f",
        "The same microscopy field appears under different tissue labels within one study group.",
    ),
    (
        "ST-146",
        "comorbidity_shift",
        "10.1097/MD.0000000000029902",
        "Statistical analysis, Tables 1 and 3, Results section 3.1",
        "The printed p-values and group counts imply opposite eligibility for diabetes and hypertension under the stated screening threshold.",
    ),
    (
        "ST-147",
        "henan",
        "10.1186/s12879-025-10643-w 10.3389/fendo.2025.1467303 10.1038/s41598-025-34514-1",
        "Kidney and diabetes matched workbooks, hypertension Discussion refs 28 and 30",
        "The matched samples share 41 exact laboratory profiles across 19 columns. The studies use different comparators.",
    ),
    (
        "ST-148",
        "response_units",
        "10.1186/s13643-024-02597-y 10.1038/s41467-021-22034-1 10.3389/fimmu.2021.708523",
        "Methods, Table 1 and appendix Figures S4, S6 and S7",
        "One denominator counts 185 specimens from 125 participant labels. Two reports share 64 exact antibody profiles and contribute separate rows in three pooled estimates.",
    ),
    (
        "ST-149",
        "five_events",
        "10.1007/s40121-021-00460-4",
        "Abstract, statistical methods and Tables 4–6",
        "The 50% positive predictive value above 20 in validation represents one progression among two people. Four of five progressions occurred at scores of 20 or below.",
    ),
    (
        "ST-150",
        "news_rate",
        "10.1002/ams2.851",
        "Tables 1 and 4, sensitivity and specificity intervals",
        "A 10% severe disease rate reproduces 13 predictive values and 12 intervals. The study observed 18 severe cases among 249 admissions.",
    ),
    (
        "ST-151",
        "marker_direction",
        "10.52225/narra.v5i2.1936",
        "Tables 1 and 3, biomarker performance",
        "Four rows disagree on the direction of prediction under a common binary table. Reversing test labels reproduces the ferritin and D-dimer predictive values.",
    ),
    (
        "ST-152",
        "threshold_side",
        "10.1186/s12879-025-11726-4",
        "Tables 1 and 2, lymphocyte count and two ratios",
        "The lymphocyte predictive values match the opposite side of the cutoff. Both ratio rows match the direction shown.",
    ),
    (
        "ST-153",
        "score_transfer",
        "10.1186/s12877-023-03864-8 10.1111/jgs.16956",
        "Table 4 and reference 14, original Table 2",
        "Two of sixteen performance percentages differ. NEWS negative predictive value changes from 89.2% to 49.2% and ISARIC-4C specificity from 55.9% to 5.9%.",
    ),
    (
        "ST-154",
        "combined_screen",
        "10.1186/s12879-025-12483-0",
        "Abstract, case detection and Tables 3 and 4",
        "Specificity cannot increase when either positive test suffices on the same people. The printed percentages match false-positive rates reconstructed from 37 examinations.",
    ),
    (
        "ST-155",
        "reference_links",
        "10.1057/s41599-025-05304-x",
        "Crossref references and OpenAlex links including 5304_CR133",
        "Fourteen references link to twelve works whose titles and first authors differ from those cited. A COVID mortality paper takes the place of a frailty study.",
    ),
    (
        "ST-156",
        "shifted_titles",
        "10.3389/fimmu.2023.1045009",
        "References 158–162, 164 and 166–179",
        "Twenty printed DOIs resolve to the preceding reference title. Fourteen of the entries form a consecutive run.",
    ),
]


def normalize(s):
    return re.sub(
        r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", "", unquote(s.strip()).lower()
    )


def records():
    for key, script, ids, where, summary in ITEMS:
        title = (
            (HERE / (key + ".md"))
            .read_text(encoding="utf8")
            .splitlines()[0]
            .split(" · ", 1)[1]
        )
        yield dict(
            id=key,
            title=title,
            dois=[i for i in ids.split() if not i.startswith("NCT")],
            **({"trials": ids.split()} if ids.startswith("NCT") else {}),
            location=where,
            summary=summary,
            url=BASE + key + ".md",
            check=BASE + "checks/" + script + ".py",
            updated="2026-12-22" if key in ("ST-141","ST-142","ST-143","ST-144","ST-145","ST-146","ST-147","ST-148","ST-149","ST-150","ST-151","ST-152","ST-153","ST-154","ST-155","ST-156") else "2026-12-21",
            review="AI only",
            cause="unresolved",
        )


def render():
    stream = io.StringIO(newline="")
    csvout = csv.DictWriter(stream, fieldnames=FIELDS, lineterminator="\n")
    csvout.writeheader()
    items = list(records())
    notes = []
    for r in items:
        for doi in r["dois"]:
            csvout.writerow(
                dict(
                    doi=doi,
                    finding_url=r["url"],
                    review=r["review"],
                    source="SheetTrace",
                    added=r["updated"],
                    repo_url=BASE.split("/blob")[0],
                    finding=r["summary"],
                    card_markdown=f"[{r['id']}]({r['url']}) · {r['location']} — {r['summary']}",
                )
            )
        notes.append(
            dict(
                id=r["url"] + "#annotation",
                type="Annotation",
                motivation="commenting",
                body=dict(
                    type="TextualBody",
                    value=r["summary"] + " " + r["url"],
                    format="text/plain",
                    language="en",
                ),
                target=["https://doi.org/" + d for d in r["dois"]]
                + ["https://clinicaltrials.gov/study/" + t for t in r.get("trials", [])],
            )
        )
    page = {
        "@context": "http://www.w3.org/ns/anno.jsonld",
        "id": BASE + "annotations.jsonld",
        "type": "AnnotationPage",
        "items": notes,
    }
    return {
        "index.json": json.dumps(items, indent=2, ensure_ascii=False) + "\n",
        "observatory.csv": stream.getvalue(),
        "annotations.jsonld": json.dumps(page, indent=2, ensure_ascii=False) + "\n",
    }


def compare(path):
    ours = {}
    for record in records():
        for doi in record["dois"]:
            ours.setdefault(normalize(doi), []).append(record["id"])
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = csv.DictReader(f)
        if "doi" not in (rows.fieldnames or []):
            raise ValueError("Expected a doi column")
        ids = {normalize(r["doi"]) for r in rows if r.get("doi")}
        return dict(
            same_header=rows.fieldnames == FIELDS,
            external_dois=len(ids),
            shared={d: ours[d][-1] for d in sorted(ours.keys() & ids)},
            shared_all={d: ours[d] for d in sorted(ours.keys() & ids)},
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--compare", type=Path)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    if args.compare:
        print(json.dumps(compare(args.compare), indent=2))
    else:
        for name, data in render().items():
            path = HERE / name
            if args.check:
                if path.read_bytes() != data.encode():
                    raise SystemExit("Stale " + name)
            else:
                path.write_bytes(data.encode())
