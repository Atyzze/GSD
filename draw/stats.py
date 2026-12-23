import sys,os,json,random,collections
sys.path.insert(0,os.getcwd())
from tools import known_runs as T
from graph_scale_dynamics.services.proposer import blind as B
from graph_scale_dynamics.dsl import dsl
S=T.campaign(); g=S["search_policy"]["grid"]
print("whitelist",S["operator_whitelist"]); print("grid",json.dumps(g)); print("budget",S["complexity_budget"],"cap",S.get("mean_degree_cap") or (S.get("engine") or {}).get("policy",{}).get("mean_degree_cap"))
print("LOCAL_MOVES",dsl.LOCAL_MOVES,"known ops",list(dsl.OPERATORS)); print({k:S.get(k) for k in S if "gate" in k or "screen" in k})
print("policy keys",{k:v for k,v in S["search_policy"].items() if k!="grid"})
rng=random.Random(1);led=[];ok=[]
while len(ok)<20000: ok.append(B.blind_law(rng,S["operator_whitelist"],g,complexity_budget=S["complexity_budget"],ledger=led))
c=collections.Counter(x[0] for x in led); n=len(led)+len(ok)
print("drawn",n,"kept",round(len(ok)/n,3),{k:round(v/n,3) for k,v in c.items()})
print("terms per kept law",{k:round(v/len(ok),3) for k,v in sorted(collections.Counter(len(l["terms"]) for l in ok).items())})
ops=collections.Counter(t["op"] for l in ok for t in l["terms"]); allo=collections.Counter(t["op"] for l in ok for t in l["terms"]);tot=sum(ops.values())
raw=collections.Counter(t["op"] for l in ok+[x[1] for x in led] for t in l["terms"]);rt=sum(raw.values())
for o in raw: print(f"  {o:26} drawn {raw[o]/rt:.3f} kept {ops[o]/tot:.3f}")
json.dump({"rejected":[(k,l) for k,l in led[:60000]]},open("/home/claude/work/draw/rejected.json","w"))
