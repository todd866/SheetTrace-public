"""ST-057. Reads a hash-locked public SAV and emits aggregate statistics only."""
from hashlib import sha256
from pathlib import Path
import sys

if 'envelope' not in globals():
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from evaluation.rank_reversal import envelope
    from evaluation.observation_bits import bits, predictive_gain

SHA = "74ec71e0650230acfb441f59480ab1d8c54799c63ea5ae5f0797d080cb355cd7"


def pairs(pos, neg):
    diff = pos[:, None] - neg
    wins, ties = int((diff > 0).sum()), int((diff == 0).sum())
    return wins, ties, diff.size, (wins + ties/2) / diff.size


def audit(path):
    import pyreadstat
    if sha256(Path(path).read_bytes()).hexdigest() != SHA:
        raise ValueError("unexpected supplement revision")
    data, _ = pyreadstat.read_sav(str(path))
    a = data[data.F1 == 1]
    y = a.RadED_FiED_answer6
    d, c = a.Lab10, a.Lab5
    if not (len(a) == 574 and y.sum() == 47 and
            y.isin([0,1]).all() and a.Y1.isin([0,1]).all() and
            (a.Y1[y==1] == 1).all() and (a.CTPA_wel_geen[y==1] == 1).all()):
        raise ValueError("unexpected outcome or grouping")
    out = {}
    for name, group in [('all',y==0),('protocol',a.Y1==1),
                        ('other',a.Y1==0),('scan_flag',a.CTPA_wel_geen==1)]:
        out[name] = [pairs(x[y==1].to_numpy(), x[group & (y==0)].to_numpy())
                     for x in (d,c)]
    for label, eligible in [('outside_rule',a.Y1==0),
                            ('negative_scan_flag',a.CTPA_wel_geen==0)]:
        bounds = list(envelope(d.tolist(), c.tolist(), y.tolist(), eligible.tolist()))
        out[label] = [int(eligible.sum()), bounds[0], bounds[11], bounds[12],
                      next(k for k, lo, _, _ in bounds if lo < 0)]
    out['scan_flags'] = [int(((a.Y1==0) & (a.CTPA_wel_geen==1)).sum()),
                         int(a.CTPA_wel_geen.isna().sum())]
    for tag, mask in [('D', d >= 1000), ('C', c > 100)]:
        for label, group in [('all', y.notna()), ('rule', a.Y1==1),
                             ('scan', a.CTPA_wel_geen==1)]:
            counts = [[int((group & (mask==b) & (y==v)).sum()) for v in (0,1)]
                      for b in (False,True)]
            out[tag+label] = (counts,bits(counts),predictive_gain(counts))
        out[tag+'conditional'] = out[tag+'rule'][1]*333/574
    return out


if __name__ == '__main__':
    print(audit(sys.argv[1]))
