import sys,os,json
sys.path.insert(0,os.getcwd())
from tools import rule_check as R, known_runs as T
C=json.load(open("graph_scale_dynamics/resources/readings/rule_check_criterion.json"))["cells"]
from concurrent.futures import ProcessPoolExecutor
def one(a):
    i,j=a;cell=C[i];law=R.laws_of(cell)[j];x=json.load(open(f"/home/claude/work/hunt/rows/{i:02d}.json"))[j];n=cell["n"];out=[]
    for s,ok in x["right"].items():
        if ok: continue
        e=T.ended_as_the_fleet_ends(R.bare(law),n,21,s,R.fingerprint(R.bare(law)))
        out.append((s,x["ends"][s]["degree"],"longer",R.run(law,n,s,cell["sweeps"]*20)["degree"],"fleet stops at",e["sweeps"],e["reason"],R.run(law,n,s,e["sweeps"])["degree"]))
    return x["told"]["degree"],x["law"]["terms"],out
jobs=[(i,j) for i in range(4) for j,x in enumerate(json.load(open(f"/home/claude/work/hunt/rows/{i:02d}.json"))) if x["judged"] and not all(x["right"].values())]
with ProcessPoolExecutor(2) as p:
    for r in p.map(one,jobs): print(r[0],[t[0] for t in r[1]],r[2],flush=True)
