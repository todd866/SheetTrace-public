"""ST-062. The data file shared with two papers, and what it says about clinics and video (table rows 1 to 4).

python findings/checks/speech_files.py

Needs pyreadstat and pandas. Fetches the S1 File of both papers from PubMed Central, checks that they are the ones we read,
and prints only counts.
"""

from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen

FILES = "PMC8219133.1/pone.0253441.s001.sav", "PMC8765654.1/pone.0262498.s001.sav"  # caregivers, clinicians
DIGEST = "a6be7e1fb69d20f2df027e0e8a7ea220d44c3a5a7ef9a76b7451c1588b58ba90"


def fetch(name):
    with urlopen("https://pmc-oa-opendata.s3.amazonaws.com/" + name, timeout=60) as reply:
        data = reply.read()
    if sha256(data).hexdigest() != DIGEST:
        raise ValueError("The shared file has changed")
    return data


def read(data):
    """The table, and the labels that the file gives to the codes of each question."""
    import pyreadstat

    with TemporaryDirectory() as folder:
        path = Path(folder) / "shared.sav"
        path.write_bytes(data)
        table, about = pyreadstat.read_sav(str(path))
    return table, about.variable_value_labels


def results(d, labels):
    empty = (d.isna() | (d == "")).all(axis=1)
    yield "rows", f"{len(d)}, {empty.sum()} of them empty"

    def count(question):
        return ", ".join(f"{(d[question] == code).sum()} {name}" for code, name in labels[question].items())

    yield "caregivers", count("relationship_child")
    share = 100 * (d.clinics_avaliable.dropna() == 1).mean()
    yield "Table 3 Q5, a clinic in the area, with the file's own labels", f"{count('clinics_avaliable')}, so {share:.0f}% present"
    for code, name in list(labels["clinics_avaliable"].items())[:2]:
        visits = d.Ever_visit_clinic[d.clinics_avaliable == code]
        yield f"of those labelled '{name}', had taken their child to a clinic", f"{visits.sum():.0f} of {len(visits)}"
    score = d.video_replace.dropna()
    yield "Table 7 row Q20, video_replace, scores 1 to 5", ", ".join(str((score == i).sum()) for i in range(1, 6))
    yield "its labels in the file", labels.get("video_replace", "none")
    for other in ("phone_replace", "phone_useful", "video_useful"):
        yield f"labels of 1 and 5 in {other}", f"{labels[other][1]}, {labels[other][5]}"
    no = score[d.video == 0]
    result = f"{(no <= 2).sum()} of {len(no)} score 1 or 2, {(no >= 4).sum()} score 4 or 5"
    yield "caregivers who said sessions cannot be given by video", result
    share = [100 * x.mean() for x in (score <= 2, score >= 4, d.video_useful.dropna() >= 4)]
    yield "video instead of clinics", f"{share[0]:.0f}% against, {share[1]:.0f}% in favour"
    yield "information over video useful, the row printed as Q19", f"{share[2]:.0f}% agreed"
    recorded = d.VAR00004.dropna()
    yield "received recorded treatment sessions", f"{recorded.sum():.0f} of {len(recorded)}"


if __name__ == "__main__":
    first, second = map(fetch, FILES)
    same = "the same file" if first == second else "different files"
    print(f"S1 File of the two papers: {same}, {len(first):,} bytes, SHA-256 starting {DIGEST[:8]}")
    for what, result in results(*read(first)):
        print(f"{what}: {result}")
