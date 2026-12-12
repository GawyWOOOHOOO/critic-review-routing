"""Rebuild every exchange using Python sets and gold excluded from ordering."""
from study import *
from itertools import product
from analyze import run
for file in ['freeze.sha256','artifacts.sha256']:
    for line in (P/file).read_text().splitlines():
        h,f=line.split();assert hashlib.sha256((P/f).read_bytes()).hexdigest()==h
raw=read('scores.json'); key=read('key.json'); R=read('results.json')
assert set(raw)==set(key) and len(raw)==970
for task,n in TASKS.items():
    ids=[i for i in raw if i.startswith(task+'|')]
    for a,b in product('SQG','ELP'):
        gaps={}; flags={}; bad=set()
        for i in ids:
            x,y=raw[i][a],raw[i][b]
            assert len(x)==len(y)==4 and all(math.isfinite(v) for v in x+y)
            gaps[i]=sorted(x)[-1]-sorted(x)[-2]
            flags[i]=not any(t==max(x) and s==max(y) for t,s in zip(x,y))
            if any(x[j]>=x[key[i]] for j in range(4) if j!=key[i]):bad.add(i)
        for budget in [.1,.2,.3]:
            k=int(n*budget)
            m=set(sorted(ids,key=lambda i:(gaps[i],digest(i)))[:k])
            c=set(sorted(ids,key=lambda i:(not flags[i],gaps[i],digest(i)))[:k])
            z=R[task+' '+a+b][str(budget)]
            assert (len((c-m)&bad),len((m-c)&bad),len(m-c),len(c&bad),len(m&bad))==(z['added'],z['displaced'],z['swaps'],z['critic'],z['margin'])
assert [(R[t+' SE']['0.2']['margin'],R[t+' SE']['0.2']['critic']) for t in TASKS]==[(49,60),(17,7)]
assert run()==(R,read('contrasts.json'))
print('Verified alignment artifact hashes, 54 matched queue exchanges, both historical anchors and 36 paired contrasts.')
