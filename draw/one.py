import sys,os
sys.path.insert(0,os.getcwd());sys.path.insert(0,"/home/claude/work/draw")
import exp as X
from graph_scale_dynamics.services.proposer import blind as B
def law(op,k,c,z=True): return X.dsl.normalize({"dsl_version":1,"init":"empty","terms":[{"op":op,"params":{"k":k},"coeff":{"c0":c,"scale":"one"}}],"dynamics":{"kind":"equilibrium","beta":1.0,"sweeps":30,"move_mix":{"add":.35,"delete":.35,"swap":.3},**({"zero_temperature":True} if z else {})}})
for op in("degree_anchor_abs","degree_anchor"):
    for z in(True,False):
        l=law(op,6,1.0,z); print(op,"zero" if z else "finite",B.validity_problem(l,complexity_budget=7,sampler=B.SAMPLER_631),{n:X.run(l,n,21,"empty",120) for n in(256,1024,4096)})
