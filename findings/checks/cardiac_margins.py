"""ST-135 and ST-136. Check public aggregate tables against versioned sources."""
from pathlib import Path
import sys
from itertools import product
from scipy.stats import chi2_contingency
if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from findings.checks.one_group import source, table, clean
from evaluation.one_group import odds
from evaluation.nested_endpoint import ratios


def infarction():
    doc=source("PMC11866775",
        "d3c56fbb94fda0cc14c510c559a2ca408144a466bcbd02cfb982b8d60eada1a1",
        "1e936bd966475643bdd4e851ee8dce5758022402dc45b84926d085de4138a7df")
    t,u=table(doc,"T2"),table(doc,"T3")
    assert t[0][1:4]==["Entire population (N=10581)","COVID Negative-AMI (N=10017)","COVID positive-AMI (N=564)"]
    assert u[0][1:3]==["COVID AMI N=564","Non-COVID AMI N=10,017"]
    assert "propensity matched" in clean(doc).lower()
    assert t[8][:4]==["Heart failure","06 (0.06%)","02 (0.02%)","04 (0.71%)"]
    for i,j,label,total,b,a,reported in [
            (9,2,"Death",48,21,27,"5.78"),(10,7,"3-P MACE",68,34,34,"2.33"),
            (11,12,"4-P MACE",69,36,38,"2.58")]:
        assert t[i][0].startswith(label)
        assert [int(x.split()[0]) for x in t[i][1:4]]==[total,b,a]
        assert u[j][0].startswith("Unadjusted OR") and u[j][2]=="1"
        assert u[j][1].split()[0]==reported
        print(label,"subgroup sum",a+b,"total",total,"OR",float(odds(564,10017,a,b)),"reported",reported)
    feasible=ratios(564,10017,34,34,4,2,69)
    assert [(a,b) for a,b,r in feasible]==[(34,35),(35,34)]
    print("Possible splits retaining 69",[(a,b,float(r)) for a,b,r in feasible])


def echo():
    doc=source("PMC11198622",
        "b7919607605afbe83adec536beb641ffcdaaf1163fdbeee2cf1dfc99f87816a7",
        "cd895b9399ed7d75b85696446a012ade9cd372b82e3151debacb595905b27234")
    t=table(doc,"tbl1")
    assert t[0][1:4]==["Overall (N = 448)","Male (n = 215)","Female (n = 233)"]
    assert t[11]==["CAD","378 (84%)","33 (15%)","35 (15%)","0.81"]
    assert t[13]==["Obesity","207 (47%)","110 (52%)","98 (43%)","0.896"]
    assert t[12][1:4]==["341 (76%)","154 (72%)","187 (80%)"]
    def possible(a,p,n):
        return [m for m in range(a,n+1) if abs(200*a-2*p*m)<=m]
    pairs=list(product(possible(110,52,215),possible(98,43,233)))
    assert len(pairs)==20
    print("CAD",33+35,"vs",378,"obesity",110+98,"vs",207)
    for correction in (False,True):
        ps=[chi2_contingency([[110,a-110],[98,b-98]],correction=correction).pvalue
            for a,b in pairs]
        assert max(ps)<.101
        print("Continuity correction",correction,"p range",min(ps),max(ps))


if __name__=="__main__":
    infarction()
    echo()
