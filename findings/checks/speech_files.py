"""ST-062. Compare S1 files and enumerate possible item counts."""
from hashlib import sha256
from pathlib import Path
import sys

DIGEST = "a6be7e1fb69d20f2df027e0e8a7ea220d44c3a5a7ef9a76b7451c1588b58ba90"
# Figure 3, yes row, tenths of a percent. Final blank omitted.
YES = [739,826,609,826,522,783,304,217,708,792,391,478,435,130,217,304,182]


def feasible(tenth):
    return [(k,n) for n in range(1,31) for k in range(n+1)
            if 2*abs(1000*k-tenth*n) <= n]


def compare(a,b):
    import pyreadstat
    raw=Path(a).read_bytes()
    if raw != Path(b).read_bytes() or sha256(raw).hexdigest()!=DIGEST:
        raise ValueError("supplements differ or changed revision")
    d,_=pyreadstat.read_sav(str(a))
    return d.shape, sorted(d.relationship_child.value_counts().tolist())


if __name__=="__main__":
    print(compare(*sys.argv[1:]))
    print([feasible(x) for x in YES])
