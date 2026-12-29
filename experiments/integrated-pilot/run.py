"""ARI 05. Python 3.10+ and numpy. Run python run.py in an extracted folder."""
import sys,csv,random,itertools,math
from collections import defaultdict
from pathlib import Path
import numpy as np
root=Path(__file__).parent
def write(name,head,rows):
    if len(sys.argv)>1:return
    with (root/(name+'.csv')).open('w',newline='') as f:
        w=csv.writer(f);w.writerow(head.split());w.writerows(rows)
seed=int(sys.argv[1]) if len(sys.argv)>1 else 51001
rng=random.Random(seed)
families=[('actuator','bearing',30,24000),('wheel','wheel_half',4600,15000),('controller','logic_board',3200,40000),('display','backlight',520,60000)]
def code(i,k):return f'M{i:02}-{k}'
catalog=[];bom=[]
for i in range(100):
    f,item,c,v=families[i%4];v=round(v*rng.uniform(.9,1.1))
    catalog.append((f,c,v,rng.uniform(.12,.48),rng.randint(19,58) if i%5 else 99))
    for k in range(10):bom.append([i,code(i,k),item if not k else 'routine_kit_'+str(k),c if not k else '',int(k==0)])
write('bom','parent material item critical_unit_eur critical',bom)
# One common supply event per parent and month. Checks known before inspection.
market={};marketrows=[]
for i,(_,c,v,p,end) in enumerate(catalog):
    for m in range(1,61):
        risk=.06 if m<end else min(.80,.25+.035*(m-end))
        misses=sum(rng.random()<risk for _ in range(24))
        market[i,m]=((misses+1)/26,int(rng.random()<risk))
        marketrows.append([i,m,int(m>=end),misses,24,market[i,m][1]])
write('sourcing','parent month discontinued missed_checks checks actual_outage_audit',marketrows)
history=defaultdict(list);orders=[];lines=[];lots={};audit={};intake=[];check=[]
for m in range(1,61):
    for i,(fam,c,v,p,end) in enumerate(catalog):
        risk,outage=market[i,m]
        group=[]
        for n in range(5):
            j=len(orders)+1;age=rng.randint(3,25);old=int(age>=15);station=rng.randint(1,15)
            ask=round(v*rng.uniform(.27,.78));repair=round(.14*v);fixed=round(.03*v);exit=round(.13*v)
            need=int(rng.random()<p*(1.4 if old else .7));blocked=need*outage
            decline=int(rng.random()<.08);doc=int(rng.random()>.12)
            status='declined' if decline else 'blocked' if blocked else 'completed'
            erp=reported=0;routine=0
            for k in range(10):
                if not (need if k==0 else rng.random()<(.54 if old else .49)):continue
                issue=int(status=='completed');record=int(issue or (not decline and rng.random()<.65))
                lines.append([j,code(i,k),issue,record,doc])
                if not k:erp,reported=record,doc
                else:routine+=1
            orders.append([j,m,i,station,doc,status,routine])
            intake.append([j,m,i,fam,age,ask,v,repair,fixed,exit])
            audit[j]=need
            history[i,old].append((m,erp,max(erp,reported),need))
            group.append((j,old,ask))
        if m in (50,53,56,59):lots[i,m]=group
write('intake','job month parent family age asking sale repair_bundle fixed exit',intake)
write('orders','job month parent station document observed_status routine_lines',orders)
write('lines_audit','job material issued erp_visible report_visible',lines)
assert len(orders)==30000 and len(lots)==400 and len(bom)==1000
print('lines, issued, ERP, combined',len(lines),sum(r[2] for r in lines),sum(r[3] for r in lines),sum(max(r[3:]) for r in lines))
# Predict material demand using matched rates. Freeze estimates before the evaluation period.
def predict(i,old,cut,mode):
    a=[r for r in history[i,old] if r[0]<=cut]
    return (1+sum(r[mode] for r in a))/(2+len(a))
for cut,start,stop in [(35,37,48),(47,49,60)]:
    for mode in [1,2]:
        score=[]
        for (i,old),rows in history.items():
            p=predict(i,old,cut,mode)
            for m,_,_,need in rows:
                if start<=m<=stop:
                    r,y=market[i,m];score.append(((p-need)**2,(p*r-need*y)**2))
        check.append([start,mode,len(score),*np.mean(score,axis=0)])
write('forecast_scores','start_month mode cases need_brier blockage_brier',check)
print(check)
# Exact Poisson-binomial probabilities for the subset selected
choices=[tuple(k for k in range(5) if b>>k&1) for b in range(32)]
def distribution(ps):
    d=[1.]
    for p in ps:d=[a*(1-p)+b*p for a,b in zip(d+[0],[0]+d)]
    return d
def analyse(i,m,group,mode,budget_ratio,cap):
    fam,c,v,_,_=catalog[i];risk,outage=market[i,m]
    repair=round(v*.14);fixed=round(v*.03);exit=round(v*.13);h=round(.1*c,2)
    ps=[predict(i,old,47,mode) for j,old,a in group]
    offers=[math.floor(v-repair-fixed-p*((1-risk)*c+risk*(v-repair-exit))) for p in ps]
    budget=round(v*budget_ratio);best=None
    for ids in choices:
        n=len(ids);spend=sum(group[k][2] for k in ids)
        if spend>budget:continue
        d=distribution([ps[k] for k in ids])
        for q in range(min(n,cap)+1):
            if spend+q*c>budget:continue
            base=n*(v-repair-fixed)-spend-q*c
            short=sum(w*max(0,t-q) for t,w in enumerate(d))
            idle=sum(w*max(0,q-t) for t,w in enumerate(d))
            exp=base-short*(risk*(v-repair-exit)+(1-risk)*c)-idle*h
            candidate=(round(exp,6),-spend-q*c,ids,q,base)
            if best is None or candidate>best:best=candidate
    exp,minus,ids,q,base=best
    # Reveal outcomes only after freezing decisions
    t=sum(audit[group[k][0]] for k in ids);extra=max(0,t-q);idle=max(0,q-t)
    loss=extra*outage;gain=base-loss*(v-repair-exit)-extra*(1-outage)*c-idle*h
    assert -minus<=budget and 0<=loss<=len(ids)
    return [len(ids),q,-minus,loss,idle,round(gain,2),exp],ids,ps,offers
rows=[];bids=[];summary=[];contrasts=[]
for case,ratio,complete in [('base',1.45,False),('tight',1.,False),('loose',2.2,False),('full_erp',1.45,True)]:
    if len(sys.argv)>1 and case!="base":continue
    sums=np.zeros((100,4,7))
    for (i,m),group in lots.items():
        by=[]
        for idx,label in enumerate('ABCD'):
            mode=3 if complete else 1+idx%2
            val,ids,ps,caps=analyse(i,m,group,mode,ratio,0 if idx<2 else 2)
            by.append(val);sums[i,idx]+=val
            rows.append([case,i,m,label,*val,'|'.join(str(group[k][0]) for k in ids)])
            if case=='base' and idx<2:
                for k,(j,old,a) in enumerate(group):bids.append([j,label,ps[k],market[i,m][0],caps[k],a,int(k in ids)])
        assert by[2][-1]>=by[0][-1] and by[3][-1]>=by[1][-1]
        if complete:assert by[0]==by[1] and by[2]==by[3]
    for label,vv in zip('ABCD',sums.sum(axis=0)):
        summary.append([case,label,*np.round(vv,2),round(vv[5]/vv[2],5)])
    if len(sys.argv)>1:
        print("CHECK",seed,*sums.sum(axis=0)[:,5]);continue
    boot=np.random.default_rng(5151).integers(0,100,(10000,100))
    for title,w in [('B-A',[-1,1,0,0]),('C-A',[-1,0,1,0]),('D-C',[0,0,-1,1]),('D-A',[-1,0,0,1]),('interaction',[1,-1,-1,1])]:
        diff=sums[:,:,5]@w
        lo,hi=np.percentile(diff[boot].sum(axis=1),[2.5,97.5])
        contrasts.append([case,title,round(diff.sum(),2),round(lo,2),round(hi,2)])
write('standalone_bids','job policy need_probability sourcing_risk ceiling asking bought',bids)
write('portfolios','scenario parent month policy bought reserved spend blocked unused realised expected jobs',rows)
write('results','scenario policy bought reserved spend blocked unused realised expected contribution_per_euro',summary)
write('comparisons','scenario contrast difference lower95 upper95',contrasts)
