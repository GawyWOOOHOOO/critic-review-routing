from study import *
import itertools
import numpy as np
def tops(x):return {j for j,y in enumerate(x) if y==max(x)}
def interval(d):
    vals,count=np.unique(d,return_counts=True)
    sims=np.random.default_rng(419).multinomial(len(d),count/len(d),size=5000)@vals
    return [float(x) for x in np.percentile(sims,[2.5,97.5])]
def run():
    data=read('scores.json'); gold=read('key.json')
    results={}; contrasts={}
    for t,n in TASKS.items():
        ids=sorted(i for i in data if i.startswith(t+'|'))
        assert len(ids)==n and set(data)==set(gold)
        contributions={}
        for a,b in itertools.product('SQG','ELP'):
            pair=a+b
            base=[data[i][a] for i in ids]; critic=[data[i][b] for i in ids]
            u=list(map(tops,base)); v=list(map(tops,critic))
            errors=np.array([u[j]!={gold[i]} for j,i in enumerate(ids)])
            correct=np.array([v[j]=={gold[i]} for j,i in enumerate(ids)])
            dissent=np.array([p.isdisjoint(q) for p,q in zip(u,v)])
            margin=[max(x)-sorted(x)[-2] for x in base]
            order=sorted(range(n),key=lambda j:(margin[j],digest(ids[j])))
            critic_order=sorted(order,key=lambda j:not dissent[j])
            r=dict(base_errors=int(sum(errors)),critic_correct=int(sum(correct)),correct_on_base_error=int(sum(correct&errors)),
                   same_wrong=sum(len(p)==1 and p==q and bool(errors[j]) for j,(p,q) in enumerate(zip(u,v))),
                   base_ties=sum(len(p)>1 for p in u),critic_ties=sum(len(q)>1 for q in v))
            for budget in [.1,.2,.3]:
                k=int(n*budget); m=np.zeros(n,bool); c=m.copy()
                m[order[:k]]=True;c[critic_order[:k]]=True
                added=int(sum(c&~m&errors)); lost=int(sum(m&~c&errors))
                d=(c.astype(int)-m.astype(int))*errors
                rec=dict(k=k,margin=int(sum(m&errors)),critic=int(sum(c&errors)),swaps=int(sum(c&~m)),
                         added=added,displaced=lost,gain=int(sum(d)),headroom=min(k,r['base_errors'])-int(sum(m&errors)),interval=interval(d))
                if budget==.2:
                    contributions[pair]=d
                    r['strata']={band:{'dissent_errors':int(sum(mask&dissent&errors)), 'errors':int(sum(mask&errors)),
                                    'dissent_correct':int(sum(mask&dissent&~errors)), 'correct':int(sum(mask&~errors))}
                                 for band,mask in [('low',m),('higher',~m)]}
                r[str(budget)]=rec
            results[t+' '+pair]=r
        for p,q in itertools.combinations(contributions,2):
            if p[0]==q[0] or p[1]==q[1]:
                d=contributions[p]-contributions[q]
                contrasts[t+' '+p+' minus '+q]=dict(delta=int(sum(d)),interval=interval(d))
    return results,contrasts
if __name__=='__main__':
    r,c=run();save('results.json',r);save('contrasts.json',c)
