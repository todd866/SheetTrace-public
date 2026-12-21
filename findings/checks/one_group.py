"""ST-132/133. Check source rows, labels, and conditional reconstructions."""
from pathlib import Path
import sys
from defusedxml import ElementTree as ET
if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from findings.checks.matched_reports import read
from evaluation.one_group import matches, wald, odds


def source(p, pdf, xml):
    read(p,"pdf",pdf)
    return ET.fromstring(read(p,"xml",xml))


def clean(c):
    return " ".join("".join(c.itertext()).split())


def table(doc,key):
    wrap=doc.find(f".//table-wrap[@id='{key}']")
    return [[clean(c) for c in row] for row in wrap.iter("tr")]


def rounded(*args):
    return tuple(round(x,2) for x in wald(*args))


def check():
    doc=source("PMC10620376",
        "53f044a554d93d825c80cb9539c1d017afff777aa8803ed08794c469ce83591f",
        "efbc15340a09e478c32bc09e52c2b853f50a0150db838fe20ab1d97c5d0dce49")
    t=table(doc,"emp213061-tbl-0003")
    assert "(n = 1100)" in t[0][2] and "(n = 33)" in t[0][3]
    assert t[7]==["ICU admission within 48 hours of arrival","789","767 (69.73%)","22 (66.67%)","4.61 (2.21–9.61)"]
    assert t[8]==["Inpatient floor only b","344","333 (30.27%)","11 (33.33%)"]
    assert "Indicates reference (unexposed) group" in clean(doc)
    assert "ICU admission by 48 hours (OR 4.61" in clean(doc)
    assert t[5][2:]==["179 (16.27%)","14 (42.42%)","3.79 (1.86–7.70)"]
    assert matches(33,1100,14,179,379)==["printed"]
    assert matches(33,1100,22,767,461)==["second"]
    assert rounded(33,1100,22,333)==(4.61,2.21,9.61)
    print("ICU, printed and hypothetical",rounded(33,1100,22,767),rounded(33,1100,22,333))

    doc=source("PMC13397964",
        "b14cfc81b6770d80616f39e225cd1c4c8af91e6932a927a23f4fcf407bac4330",
        "c4a19e54257fb4c5815efefa35e66c05f06a07065272819e24935d07df5a332b")
    lab,out=table(doc,"Tab3"),table(doc,"Tab5")
    assert lab[0][1:4]==out[0][1:4]==["Co-infection (n = 34) (%)","Without co-infection (n = 136) (%)","Crude OR (95% CI)"]
    assert lab[2][:4]==["Leukocytosis","16 (47.06%)","111 (81.62%)","3.95 (1.77, 8.85)"]
    assert matches(34,136,16,111,395)==["second"]
    assert lab[5][1:4]==["19 (55.88%)","31 (22.79%)","4.29 (1.97, 9.56)"]
    assert matches(34,136,19,31,429)==["printed"]
    assert out[2][:4]==["Mechanical ventilation","10 (41.66%)","23(20.35%)","2.16 (0.91, 5.14)"]
    assert out[3][:4]==["ICU admission","18 (52.94%)","29 (21.32%)","4.15 (1.89, 9.13)"]
    assert "ICU admission (OR 4.15, CI 0.91–5.14" in clean(doc)
    assert out[5][:4]==["SOFA score ≥ 2","26 (74.29%)","63 (46.66%)","3.30 (1.44, 7.57)"]
    assert rounded(34,136,18,29)==(4.15,1.89,9.13)
    assert rounded(34,136,10,22)==(2.16,.91,5.14)
    assert rounded(35,135,26,63)==(3.30,1.44,7.57)
    for a,b in [(16,111),(10,23),(26,63)]:
        print("Table counts",a,b,"crude OR",float(odds(34,136,a,b)))


if __name__=="__main__":
    check()
