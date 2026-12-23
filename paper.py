import sys,os,json,random,collections,math
sys.path.insert(0,os.getcwd())
from tools import known_runs as T
from graph_scale_dynamics.services.proposer import blind as B
from graph_scale_dynamics.research import degree_prediction as P
S=T.campaign();g=S["search_policy"]["grid"]
rng=random.Random(777001);led=[];ok=[]
while len(ok)<6000: ok.append(B.blind_law(rng,S["operator_whitelist"],g,complexity_budget=7,ledger=led))
def z(l): return bool(l["dynamics"].get("zero_temperature"))
def word(l,n):
    p=P.predicted_mean_degree(l,n,32.0)
    return None if p is None else "cap" if p["too_dense"] else "empty" if p["mean_degree"]<0.05 else "between"
rows=[("kept",l) for l in ok]+[(c.split(":")[1],l) for c,l in led]
for zero in(True,False):
    for why in("kept","no_sparse_phase","unbounded_below","over_budget"):
        L=[l for w,l in rows if w==why and z(l)==zero and P.law_kind(l)==P.KIND_DEGREES][:700 if not zero else 5000]
        if not L: continue
        out={}
        for n in(64,4096,65536): 
            c=collections.Counter(word(l,n) for l in L);out[n]={k:round(v/len(L),3) for k,v in c.items()}
        print("zero" if zero else "finite",why,len(L),"degree-only laws",out,flush=True)
