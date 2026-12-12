import hashlib,json,math
from pathlib import Path
P=Path(__file__).resolve().parent
TASKS={'Factuality':475,'Focus':495}
MODELS={'S':'Skywork/Skywork-Reward-Llama-3.1-8B','Q':'CIR-AMS/BTRM_Qwen2_7b_0613','G':'Ray2333/GRM-gemma2-2B-rewardmodel-ft','E':'openbmb/Eurus-RM-7b','L':'Skywork/Skywork-Reward-Llama-3.1-8B-v0.2','P':'OpenAssistant/oasst-rm-2-pythia-6.9b-epoch-1'}
def digest(s):return hashlib.sha256(s.encode()).hexdigest()
def save(f,x):(P/f).write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def read(f):return json.loads((P/f).read_text())
