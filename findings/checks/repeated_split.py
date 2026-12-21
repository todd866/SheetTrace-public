"""ST-137 to ST-139. Preserve totals, compare repeated cells and other endpoints."""
from pathlib import Path
import sys
from scipy.stats import fisher_exact
if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from findings.checks.one_group import source,table,clean
from evaluation.repeated_split import pearson,candidates,bounds


def verify(m,n,t,p,lo,hi,expected):
    low,high=bounds(m,n,t,p)
    assert lo<=low<=high<=hi
    result=candidates(m,n,t,p)
    assert result==[expected]
    assert not candidates(m,n,t,p,True)
    print(t,"determinant interval",low,high,"compatible split",expected,pearson(m,n,*expected))


def milan():
    r=source("PMC9573996","27243dc25397eca7f525fd7e6fb5c327ec5e4e1455cb35f7a528eee097ddb125",
             "8f297123aea785d0c3597d19150d50e71e88509b78e17e47e8ba2965847ff2bc")
    t=table(r,"T1")
    assert t[0][1:4]==["All patient (n = 479)","Before pandemic (n = 170)","During pandemic (n = 309)"]
    assert t[17]==["Transfer from other hospitals","81 (16.9%)","25 (14.7%)","56 (18.1%)","0.340"]
    assert t[18]==["Intra-hospital deaths","38 (7.9%)",*t[17][2:4],"0.218"]
    assert "in-hospital deaths (18.1 vs. 14.7%, p = 0.218)" in clean(r)
    assert round(pearson(170,309,25,56),3)==.340
    verify(170,309,38,218,1668,1672,(10,28))


def brazil():
    r=source("PMC9001143","88cf51ef3f654668fad81dd9bbfd5f927fcb54bfc802e35a6153ecc8f8e18e70",
             "08b11bc7a2df47f338de63e609a50aef1b00fa17487920949bde69d07b44981f")
    notice=source("PMC9212743","0c8862006b4b5196b57bf44549f3186a5698c0497a2780066db979e53e85ac1f",
                  "1d7a130eac474e590e5dedb84eb543d7c971d67f9206d2b75ebab4973d2548cc")
    assert "correct the authorship list" in clean(notice)
    t,u=table(r,"tbl0001"),table(r,"tbl0003")
    assert t[0][1:4]==["All (n = 1589)","Discharged from hospital (n = 1160)","In-hospital death (n = 429)"]
    assert t[42]==["Myalgiaa","398 (25.0)","317 (27.3)","81 (18.9)","< 0.001"]
    assert t[43]==["Shortness of breath or difficulty breathinga","1115 (70.2)",*t[42][2:4],"0.084"]
    assert u[0][1]=="All (n = 972)" and u[42][1:4]==["680 (70.0)","635 (70.0)","45 (69.2)"]
    assert "From 1108 participants who were discharged, 972" in clean(r)
    assert pearson(1160,429,317,81)<.001
    verify(1160,429,1115,84,22194,22267,(800,315))


def kidney():
    r=source("PMC10404453","b1720d40d51d70d790be35e1125374f783373f65da960816f560017238dbb583",
             "e32c5bbb1551a7918721ceb0b1f407ecc97863f839a05500aaf990d9b3ef00e0")
    t=table(r,"TAB5")
    assert t[0][1:4]==["Total (n = 501)","Non-ACI (n = 105)","ACI (n = 396)"]
    assert t[4]==["Acute kidney injury","153 (30.5)","0 (0)","21 (5.3)","<0.001"]
    assert t[5]==["Cardiogenic shock","21 (4.2)",*t[4][2:4],"0.001"]
    assert t[15][1:4]==["163 (32.5)","12 (11.4)","151 (38.1)"]
    ps=[pearson(105,396,0,21,c) for c in (False,True)]
    ps.append(fisher_exact([[0,105],[21,375]]).pvalue)
    assert min(ps)>.0015
    print("Identical splits, Pearson, corrected, Fisher",ps)


if __name__=="__main__":
    milan()
    brazil()
    kidney()
