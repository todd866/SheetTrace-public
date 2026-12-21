"""Run local scanning with a private trace and an aggregate-only public candidate."""
import argparse, collections, hashlib, json, subprocess, tempfile
from pathlib import Path
from scan import runs

def summarize(lines):
    counts=collections.Counter(same_sheet=0,cross_sheet=0,cross_file=0)
    summary=None
    for line in lines:
        if summary is not None:
            raise ValueError('Unexpected data after summary')
        tag,a,b=line.strip().split('\t')
        if tag=='summary':
            summary=int(a),int(b)
        elif tag=='local_candidate':
            x,y=a.split(':'),b.split(':')
            if len(x)!=4 or len(y)!=4:
                raise ValueError('Invalid coordinates')
            counts['cross_file' if x[0]!=y[0] else 'cross_sheet' if x[1]!=y[1] else 'same_sheet']+=1
        else:
            raise ValueError('Unexpected stage')
    if summary is None or summary[0]-summary[1]!=sum(counts.values()):
        raise ValueError('Missing or inconsistent summary')
    return dict(counts,windows=summary[0],distinct=summary[1])

def audit(paths,folder):
    folder.mkdir(mode=0o700,parents=True,exist_ok=False)
    exe=Path(__file__).resolve().parent/'target/debug/sheettrace'
    seen=set()
    with tempfile.TemporaryFile(mode='w+t') as data:
        for path in paths:
            if path.stat().st_size>32_000_000:
                raise ValueError('input too large')
            sha=hashlib.sha256(path.read_bytes()).hexdigest()
            if sha in seen:
                continue
            seen.add(sha)
            for row in runs(path):
                print(*row,sep='\t',file=data)
        data.seek(0)
        with (folder/'trace.tsv').open('x+') as out:
            subprocess.run([exe],stdin=data,stdout=out,check=True)
            out.seek(0)
            counts=summarize(out)
    (folder/'input-hashes.txt').write_text(''.join(h+'\n' for h in sorted(seen)))
    result=dict(counts,files=len(seen),schema=1)
    (folder/'counts.json').write_text(json.dumps(result,sort_keys=True)+'\n')
    return result

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('out',type=Path)
    parser.add_argument('files',type=Path,nargs='+')
    args=parser.parse_args()
    print(json.dumps(audit(args.files,args.out),sort_keys=True))
