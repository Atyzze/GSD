import json,collections,os,sys
D="/home/claude/work/draw/"
def load(p): return {tuple(r["tag"]):r["o"] for r in map(json.loads,open(D+p)) if "error" not in r["o"]}
def alike(a,b): return a[0]==b[0] and (a[0]!="other" or abs(a[1]-b[1])<=0.1*max(a[1],b[1]))
E5=load("e5.jsonl");print({k:sum(1 for (n,i) in E5 if n==k) for k in(243,250,256,257,270,360)})
ids=[i for (n,i) in E5 if n==256]
def cmp(n,qa,qb): return round(100*sum(not alike(E5[256,i][f"empty:{qa}"],E5[n,i][f"empty:{qb}"]) for i in ids)/len(ids),1)
print("noise",[cmp(256,a,b) for a,b in((21,22),(22,23),(21,23))])
for n in(243,250,257,270,360): print(n,[cmp(n,q,q) for q in(21,22,23)])
for p in ("e1_1024_zero.jsonl","e1_1024_finite.jsonl"):
    R=load(p)
    for w in("kept","no_sparse_phase"):
        Q=[o for (k,i),o in R.items() if k==w]
        if Q:
            c=collections.Counter(v[0] for o in Q for v in o.values());t=sum(c.values());print(p,w,len(Q),{k:round(v/t,2) for k,v in c.items()},"some start neither",round(sum(any(v[0]=="other" for v in o.values()) for o in Q)/len(Q),2))
# which thrown zero-T laws end as something
sys.path.insert(0,os.getcwd()); sys.path.insert(0,D)
import exp as X
L=X.thrown("no_sparse_phase",200,True);R=load("e1_256_zero.jsonl");g=collections.defaultdict(lambda:[0,0])
for i,l in enumerate(L):
    o=R.get(("no_sparse_phase",i)); 
    if not o: continue
    ops={t["op"]:t["coeff"]["c0"] for t in l["terms"]}
    k="has |d-k|" if "degree_anchor_abs" in ops else "has a cost per edge" if ops.get("edge_count",0)>0 else "neither"
    g[k][0]+=1; g[k][1]+=any(v[0]=="other" for v in o.values())
print(dict(g))
deg=[(v[1],v[2]) for o in (R.get(("no_sparse_phase",i)) for i in range(200)) if o for v in o.values() if v[0]=="other"]
print("others: mean degree quartiles",[sorted(d for d,_ in deg)[int(len(deg)*q)] for q in(.1,.25,.5,.75,.9)],"giant>0.5",round(sum(b>0.5 for _,b in deg)/len(deg),2))
ks=[(d) for i in range(200) if (o:=R.get(("kept",i))) for v in o.values() if v[0]=="other" for d in [v[1]]];print("kept others quartiles",[sorted(ks)[int(len(ks)*q)] for q in(.1,.25,.5,.75,.9)])
