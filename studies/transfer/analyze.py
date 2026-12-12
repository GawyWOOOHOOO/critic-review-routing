import json, hashlib, random, statistics
from pathlib import Path
def sha(x):return hashlib.sha256(x.encode()).hexdigest()
def key(r):return r['task']+'|'+str(r['id'])
def diff(r,tag):return r[tag][0]-r[tag][1]
def ordered(rows):return sorted(rows,key=lambda r:(abs(diff(r,'S')),sha(key(r))))
def cellmap(rows):
    groups={}
    for i,r in enumerate(ordered(rows)):
        groups.setdefault((10*i//len(rows),diff(r,'S')<=0),[]).append(r)
    return groups
def evaluate(rows,tag):
    rows=ordered(rows);n=len(rows);k=n//5
    err=[diff(r,'S')<=0 for r in rows]
    flags=[diff(r,'S')*diff(r,tag)<0 for r in rows]
    def capture(f):return sum(err[i] for i in sorted(range(n),key=lambda i:not f[i])[:k])
    conf=sum(err[:k]); obs=capture(flags)-conf
    buckets=[[i for i in range(n) if 10*i//n==b] for b in range(10)]
    rng=random.Random(812); null=[]
    for _ in range(5000):
        f=flags.copy()
        for ix in buckets:
            v=[flags[i] for i in ix];rng.shuffle(v)
            for i,x in zip(ix,v):f[i]=x
        null.append(capture(f)-conf)
    null.sort()
    return dict(n=n,slots=k,errors=sum(err),confidence=conf,headroom=min(k,sum(err))-conf,critic_capture=obs+conf,gain=obs,null_mean=statistics.mean(null),null95=[null[124],null[4874]],upper_tail=(1+sum(x>=obs for x in null))/5001,dissents=sum(flags),match_cells={str(c):len(g) for c,g in cellmap(rows).items()})
data=json.loads(Path('scores.json').read_text()).values()
full={t:[r for r in data if r['task']==t] for t in sorted({r['task'] for r in data})}
cells={t:cellmap(rs) for t,rs in full.items()}
matched={t:[] for t in full}
for c in set.intersection(*(set(g) for g in cells.values())):
    size=min(len(g[c]) for g in cells.values())
    for t,g in cells.items():matched[t].extend(sorted(g[c],key=lambda r:sha('match|'+key(r)))[:size])
results={p:{t:{tag:evaluate(rows,tag) for tag in 'EP'} for t,rows in groups.items()} for p,groups in [('full',full),('matched',matched)]}
print(json.dumps(results,indent=2,sort_keys=True))
