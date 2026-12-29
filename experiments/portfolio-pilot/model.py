"""ARI 04. Standard library only, Python 3.10+. Currency EUR."""
from itertools import product
from pathlib import Path
import csv,math
root=Path(__file__).parent
def save(name,head,rows):
    with (root/(name+'.csv')).open('w',newline='') as f:
        w=csv.writer(f);w.writerow(head.split());w.writerows(rows)
# id, acquisition price (0 means already owned), sale, repair, exit, need probability
units=[('O1',0,24000,4200,3000,.30),('O2',0,30000,6200,4500,.55),
('A',17000,40000,5500,5000,.60),('B',19500,42000,6100,6000,.10),
('C',14500,35000,5000,3500,.25),('D',20500,47000,6700,7000,.75),
('E',12000,27000,4400,3000,.15),('F',16000,39000,6000,4000,.45)]
save('assemblies','unit asking sale repair exit need',units)
# All units are technically eligible. Common 30 day spot source failure is a shared shock.
def evaluate(mask,q,fail=.5,price=30,hold=5,mult=1,stock=0,detail=False):
    selected=[u for u,b in zip(units,(1,1)+mask) if b]
    spend=sum(u[1] for u in selected)+q*price
    fixed=800*len(selected)
    dist=[];exp=lost=idle=0
    for flags in product((0,1),repeat=len(selected)):
        prob=1;gains=[];value=-spend-fixed
        for (_,ask,v,r,s,p),need in zip(selected,flags):
            p=min(1,p*mult)
            prob*=p if need else 1-p
            if need:
                value+=s;gains.append(v-r-s)
            else:value+=v-r
        gains.sort(reverse=True)
        for outage,weight in [(1,fail),(0,1-fail)]:
            k=min(q+stock,len(gains));extra=len(gains)-k
            left=q+stock-k
            profit=value+sum(gains[:k])-hold*left
            if not outage:profit+=sum(gains[k:])-30*extra
            w=prob*weight
            exp+=w*profit;lost+=w*extra*outage;idle+=w*left
            if detail:dist.append([profit,w])
    if detail:assert abs(sum(w for _,w in dist)-1)<1e-8
    return exp,lost,idle,spend,dist
def describe(mask):return '+'.join(u[0] for u,b in zip(units[2:],mask) if b) or 'none'
def best(options):return max(options,key=lambda t:(round(t[0][0],6),-t[0][3]))
def solve(budget=52000,cap=4,**params):
    choices=[]
    for mask in product((0,1),repeat=6):
        for q in range(cap+1):
            if sum(u[1]*b for u,b in zip(units[2:],mask))+q*params.get('price',30)>budget:continue
            val=evaluate(mask,q,**params)
            choices.append((val,mask,q))
    a=best([x for x in choices if x[2]==0])
    b=best([x for x in choices if x[1]==a[1]])
    c=best(choices)
    assert a[0][0]<=b[0][0]+1e-6 and b[0][0]<=c[0][0]+1e-6
    return [a,b,c],choices
def stats(entry,params):
    v,m,q=entry;e,l,i,s,d=evaluate(m,q,detail=True,**params)
    assert abs(e-v[0])<1e-6
    return [describe(m),q,s,round(e,2),round(l,5),round(i,5),round(sum(w for g,w in d if g<0),6)]
scenarios={'base':{},'ample_supply':dict(fail=0),'low_outage':dict(fail=.05),'high_outage':dict(fail=.90),'one_available':dict(cap=1),'one_owned':dict(stock=1),'tight_budget':dict(budget=51000),'small_budget':dict(budget=35000),'high_holding':dict(hold=500),'premium':dict(price=2500),'low_demand':dict(mult=.5),'high_demand':dict(mult=1.5),'more_supply':dict(cap=8)}
table=[];front=[];stress=[]
for case,config in scenarios.items():
    opt,choices=solve(**config)
    pars={k:v for k,v in config.items() if k not in ['budget','cap']}
    if case=='base':base=opt
    for name,x in zip(['spot','sequential','joint'],opt):
        row=[case,name]+stats(x,pars)
        table.append(row)
        if case=='base':print(row)
    if case=='base':
        for q in range(5):front.append(stats(best([x for x in choices if x[2]==q]),pars))
    if case in ['base','ample_supply','low_outage','high_outage','low_demand','high_demand','high_holding']:
        for name,(_,mask,q) in zip(['spot','sequential','joint'],base):
            v=evaluate(mask,q,**pars)
            stress.append([case,name,round(v[0],2),round(opt[-1][0][0]-v[0],2)])
head='candidates prepaid_bearings spend expected_contribution expected_blocked expected_unused probability_negative'
save('policies','scenario policy '+head,table);save('frontier',head,front)
save('stress','scenario fixed_base_policy expected_contribution regret_vs_reoptimised',stress)
# Separate purchase from substitution effects and check against a closed-form case.
m=base[-1][1]
fixed=[]
for q in range(6):
    v=evaluate(m,q,detail=True)
    fixed.append([q,round(v[0],3),round(v[0]-evaluate(m,q-1)[0],3) if q else '',round(v[2],4)])
save('fixed_basket','quantity contribution marginal_net_gain unused',fixed)
assert abs(evaluate(m,5)[0]-(24000+30000+35000+47000+39000-4200-6200-5000-6700-6000-51000-4000-150-5*(5-2.3)))<1e-6
assert abs(evaluate(m,0,fail=0)[0]-evaluate(m,5)[0]-35*(5-2.3))<1e-6
assert abs(evaluate(m,0,fail=1)[0]-evaluate(m,0,fail=0)[0]+sum(u[5]*(u[2]-u[3]-u[4]-30) for u,b in zip(units,(1,1)+m) if b))<1e-6
print('Checks passed')
