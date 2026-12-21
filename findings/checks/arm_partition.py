"""ST-134. Check the two baseline tables independently."""
from pathlib import Path
import re, sys
if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from findings.checks.one_group import source, table, clean
from evaluation.arm_partition import violations


def check():
    for later,(p,pdf,xml) in enumerate([
        ("PMC12602859","0b802d02cab8daa59866c1303c8da757d947802a90014995dd1c2811742e941b",
         "b5b16abc6d7f4fa0b6f87af6f11966ee429a4f3ebec02d7cd0c70ae828cc1324"),
        ("PMC13123141","69f485d99bfd18cd0fcb10cb2226c8cbf0fa67a1bebac1ab175ee8af02c7fac6",
         "995f3cd0033a552ed9d0ad87d1b879490b1ce4a65e0936f104f6cf723fefd11d")]):
        doc=source(p,pdf,xml)
        assert "NCT05438602" in clean(doc)
        t=table(doc,"Tab1")
        assert "Severely" in t[0][2] and "Non-severely" in t[0][3]
        assert [int(re.search(r"n = (\d+)",c)[1]) for c in t[1]]==[54,51,51,156,20,17,20,57,34,34,31,99]
        for name,expected in [("Solid tumor",[1,3]),("Moderate or severe primary",[0,3]),
                              ("Not meeting any" if later else "No reason obtained",[1,3]),
                              ("Hematologic malignancy",[])]:
            row,=[row for row in t if row[0].startswith(name)]
            v=[int(c.split("(")[0]) for c in row[1:]]
            assert len(v)==12
            result=violations(v[:4],v[4:8],v[8:])
            assert result==dict(totals=[],partition=expected if later else [])
            print(p,name,v,result)


if __name__=="__main__":
    check()
