"""ST-140. Aggregate data transcribed from Figure 5, checked against source rows."""
from pathlib import Path
import sys,subprocess
from hashlib import sha256
if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from findings.checks.one_group import source,table,clean
from findings.checks.matched_reports import read
from defusedxml import ElementTree as ET
from evaluation.proxy_weight import pool

# CKD among deaths, deaths, CKD among survivors, survivors. Zhang has no estimable row.
ROWS=[(3,17,1,85),(4,113,1,161),(69,132,14,91),(1,19,2,88),(3,108,1,85),(5,54,3,137)]


def asset(p,f,h):
    b=subprocess.check_output(["curl","-fsSL","--max-time","60","--max-filesize","12000000",
        f"https://pmc-oa-opendata.s3.amazonaws.com/{p}.1/{f}"])
    assert sha256(b).hexdigest()==h


def sources():
    later=ET.fromstring(read("PMC10500237","xml",
        "959803ff933e702e75561eeffe391ae212a33c0e2e74aca83b1ffdf7920e3c1f"))
    assert any(all(s in "".join(p.itertext()) for s in
                   ("Menon","443","85","CKD","5.58","3.27","9.54"))
               for p in later.findall(".//body//p"))
    review=source("PMC8093366","cd80ea80fc0bdb2ad218af34b88fa04e4663b4c7ac4b7e0c292ac5fb780b8005",
        "219bd9fa248063659bd9c1bb8bf6cea7b1843ea9bf19a50a41dd2ef3c5df52bb")
    asset("PMC8093366","cureus-0013-00000014279-i05.jpg","ba6f5f1ab1fac1fabe6ef3200d3c7acafe82bc89fce4ea3cbdddce4f4a8d314a")
    t=table(review,"TAB1")
    assert t[0][7]=="CKD patients"
    for j,(a,m,b,n) in enumerate(ROWS,1):
        assert int(t[j][4])==m+n and int(t[j][7])==a+b
    for j,doi in enumerate(["10.1093/cid/ciaa243","10.1136/bmj.m1091","10.3389/fmed.2020.595503",
            "10.1186/s13054-020-02895-6","10.1136/bmjdrc-2020-001343","10.1016/S0140-6736(20)30566-3"],7):
        assert doi in clean(review.find(f".//ref[@id='REF{j}']"))
    mei=source("PMC7873923","73cbb8bbd3e4baaccfb72b7cdf0b773b39a2fcb3106f0da9e6479105f662b850",
        "36f17d164ad90ab5917a2c3fa4e1b26782c62a02b2c7a6d861fea46719132412")
    u=table(mei,"T1")
    assert u[0][1:4]==["Overall","Survivor","Deceased"]
    assert u[2][1:4]==["223","91 (40.8)","132 (59.2)"]
    assert u[88][0]=="Urea, mmol/L"
    assert u[91][:4]==[">7.5 (female) or 9.5 (male)","83 (37.2)","14 (15.4)","69 (52.3)"]
    zhou=source("PMC7270627","1b9f4a28378fdb4bd1b47cd2c3c0d191f82735bf4c2ecf13ffb6ceefc6fd70fa",
        "490df5d5ec8fa8fe6a904ae8a555d244e7adde1ce6f8dd865b3de7a2b52948a8")
    v=table(zhou,"tbl1")
    assert v[0][2:5]==["Total (n=191)","Non-survivor (n=54)","Survivor (n=137)"]
    assert v[14][1:5]==["Chronic kidney disease","2 (1%)","2 (4%)","0"]
    assert v[51][:4]==["Creatinine >133 μmol/L","8/186 (4%)","5 (9%)","3/132 (2%)"]
    chen=ET.fromstring(read("PMC7190011","xml","fc892cdeb43607e1d68fbaa3710b37105abf40fcaf2061442b15cb6310008906"))
    assert table(chen,"tbl1")[26]==["Chronic kidney disease","4 (1)","4 (4)","1 (1)"]
    wang=ET.fromstring(read("PMC7192564","xml","4839388c7bcb189b697d17b34014ab14d1c4faddac0f1be324de7545f2d8623f"))
    yan=ET.fromstring(read("PMC7222577","xml","a0b7fc6fc12a97976503c7efb1408eb8de80f2b715bcdec5b12fd487d7394eee"))
    assert table(wang,"Tab1")[17][:4]==["Chronic kidney disease","3 (2.8)","2 (2.3)","1 (5.3)"]
    assert table(yan,"T3")[10][:4]==["Chronic kidney disease","4 (2.1)","1 (1.2)","3 (2.8)"]
    # Cao is independently checked at the publisher. Figure images are hash-checked, not OCR.
    lin=source("PMC7985947","763c1abeefaa939513028830916e565254db049d7bcd4e8b105b1224b9f272f7",
        "ac9e3fa73a17a663c2d61b949a7b7137ea0cb97c96b7a497165a9175ea9cdc6e")
    assert table(lin,"table1-2040622321998860")[12][7]=="4 (1.4)"
    assert "10.1136/bmj.m1091" in clean(lin.find(".//ref[@id='bibr31-2040622321998860']"))
    asset("PMC7985947","10.1177_2040622321998860-fig2.jpg","f4e49e8f11c0a6f52708c35f998a057b3f1d80fc791de51147caabe3beed2d3f")


def estimates():
    full=pool(ROWS)
    assert [round(100*float(w),1) for w in full["shares"]]==[5.3,5.9,65.2,4.8,5.5,13.3]
    assert [round(x,2) for x in full["estimate"]]==[5.58,3.27,9.54]
    print("Two-row share",float(full["shares"][2]+full["shares"][5]))
    for skip in [(),(2,),(5,),(2,5),(1,2,5)]:
        p=pool([row for i,row in enumerate(ROWS) if i not in skip])
        print("Omit indices",skip,p["estimate"],"Q",p["q"])


if __name__=="__main__":
    estimates()
    sources()
