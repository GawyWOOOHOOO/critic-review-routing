"""Pinned public scores. Text fields never logged or persisted."""
from study import *
import subprocess
from concurrent.futures import ThreadPoolExecutor
REV='b19c7033e964187d12e74a43a07f2d727a3d37e5'
CANON='https://huggingface.co/datasets/allenai/reward-bench-2/resolve/7ff08853b0d5686e79b13fda8677024f566a104a/data/test-00000-of-00001.parquet'
def canonical():
    import io
    import pyarrow.parquet as pq
    raw=subprocess.check_output(['curl','-fsSL',CANON])
    rows=pq.read_table(io.BytesIO(raw),columns=['subset','id','chosen','rejected']).to_pylist()
    out={}
    for r in rows:
        if r['subset'] in TASKS:
            out.setdefault((r['subset'],str(r['id'])),[]).append(r['chosen']+r['rejected'])
    return out,dict(url=CANON,sha256=hashlib.sha256(raw).hexdigest())
def fetch(model,canon):
    url=f'https://huggingface.co/datasets/allenai/reward-bench-2-results/resolve/{REV}/eval-set-scores/{model}.json'
    raw=subprocess.check_output(["curl","-fsSL","--retry","2","--max-time","120",url])
    data=json.loads(raw)
    from collections import Counter
    counts=Counter(zip(data["subset"],data["id"]))
    bytask={t:[opt for (subset,_),opts in canon.items() if subset==t for opt in opts] for t in TASKS}
    out={}
    for t,i,s,n,grade,rendered in zip(*(data[c] for c in ['subset','id','scores','num_correct','results','text']),strict=True):
        if t not in TASKS: continue
        key=t+'|'+str(i)
        options=bytask[t]
        matches=[opt for opt in options if all(v.strip() in txt for v,txt in zip(opt,rendered,strict=True))]
        assert len(matches)==1,(model,key,len(options),len(matches),[len(txt) for txt in rendered])
        if counts[t,i]>1: key+='|'+digest(json.dumps(matches[0],ensure_ascii=False))
        assert key not in out and n==1 and len(s)==4
        vals=[float(v[0] if isinstance(v,list) and len(v)==1 else v) for v in s]
        assert all(math.isfinite(v) for v in vals)
        if vals[0]!=max(vals[1:]): assert bool(grade)==(vals[0]>max(vals[1:]))
        out[key]=(vals,digest(json.dumps(matches[0],ensure_ascii=False)))
    return out,dict(url=url,sha256=hashlib.sha256(raw).hexdigest())
def main():
    canon,pc=canonical()
    features={}; labels={}; sources={'canonical':pc}; identity={}
    for tag,model in MODELS.items():
        rows,sources[tag]=fetch(model,canon)
        for task,n in TASKS.items():
            assert len({h for k,(_,h) in rows.items() if k.startswith(task+'|')})==n
        if not identity: identity={k:h for k,(_,h) in rows.items()}
        assert {k:h for k,(_,h) in rows.items()}==identity
        for k,(vals,_) in rows.items():
            ix=sorted(range(4),key=lambda j:digest('perm|'+k+'|'+str(j)))
            features.setdefault(k,{})[tag]=[vals[j] for j in ix]
            labels[k]=ix.index(0)
    save('scores.json',features);save('key.json',labels);save('sources.json',sources)
if __name__=='__main__': main()
