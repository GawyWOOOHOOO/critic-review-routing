"""Replay frozen adjacent-rank conditional null across four separately budgeted tasks."""
import hashlib,json,random
from pathlib import Path
from statistics import mean
data=list(json.loads(Path('replication-scores.json').read_text()).values())
def diff(r,tag):return r[tag][0]-r[tag][1]
def sortkey(r):
    tie=hashlib.sha256(f"{r['task']}|{r['id']}".encode()).digest()
    return abs(diff(r,'S')),tie
def describe(null,actual):
    s=sorted(null)
    return dict(null_mean=mean(s),null95=[s[124],s[4874]],upper_tail=(1+sum(v>=actual for v in s))/5001)
result={}
for tag in 'EP':
    rng=random.Random(6321); pooled=[0]*5000; reports={}
    for task in sorted({r['task'] for r in data}):
        rows=sorted([r for r in data if r['task']==task],key=sortkey)
        flags=[diff(r,'S')*diff(r,tag)<0 for r in rows]
        err=[diff(r,'S')<=0 for r in rows]
        k=len(rows)//5;conf=sum(err[:k])
        def gain(flags):
            ranked=sorted(range(len(rows)),key=lambda i:not flags[i])
            return sum(err[i] for i in ranked[:k])-conf
        actual=gain(flags);null=[]
        for j in range(5000):
            f=flags.copy()
            for i in range(0,len(f)-1,2):
                if rng.getrandbits(1):f[i],f[i+1]=f[i+1],f[i]
            v=gain(f); null.append(v);pooled[j]+=v
        reports[task]=dict(n=len(rows),errors=sum(err),slots=k,confidence=conf,headroom=min(k,sum(err))-conf,gain=actual,**describe(null,actual))
    obs=sum(r['gain'] for r in reports.values())
    result[tag]=dict(tasks=reports,pooled_gain=obs,positive_tasks=sum(r['gain']>0 for r in reports.values()),**describe(pooled,obs))
print(json.dumps(result,sort_keys=True,indent=2))
