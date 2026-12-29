"""ARI Pilot 03. Standard Python 3.10+. Run python pricing.py."""
import random,math,csv,statistics as st
from electronics import trial,save
from pathlib import Path
models=['history','erp','reports']
cases={'base':(.10,.15,0),'break_even':(0,.15,0),'high_target':(.20,.15,0),'low_exit':(.10,.05,0),'high_exit':(.10,.35,0),'expensive':(.10,.15,.1)}
rows=[];details=[];summary=[]
for seed in range(2026,2046):
    jobs,scores=trial(seed,'base','pricing')
    inputs={j:(m,f,age) for j,m,f,age,_ in jobs}
    rng=random.Random(50000+seed)
    data=[(j,y,p,rng.uniform(.25,.85)) for j,sp,y,*p in scores if sp=='test']
    assert len(data)==600
    if seed==2026:
        ref=list(csv.DictReader((Path(__file__).parent/'reference.csv').open()))
        assert all(j==r['job'] and y==int(r['blocked_30d']) and p==list(map(float,list(r.values())[3:])) for (j,y,p,_),r in zip(data,ref,strict=True))
    for case,(target,exit_rate,shift) in cases.items():
        sums=[[0]*5 for _ in models];diff=0
        for j,y,probs,ratio in data:
            month,f,age=inputs[j]
            V,R,F=(40000,5000,1200) if f=='E' else (60000,8000,1800)
            S=round(exit_rate*V);ask=round(V*(ratio+shift));T=round(target*V)
            caps=[math.floor((1-p)*(V-R)+p*S-F-T) for p in probs]
            buy=[int(ask<=c) for c in caps]
            assert caps[2]<=caps[1]
            diff+=buy[1]-buy[2]
            margin=(S if y else V-R)-F-ask
            for i,b in enumerate(buy):
                for k,v in enumerate([1,y,ask,margin,int(margin<0)]):sums[i][k]+=b*v
            if case=='base':
                details.append([seed,j,month,f,age,V,R,F,S,T,ask,*probs,*caps,*buy,y,margin])
        for model,s in zip(models,sums):rows.append([case,seed,model,*s])
        summary.append([case,seed,diff,sums[2][3]-sums[1][3]])
save('decisions','seed job month family age value repair fixed exit target asking p_history p_erp p_reports cap_history cap_erp cap_reports buy_history buy_erp buy_reports actual_blocked margin_if_bought',details)
save('portfolios','case seed model purchases blocked spend margin losses',rows)
save('paired','case seed changed margin_difference',summary)
out=[]
for case in cases:
    sub=[r for r in summary if r[0]==case];x=[r[-1] for r in sub]
    mu=st.mean(x);d=2.093*st.stdev(x)/math.sqrt(len(x))
    out.append([case,st.mean(r[2] for r in sub),mu,round(mu-d),round(mu+d),sum(v>0 for v in x)])
    print(out[-1])
save('results','case mean_changed mean_margin_difference lower95 upper95 positive_runs',out)
for m in models:
    sub=[r[3:] for r in rows if r[0]=='base' and r[2]==m]
    print(m,[st.mean(z) for z in zip(*sub)])
# Same monthly purchase budget, rank on expected surplus per acquisition euro.
budget_rows=[]
for seed in range(2026,2046):
    for i,model in enumerate(models):
        selected=[]
        for month in range(49,61):
            left=400000
            eligible=[r for r in details if r[0]==seed and r[2]==month and r[17+i]]
            for r in sorted(eligible,key=lambda a: (-(a[14+i]-a[10])/a[10],a[1])):
                if r[10]<=left:
                    left-=r[10];selected.append(r)
            assert left>=0
        budget_rows.append([seed,model,len(selected),sum(r[10] for r in selected),sum(r[-1] for r in selected)])
save('budget','seed model purchases spend margin',budget_rows)
x=[budget_rows[i+2][-1]-budget_rows[i+1][-1] for i in range(0,60,3)]
print('capped',st.mean(x),2.093*st.stdev(x)/math.sqrt(20),sum(v>0 for v in x))
for m in models:print(m,[st.mean(z) for z in zip(*(r[2:] for r in budget_rows if r[1]==m))])
changes=[r for r in details if r[18]!=r[19]]
print(len(changes),sum(r[-2] for r in changes),sum(r[-1] for r in changes if r[-2]),sum(r[-1] for r in changes if not r[-2]))
for y in [0,1]:print(next(r for r in changes if r[-2]==y))
