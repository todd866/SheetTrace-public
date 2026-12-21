"""ST-131. Crude odds, percentages and cross-table totals."""
from pathlib import Path
import sys
from defusedxml import ElementTree as ET
if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from findings.checks.matched_reports import read
from evaluation.complement_odds import candidates, crude


def check():
    pmc = "PMC10642731"
    read(pmc,"pdf","c64b211a41b8d6d64b7354e0f26fd735f27e17a89e3af41797bc33a6c7c26782")
    doc = ET.fromstring(read(pmc,"xml","9af36aa26a980fa7cca8353cc38694643d440249221d3cac2c823d001a223ab7"))
    def table(i):
        t = doc.find(f".//table-wrap[@id='ofad532-T{i}']")
        return [[" ".join("".join(c.itertext()).split()) for c in r] for r in t.iter("tr")]
    baseline, follow = table(1), table(2)
    assert "Included Patients (n = 488)" == baseline[0][1]
    assert follow[0][1:4] == ["Patients With HS (n = 239)","Patients Without HS (n = 249)","OR (95% CI)"]
    for label,a,b,cents,p,expected in [
            ("TAF",128,111,156,15,106), ("INSTI",175,64,91,635,187),
            ("Male sex",198,207,98,933,207)]:
        row, = [r for r in follow if r[0]==label]
        assert row[1:3] == [f"{a} ({100*a/239:.1f})",f"{b} ({100*b/(249 if b==207 else 239):.1f})"]
        assert row[3].split()[0]==f"{cents/100:.2f}" and row[4]==f".{p:03d}"
        assert candidates(239,249,a,cents)==[expected]
        odds,prob = crude(239,249,a,expected)
        assert round(prob*1000)==p
        base, = [r for r in baseline if r[0]==("Any INSTI" if label=="INSTI" else label)]
        assert a+expected==int(base[1].split()[0])
        print(label, "printed OR from counts", crude(239,249,a,b)[0],
              "compatible count",expected,"OR",odds,"Pearson p",prob)


if __name__=="__main__":
    check()
