"""Local XLSX numeric columns to the sheettrace executable. No worksheet code runs."""
import argparse, collections, hashlib, math, re, sys, zipfile
from pathlib import Path
from defusedxml import ElementTree as xml

def runs(path):
    identity=hashlib.sha256(path.read_bytes()).hexdigest()
    with zipfile.ZipFile(path) as z:
        if sum(f.file_size for f in z.infolist())>300_000_000:
            raise ValueError('workbook too large')
        for part in sorted(z.namelist()):
            match=re.fullmatch(r'xl/worksheets/sheet(\d+)\.xml',part)
            if not match:
                continue
            cols=collections.defaultdict(list)
            with z.open(part) as stream:
                for _,cell in xml.iterparse(stream,forbid_dtd=True):
                    tag=cell.tag.split('}')[-1]
                    if tag=='row':
                        cell.clear()
                    if tag!='c':
                        continue
                    ref=re.fullmatch(r'([A-Z]+)([1-9]\d*)',cell.get('r',''))
                    if ref and cell.get('t','n')=='n' and cell.find('{*}f') is None:
                        raw=cell.findtext('{*}v')
                        if raw and math.isfinite(value:=float(raw)):
                            cols[ref[1]].append((int(ref[2]),value))
                    cell.clear()
            for col,values in sorted(cols.items()):
                label=f'{identity}:{match[1]}:{col}'
                seq=[]
                first=0
                for row,value in values:
                    if row!=first+len(seq):
                        if len(seq)>=6:
                            yield label,first,*seq
                        first=row
                        seq=[]
                    seq.append(value)
                if len(seq)>=6:
                    yield label,first,*seq

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('files',nargs='+',type=Path)
    seen=set()
    for path in parser.parse_args().files:
        if path.stat().st_size>32_000_000:
            raise ValueError('input too large')
        digest=hashlib.sha256(path.read_bytes()).hexdigest()
        if digest in seen:
            continue
        seen.add(digest)
        print(digest,file=sys.stderr)
        for run in runs(path):
            print(*run,sep='\t')
