import sys,os,json,random,collections,copy,time
sys.path.insert(0,os.getcwd())
if os.environ.get("RR"): sys.path.insert(0,"/home/claude/work/rr/site")
from tools import known_runs as T
from graph_scale_dynamics.services.proposer import blind as B
from graph_scale_dynamics.dsl import dsl
from graph_scale_dynamics.scaleflow import engine_door
from concurrent.futures import ProcessPoolExecutor
S=T.campaign();G=S["search_policy"]["grid"];OPS=S["operator_whitelist"]
STARTS=("empty","given","square","triangular","cubic","bcc","fcc","tesseract")
def run(law,n,seed,start,sweeps):
    sim=engine_door.simulate_of("rust");fp=dsl.fingerprint(law)
    e=sim(law,n,seed,**dict(({'given_start':None,'more_given':[],'only':'empty'} if start=='empty' else T.start_of(n,seed,start,fp)),target_sweeps=sweeps,identity_fingerprint=fp,mean_degree_cap=32.0,record_points=8))
    c=e["sampling_checkpoint"]["chains"][0];m=len(c["edge_list"]);why=e["termination"]["reason"]
    d=[0]*n;p=list(range(n))
    def f(x):
        while p[x]!=x: p[x]=p[p[x]];x=p[x]
        return x
    for u,v in c["edge_list"]: d[u]+=1;d[v]+=1;p[f(u)]=f(v)
    g=max(collections.Counter(f(x) for x in range(n)).values())/n
    return ("empty" if m==0 else "cap" if why!="completed" else "other",round(2*m/n,3),round(g,3))
def job(a):
    law,n,seeds,starts,sweeps,tag=a
    try: return tag,{f"{s}:{q}":run(law,n,q,s,sweeps) for s in starts for q in seeds}
    except Exception as x: return tag,{"error":repr(x)[:200]}
def go(jobs,path):
    t=time.time()
    with ProcessPoolExecutor(2) as p,open(path,"w") as f:
        for tag,o in p.map(job,jobs,chunksize=2): f.write(json.dumps({"tag":tag,"o":o})+"\n")
    print(path.split("/")[-1],len(jobs),"jobs",round(time.time()-t),"s",flush=True)
def kept(seed,count,zero):
    rng=random.Random(seed);out=[]
    while len(out)<count:
        l=dsl.normalize(B.blind_law(rng,OPS,G,complexity_budget=S["complexity_budget"]))
        if bool(l["dynamics"].get("zero_temperature"))==zero: out.append(l)
    return out
def thrown(why,count,zero):
    R=json.load(open("/home/claude/work/draw/rejected.json"))["rejected"];out=[]
    for k,l in R:
        if k=="invalid:"+why and bool(l["dynamics"].get("zero_temperature"))==zero:
            l["dynamics"]["sweeps"]=B._sweeps(l); out.append(dsl.normalize(l))
            if len(out)==count: break
    return out
if __name__=="__main__":
    D="/home/claude/work/draw/"
    what=sys.argv[1]
    if what=="e1":
        for n,sw in ((64,480),(256,240)):
            for z in (True,False):
                go([(l,n,(21,),STARTS,sw,["kept",i]) for i,l in enumerate(kept(9,200,z))]+[(l,n,(21,),STARTS,sw,["no_sparse_phase",i]) for i,l in enumerate(thrown("no_sparse_phase",200,z))],D+f"e1_{n}_{'zero' if z else 'finite'}.jsonl")
    if what=="e1b":
        go([(l,1024,(21,),("empty","given","square","cubic"),120,["no_sparse_phase",i]) for i,l in enumerate(thrown("no_sparse_phase",100,True))]+[(l,1024,(21,),("empty","given","square","cubic"),120,["kept",i]) for i,l in enumerate(kept(9,100,True))],D+"e1_1024_zero.jsonl")
        go([(l,1024,(21,),("empty","square"),240,["no_sparse_phase",i]) for i,l in enumerate(thrown("no_sparse_phase",60,False))],D+"e1_1024_finite.jsonl")
    if what=="e2":
        jobs=[]
        for i,l in enumerate(kept(10,300,True)):
            sw=l["dynamics"]["move_mix"]["swap"]
            for a in (0.5,0.1,0.9):
                x=copy.deepcopy(l);x["dynamics"]["move_mix"]={"add":(1-sw)*a,"delete":(1-sw)*(1-a),"swap":sw}
                jobs.append((x,64,(21,22) if a==0.5 else (21,),STARTS,480,[a,i]))
        go(jobs,D+"e2.jsonl")
    if what=="e3":
        go([(l,64,(21,22),STARTS,480,["neutral "+os.environ["GSD_NEUTRAL"],i]) for i,l in enumerate(kept(10,300,True))],D+f"e3_{os.environ['GSD_NEUTRAL']}.jsonl")
    if what=="e5":
        go([(l,n,(21,22,23),("empty",),240,[n,i]) for i,l in enumerate(kept(11,300,True)) for n in (243,250,256,257,270,360)],D+"e5.jsonl")
    if what=="e1c":
        PAIR=(("no_sparse_phase",thrown("no_sparse_phase",100,True)),("kept",kept(9,100,True)))
        go([(l,4096,(21,),("empty","square","cubic"),120,[k,i]) for i in range(100) for k,L in PAIR for l in (L[i],)],D+"e1_4096_zero.jsonl")
        go([(l,4096,(21,),("empty","square"),240,["no_sparse_phase",i]) for i,l in enumerate(thrown("no_sparse_phase",60,False))],D+"e1_4096_finite.jsonl")
