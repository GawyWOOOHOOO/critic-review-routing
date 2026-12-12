"""Acquire immutable model scores. Pass a directory for the raw cache."""
from pathlib import Path
import hashlib,json,math,sys,subprocess
import pyarrow.parquet as pq
cache=Path(sys.argv[1]);cache.mkdir(exist_ok=True,parents=True)
def get(file,url):
    path=cache/file
    if not path.exists(): subprocess.run(['curl','-fsSL','--retry','2',url,'-o',str(path)],check=True)
    sources[file]={'url':url,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
    assert sources[file]==pinned[file],file
    return path
pinned=json.loads(Path('sources.json').read_text())
sources={}
templates={
    'S':('<|start_header_id|>system<|end_header_id|>\n\nCutting Knowledge Date: December 2023\nToday Date: 26 Jul 2024\n\n<|eot_id|><|start_header_id|>user<|end_header_id|>\n\n','<|eot_id|><|start_header_id|>assistant<|end_header_id|>\n\n','<|eot_id|>'),
    'E':('[INST] ','[/INST]','</s>'),
    'P':('<|prompter|>','<|endoftext|><|assistant|>','<|endoftext|>'),
}
def exact_pair(text,tag,prompt,answer):
    prefix,boundary,suffix=templates[tag]
    assert text.startswith(prefix) and text.endswith(suffix)
    p,sep,a=text[len(prefix):-len(suffix)].partition(boundary)
    return bool(sep) and p.strip()==prompt.strip() and a.strip()==answer.strip()
mismatches={}
tasks={'math-prm','hep-python','llmbar-natural'}
base='https://huggingface.co/datasets/allenai/'
canonical=get('canon.parquet',base+'reward-bench/resolve/168d848cdbbea9764fae4a544dc9ca1e6cca4931/data/filtered-00000-of-00001.parquet')
replication=len(sys.argv)>2 and sys.argv[2]=='replication'
if replication: tasks={'llmbar-adver-'+v for v in ['neighbor','GPTInst','GPTOut','manual']}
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
            if not exact_pair(d['text_'+side][j],tag,r['prompt'],r[side]):
                mismatch=(tag,i[0],side);mismatches[mismatch]=mismatches.get(mismatch,0)+1
        a,b=(scalar(d['scores_'+s][j]) for s in ['chosen','rejected'])
        assert a==b or int(a>b)==d['results'][j]
        out[str(i)][tag]=[a,b]
assert all(len(r)==5 for r in out.values())
if replication:
    assert not mismatches,mismatches
    assert len(out)==319
    Path('replication-scores.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
else:
    assert mismatches=={(tag,'math-prm','rejected'):337 for tag in 'EP'}
    out={k:r for k,r in out.items() if r['task']!='math-prm'}
    assert len(out)==264
    Path('scores.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
