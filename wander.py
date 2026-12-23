import sys,os
sys.path.insert(0,os.getcwd())
from tools import rule_check as R, known_runs as T
from graph_scale_dynamics.dsl.dsl import normalize,fingerprint
def law(terms,loc=0.0,mix=(.35,.35,.3)): return normalize({"dsl_version":1,"init":"empty","terms":[{"op":o,"params":{} if k is None else {"k":k},"coeff":{"c0":c,"scale":"one"}} for o,k,c in terms],"dynamics":{"kind":"equilibrium","beta":1.0,"sweeps":30,"zero_temperature":True,"move_mix":dict(zip(("add","delete","swap"),mix)),**({"locality":loc} if loc else {})}})
for name,l in {"wedges alone":law([("wedge_count",None,1.0)]),"wedges, local moves":law([("wedge_count",None,.18)],.91,(.08,.08,.84)),"triangles alone":law([("triangle_count",None,1.0)]),"squares alone":law([("square_count",None,1.0)]),"rewards triangles":law([("degree_anchor",4,1.0),("triangle_count",None,-1.0)])}.items():
    for n in(256,1024):
        e=T.ended_as_the_fleet_ends(l,n,21,"empty",fingerprint(l)); print(name,n,"fleet ends it after",e["sweeps"],"sweeps:",e["reason"],{sw:R.run(l,n,"empty",sw)["degree"] for sw in(60,240,960,3840,15360)})
