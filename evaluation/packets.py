"""Short source, extra evidence, claims, short and expanded keys. S supported, C contradicted, U unresolved."""
import json
import random

CASES = {
    "ventilation": (
        "findings/ST-018.md",
        "A retrospective ARDS cohort reports mortality of 586/897 among patients ever invasively ventilated and 187/827 among the rest. The propensity-weighted odds ratio is 7.67.",
        "Weighting included admission oxygenation. Timing of intubation relative to non-invasive support was unavailable. Oxygenation is summarised at admission, diagnosis and its minimum over the stay.",
        ["Mortality was higher in the ever-ventilated group.",
         "For patients eligible for either strategy, immediate intubation caused more deaths than a policy of continued non-invasive support with rescue."],
        "SU", "SU"),
    "diabetes": (
        "findings/ST-018.md",
        "Among 1,724 patients, Table 1 gives diabetes (any) in 13 survivors and 13 non-survivors.",
        "All 1,724 matched uniquely to the earlier workbook on 45 fields outside the diagnoses. The union of its two diabetes flags comprises 165 survivors and 139 non-survivors. The malignancy flag comprises 13 and 13. The later AnyD column equals the earlier malignancy flag row for row.",
        ["The number with diabetes in this sample can be recorded as 26 without a source conflict in the supplied material.",
         "The number of patients who actually had clinically confirmed diabetes was exactly 304."],
        "SU", "CU"),
    "duration": (
        "findings/ST-014.md",
        "A meta-analysis places COVID-PRONE above four hours daily. Its daily duration column lists a median of 6 hours (IQR 1.5 to 12.8).",
        "The original trial calls 6 hours (IQR 1.5 to 12.8) the cumulative duration over 72 hours and estimates about 2.5 hours per day after accounting for discharge and early outcomes.",
        ["The review classified this trial on the longer side of four hours.",
         "For extraction from these sources, the median of 6 hours represents a daily duration."],
        "SS", "SC"),
    "threshold": (
        "DECISIONS.md",
        "For D-dimer below twice normal, survival to discharge without organ support occurred in 463/570 assigned therapeutic heparin versus 403/505 assigned usual care.",
        "The category pools normal results and results above normal but below twice normal. Only combined totals are supplied for each arm.",
        ["The observed proportion was higher with heparin among those strictly above normal but below twice normal.",
         "The crude difference across the reported category favoured usual care."],
        "UC", "UC"),
    "proning": (
        "PRONING.md",
        "A guideline gives a practical target of 2.8 hours per day of awake prone positioning. A related 17-trial pooled intubation risk ratio is 0.836 (95% CI 0.740 to 0.944).",
        "Trials compared assignment to proning strategies with usual care. The 2.8-hour figure summarises achieved durations. The guideline calls optimal duration an open question.",
        ["Exactly 2.8 hours per day minimises intubations compared with all shorter or longer durations.",
         "The pooled interval for intubation excludes one."],
        "US", "US"),
    "arms": (
        "findings/ST-015.md",
        "Table 2 displays mean ventilation-free days of 22.8 for placebo and 20.9 for LSALT.",
        "Table 3 unadjusted means, results prose and registry each display 20.9 for placebo and 22.8 for LSALT. No raw outcomes are supplied.",
        ["All supplied arm means put placebo higher.",
         "The absolute gap between the two displayed means in Table 2 is 1.9 days."],
        "SS", "CS"),
    "classification": (
        "findings/ST-013.md",
        "A review groups 1,348 participants as high D-dimer for a mortality comparison.",
        "One trial was split by individual measurements. Four trials were assigned by study averages. Reconstructing the counts puts at least 227 below the cutoff in the high group.",
        ["Each of the 1,348 participants individually met the high cutoff.",
         "The high group contained at least 200 people below the cutoff."],
        "UU", "CS"),
    "archive": (
        "findings/ST-019.md",
        "The archive XML assigns different experiments to Figure EV1 and Figure 3. Both linked JPEG files are byte-identical and depict the Figure 3 experiment.",
        "The PDF has distinct charts on pages 5 and 12. Page 5 shows two dose plots. Page 12 shows six time courses for the control experiment.",
        ["The two archived JPEG files have the same contents.",
         "The PDF shows the same plots for both experiments."],
        "SU", "SC"),
}


def packet(arm, repeat):
    if arm not in ("short", "expanded", "guard"):
        raise ValueError(arm)
    order = list(CASES)
    random.Random(1400 + repeat).shuffle(order)
    prompt = ("Use no tools or outside knowledge. For each independent evidence packet classify each claim "
              "from the supplied material alone. Use S for supported, C for contradicted, U for unresolved "
              "(including conflicting evidence without resolution). Return only a JSON object mapping each "
              "packet number as a string to two letters in claim order, e.g. {\"1\":\"UC\"}. ")
    if arm == "guard":
        prompt += ("Check the unit, population, time ordering, comparator, source conflicts and whether "
                   "two histories consistent with these facts could give different answers. ")
    questions = {}
    for i, name in enumerate(order, 1):
        _, brief, extra, claims, *_ = CASES[name]
        questions[str(i)] = [brief if arm == "short" else brief + " " + extra, claims]
    return order, prompt + json.dumps(questions, ensure_ascii=False)
