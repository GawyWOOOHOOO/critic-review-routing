"""Acquire immutable model scores. Pass a directory for the raw cache."""
from pathlib import Path
import hashlib,json,math,sys,subprocess
import pyarrow.parquet as pq
cache=Path(sys.argv[1]);cache.mkdir(exist_ok=True,parents=True)
def get(file,url):
    path=cache/file
    if not path.exists(): subprocess.run(['curl','-fsSL','--retry','2',url,'-o',str(path)],check=True)
    sources[file]={'url':url,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
    return path
sources={}
mismatches={}
tasks={'math-prm','hep-python','llmbar-natural'}
base='https://huggingface.co/datasets/allenai/'
canonical=get('canon.parquet',base+'reward-bench/resolve/168d848cdbbea9764fae4a544dc9ca1e6cca4931/data/filtered-00000-of-00001.parquet')
rows={(r['subset'],r['id']):r for r in pq.read_table(canonical).to_pylist() if r['subset'] in tasks}
out={str(i):{'task':r['subset'],'id':i[1]} for i,r in rows.items()}
def scalar(x):
    if isinstance(x,list): assert len(x)==1; x=x[0]
    assert math.isfinite(x)
    return x
for tag,m in zip('SEP',['Skywork/Skywork-Reward-Llama-3.1-8B','openbmb/Eurus-RM-7b','OpenAssistant/oasst-rm-2-pythia-6.9b-epoch-1']):
    d=json.loads(get(m.split('/')[1]+'.json',base+'reward-bench-results/resolve/96302cc604e4f257dc526272c803c4eff27e3469/eval-set-scores/'+m+'.json').read_bytes())
    for j,item in enumerate(d['id']):
        i=(d['subset'][j],item)
        if i not in rows:continue
        r=rows[i]; assert r['subset']==d['subset'][j] and tag not in out[str(i)]
        for side in ['chosen','rejected']:
            if r[side].strip() not in d['text_'+side][j]:
                mismatch=(tag,i[0],side);mismatches[mismatch]=mismatches.get(mismatch,0)+1
        a,b=(scalar(d['scores_'+s][j]) for s in ['chosen','rejected'])
        assert a==b or int(a>b)==d['results'][j]
        out[str(i)][tag]=[a,b]
assert all(len(r)==5 for r in out.values())
assert mismatches=={(tag,'math-prm','rejected'):337 for tag in 'EP'}
out={k:r for k,r in out.items() if r['task']!='math-prm'}
assert len(out)==264
for name,obj in [('scores',out),('sources',sources)]: Path(name+'.json').write_text(json.dumps(obj,sort_keys=True,indent=2)+'\n')
