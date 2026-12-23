import sys,os,json,random,collections,math,copy
sys.path.insert(0,os.getcwd());sys.path.insert(0,"/home/claude/work/draw")
import numpy as np
import exp as X
from graph_scale_dynamics.research import degree_prediction as P
from graph_scale_dynamics.services.proposer import blind as B
from concurrent.futures import ProcessPoolExecutor
G,OPS=X.G,[o for o in X.OPS if o in P.DEGREE_OPS]
def shape(l,n,cap=32):
    e=P.node_energy(l,np.arange(0,cap+2),n)
    if l["dynamics"].get("zero_temperature"):
        g=np.diff(e[:cap+1]); return bool(np.all(np.diff(g)>=-1e-9*np.abs(e).max())),e
    return None,e
def draw(seed,count,zero):
    rng=random.Random(seed);out=[]
    old=B._POSITIVE_ONLY_OPS; B._POSITIVE_ONLY_OPS=frozenset()
    try:
        while len(out)<count:
            n=rng.choice(G["term_counts"]);terms=[B._draw_term(rng,rng.choice(OPS),dict(B.DEFAULT_GRID,**G)) for _ in range(n)]
            l={"dsl_version":1,"init":"empty","terms":terms,"dynamics":{"kind":"equilibrium","beta":float(B.draw_value(rng,G["betas"])),"move_mix":{"add":.35,"delete":.35,"swap":.3},"sweeps":30}}
            if len({(t["op"],json.dumps(t["params"])) for t in terms})<len(terms): continue
            if zero: l["dynamics"]["zero_temperature"]=True
            if B._past_coefficient_bound(terms): continue
            l["dynamics"]["sweeps"]=B._sweeps(l)
            try: out.append((X.dsl.normalize(l),B.validity_problem(l,complexity_budget=7,sampler=B.SAMPLER_631)))
            except Exception as e: pass
    finally: B._POSITIVE_ONLY_OPS=old
    return out
def one(a):
    l,why,n=a; p=P.predicted_mean_degree(l,n,32.0); conv,_=shape(l,n)
    r={s:X.run(l,n,21,s,480)[:2] for s in("empty","square")}
    return {"why":why,"p":p["mean_degree"],"dense":p["too_dense"],"convex":conv,"r":r,"terms":[(t["op"],t["params"].get("k"),t["coeff"]["c0"]) for t in l["terms"]],"beta":l["dynamics"].get("beta"),"zero":bool(l["dynamics"].get("zero_temperature"))}
if __name__=="__main__":
    n=1024;jobs=[(l,w,n) for z in(True,False) for l,w in draw(31+z,150,z)]
    with ProcessPoolExecutor(2) as p: R=list(p.map(one,jobs,chunksize=2))
    json.dump(R,open("/home/claude/work/hunt/known.json","w"))
