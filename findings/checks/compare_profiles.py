"""Recheck fixed comparator sets. Cache aggregate results only in memory."""
import json
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import quote
from urllib.request import urlopen

from paired_surveys import audit


@lru_cache(None)
def inspect(pmc, name, digest):
    import pyreadstat
    url = f'https://pmc-oa-opendata.s3.amazonaws.com/{pmc}.1/{quote(name)}'
    with urlopen(url, timeout=35) as f:
        data = f.read(16000001)
    if sha256(data).hexdigest() != digest:
        raise ValueError('changed supplement')
    with NamedTemporaryFile(suffix='.sav') as f:
        f.write(data)
        f.flush()
        d,_ = pyreadstat.read_sav(f.name,disable_datetime_conversion=True,row_limit=50000)
        return audit(d)


def measure(tag, h):
    if tag == 'ST063':
        return 1-h['distinct']/h['n']
    if tag == 'ST065':
        return 2*h['half_equal']/h['n']
    return h['adjacent']/(h['n']-1)


def compare(fetch):
    sets = json.loads(Path(__file__).with_name('comparators.json').read_text())
    for tag, rows in sets.items():
        if len({r[0] for r in rows}) != 50 or len({r[2] for r in rows}) != 50:
            raise ValueError('check comparator manifest')
        values = [measure(tag, fetch(*r)) for r in rows]
        print(tag, {n:max(values[:n]) for n in (10,25,50)})


if __name__ == '__main__':
    compare(inspect)
