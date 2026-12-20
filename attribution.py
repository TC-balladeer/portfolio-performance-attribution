"""Multi-period currency allocation attribution with exact geometric reconciliation."""
import csv
from collections import defaultdict
from datetime import date
import numpy as np

ASSETS=("EUR","GBP","JPY")
BENCHMARK="Equal weight"

def read_fx(path):
    dates,values=[],[]
    with open(path,newline="",encoding="utf-8-sig") as file:
        for record in csv.DictReader(file):
            if not all(record[k] for k in ("DEXUSEU","DEXUSUK","DEXJPUS")): continue
            d=date.fromisoformat(record["date"])
            vals=np.array([float(record[k]) for k in ("DEXUSEU","DEXUSUK","DEXJPUS")])
            if not np.all(np.isfinite(vals)) or np.any(vals<=0) or (dates and d<=dates[-1]):
                raise ValueError("Invalid FX observation")
            dates.append(d); values.append([vals[0],vals[1],1/vals[2]])
    rates=np.array(values); delta=rates[1:]/rates[:-1]-1
    return [(d.isoformat(),r) for d,r in zip(dates[1:],delta) if d.year==2025]

def read_targets(path):
    data=defaultdict(dict)
    with open(path,newline="",encoding="utf-8-sig") as file:
        for row in csv.DictReader(file):
            d,n=row["date"],row["model"]
            w=np.array([float(row[k]) for k in ASSETS])
            if n in data[d] or np.any(w<0) or not np.isclose(w.sum(),1):
                raise ValueError("Invalid target weight")
            data[d][n]=w
    return data

def carino_coeff(rp,rb):
    rp,rb=np.asarray(rp,dtype=float),np.asarray(rb,dtype=float)
    if np.any(rp<=-1) or np.any(rb<=-1): raise ValueError("Return must exceed -100%")
    return np.divide(np.log1p(rp)-np.log1p(rb),rp-rb,out=np.array(1/(1+rb)),where=np.abs(rp-rb)>1e-12)

def link(rp,rb,contributions):
    rp,rb=np.asarray(rp),np.asarray(rb)
    contrib=np.asarray(contributions,dtype=float)
    if not np.allclose(contrib.sum(1),rp-rb,atol=1e-12): raise ValueError("Daily attribution does not reconcile")
    totalp=np.prod(1+rp)-1; totalb=np.prod(1+rb)-1
    k=carino_coeff(rp,rb); K=carino_coeff(totalp,totalb)
    return (contrib*k[:,None]).sum(0)/K

def attribution(data,targets,cost_bps=5.):
    if cost_bps<0: raise ValueError("Negative trading cost")
    holdings={}
    daily=[]
    values={}
    model_names=set(next(iter(targets.values())))
    if BENCHMARK not in model_names: raise ValueError("No benchmark")
    if not set(targets)<=set(d for d,_ in data): raise ValueError("Targets outside return observations")
    for d,returns in data:
        if d in targets and set(targets[d])!=model_names: raise ValueError("Incomplete rebalance")
        if not holdings and d not in targets: raise ValueError("Missing initial weights")
        day={}
        for name in sorted(model_names):
            if name not in holdings:
                holdings[name]=targets[d][name].copy(); values[name]=1.
            target=targets[d][name].copy() if d in targets else holdings[name].copy()
            turnover=np.abs(target-holdings[name]).sum()/2
            fee=turnover*cost_bps/10000
            gross=1+target@returns; net=(1-fee)*gross-1
            cost_effect=-fee*gross
            day[name]=(target,net,gross-1,cost_effect)
            holdings[name]=target*(1+returns)/gross; values[name]*=1+net
        bw,br,bg,bc=day[BENCHMARK]
        for name in sorted(model_names-{BENCHMARK}):
            w,pr,pg,pc=day[name]
            allocation=(w-bw)*(returns-bg)
            effects=np.r_[allocation,pc-bc]
            if not np.isclose(effects.sum(),pr-br,atol=1e-12):
                raise RuntimeError("Attribution residual")
            daily.append((d,name,pr,br,values[name],values[BENCHMARK],*effects))
    return daily

def aggregate(rows):
    results=[]
    for name in sorted(set(r[1] for r in rows)):
        arr=np.array([r[2:] for r in rows if r[1]==name])
        rp,rb=arr[:,0],arr[:,1]
        effect=link(rp,rb,arr[:,4:])
        p=arr[-1,2]-1;b=arr[-1,3]-1
        results.append((name,p,b,*effect,p-b,effect.sum()-(p-b)))
    return results
