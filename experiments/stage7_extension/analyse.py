"""ARI cost and station extension: augment existing fictional visits, no new visit IDs.
Python 3.10+, pandas, numpy, scipy. All generated fields are synthetic.
"""
import argparse, zipfile, hashlib
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import sparse
from scipy.sparse.linalg import lsqr
from scipy.stats import spearmanr
p=argparse.ArgumentParser()
p.add_argument('integrated',type=Path)
p.add_argument('--output',type=Path,default=Path(__file__).parent/'results')
p.add_argument('--replications',type=int,default=10)
args=p.parse_args(); out=args.output;out.mkdir(parents=True,exist_ok=True)
z=zipfile.ZipFile(args.integrated)
def read(n):return pd.read_csv(z.open(n+'.csv'))
def write(d,n):d.to_csv(out/(n+'.csv'),index=False,float_format='%.8f')
i,o,l,b=map(read,['intake','orders','lines_audit','bom'])
j=i.merge(o,on=['job','month','parent'],validate='one_to_one').sort_values('job').reset_index(drop=True)
assert len(j)==30000 and j.job.is_unique
crit=set(b.loc[b.critical==1,'material'])
need=l[l.material.isin(crit)].job
j['audit_critical_need']=j.job.isin(need).astype(int)
assert j.routine_lines.between(0,9).all()
completed=j.observed_status.eq('completed').to_numpy()
tr=(j.month<=47).to_numpy()&completed
te=(j.month>=49).to_numpy()&completed
assert not np.any(tr&te)
station=(j.station-1).to_numpy()
parent=j.parent.to_numpy()
age=(j.age.to_numpy()-14)/7
m=(j.month.to_numpy()-1)/59
doc=j.document.to_numpy().astype(bool)
n=len(j)
scenarios={'null_report':(0.,1.),'moderate_report':(.5,1.),'strong_report':(1.,1.),'strong_report_no_station_effect':(1.,0.)}
# Explicitly planted relative station cost/TAT differences; case severity correlates with station assignment
# without changing historical station labels or outcome status.
def fixture(seed):
    rng=np.random.default_rng(seed)
    scope=rng.random(n)<np.clip(.22+.06*age,.05,.6)
    cost_effect=rng.permutation(np.linspace(-.15,.15,15))
    tat_effect=rng.permutation(np.linspace(-.18,.18,15))
    # Strong case mix imbalance deliberately makes station comparisons nontrivial.
    case_shift=-4.5*cost_effect+.35*rng.normal(size=15)
    severity=np.clip(np.floor(1.4+.28*age+.55*scope+case_shift[station]+rng.normal(0,.95,n)),0,3).astype(int)
    extra=(rng.random(n)<(.05+.13*severity)).astype(int)
    chunks=dict(scope=scope.astype(int),severity=severity,extra=extra,cost_effect=cost_effect,tat_effect=tat_effect,
                case_shift=case_shift, invoice_noise=rng.normal(0,.24,n), quote_noise=rng.normal(0,.18,n),
                tat_noise=rng.normal(0,.28,n),rate=rng.uniform(76,132,15),share=rng.uniform(.85,1.15,n))
    return chunks
# Sparse one-hot, reference category first, and a single common intercept.
def onehot(vals,k):
    row=np.arange(len(vals)); keep=vals>0
    return sparse.csr_matrix((np.ones(keep.sum()),(row[keep],vals[keep]-1)),shape=(len(vals),k-1))
station_cols=onehot(station,15); parent_cols=onehot(parent,100)
def mat(f,ari,quote=None):
    cols=[np.ones(n),age,m,f['scope'],doc.astype(float)]
    if ari:
        # only current inspection-observed features, zero imputation with missingness indicator in both models
        cols.extend([doc*f['severity'],doc*(j.routine_lines.to_numpy()-4.5),doc*j.audit_critical_need.to_numpy(),doc*f['extra']])
    if quote is not None:cols.append(quote)
    return sparse.hstack([sparse.csr_matrix(np.column_stack(cols)),parent_cols,station_cols],format='csr')
def fit(X,y,train):
    return lsqr(X[train],y[train],atol=1e-10,btol=1e-10,iter_lim=4000)[0]
def centered(v):return v-np.mean(v)
def station_metrics(estimate,truth):
    # rank not defined if true station effects absent.
    rho=spearmanr(estimate,truth).statistic if np.std(truth)>1e-10 else np.nan
    return dict(log_effect_mae=np.mean(np.abs(estimate-truth)),spearman=rho,estimate_spread=np.ptp(estimate),true_spread=np.ptp(truth))
def dollars(y,logpred):
    e=logpred-y
    return dict(mae=np.mean(np.abs(e)),rmse=np.sqrt(np.mean(e**2)),wape=np.abs(e).sum()/y.sum(),bias=e.sum()/y.sum())
res=[];stationres=[];refpred=[];refstations=[];refdata=None
for r in range(args.replications):
    seed=73101+r;f=fixture(seed)
    for name,(signal,station_scale) in scenarios.items():
        cnt=j.routine_lines.to_numpy()-4.5
        need=j.audit_critical_need.to_numpy()
        # Base repair bundle is historical fictional price, treated as a pre-quote reference.
        base=np.log(j.repair_bundle.to_numpy())+.08*age+.24*f['scope']+.12*m
        technical=.27*f['severity']+.075*cnt+.17*need+.14*f['extra']
        actual_log=base+station_scale*f['cost_effect'][station]+signal*technical+f['invoice_noise']
        quote_log=base+station_scale*f['cost_effect'][station]+signal*technical+f['quote_noise']
        invoice=np.exp(actual_log); quote=np.exp(quote_log)
        # Cost components are a synthetic accounting split of invoice (not independently learned).
        labor_share=np.clip(.52+.06*f['severity']-.035*cnt-.05*need,.32,.78)
        bench_fee=np.round(.07*invoice,2)
        labor_cost=np.round(labor_share*invoice,2)
        material_cost=np.round(invoice-labor_cost-bench_fee,2)
        invoice=np.round(labor_cost+material_cost+bench_fee,2)
        hours=np.round(labor_cost/f['rate'][station],2)
        tat_log=np.log(20)+.07*age+.22*f['scope']+.10*m+station_scale*f['tat_effect'][station]+signal*(.16*f['severity']+.045*cnt+.13*need+.09*f['extra'])+f['tat_noise']
        tat=np.exp(tat_log)
        target=np.log(invoice)
        # Pre-quote and post-quote matched-model comparisons. Same groups, same date split; no final fields as features.
        Xs={}
        for moment in ['pre_quote','post_quote']:
            for mode in ['ERP','ARI']:
                X=mat(f,mode=='ARI',np.log(quote) if moment=='post_quote' else None);Xs[moment,mode]=X
                c=fit(X,target,tr)
                predlog=X@c
                smear=np.mean(np.exp(target[tr]-predlog[tr]))
                yp=np.exp(predlog[te])*smear
                res.append(dict(seed=seed,scenario=name,moment=moment,model=mode,cases=int(te.sum()),**dollars(invoice[te],yp)))
                if r==0 and name=='moderate_report':
                    refpred.append(pd.DataFrame({'job':j.job[te],'moment':moment,'model':mode,'invoice_eur':invoice[te],'predicted_eur':yp}))
        res.append(dict(seed=seed,scenario=name,moment='post_quote',model='Quote_only',cases=int(te.sum()),**dollars(invoice[te],quote[te])))
        # Station effect estimation on held-out period, not using quotes; task is retrospective comparison.
        # Direct raw score is normalized log cost (base bundle) or log TAT; adjusted model controls parent, age,
        # request scope, time, and optionally inspection. Compare estimates with planted ground truth.
        for outcome,y,truth in [('cost',target,station_scale*f['cost_effect']),('tat',np.log(tat),station_scale*f['tat_effect'])]:
            yraw=y-np.log(j.repair_bundle.to_numpy()) if outcome=='cost' else y
            raw=np.bincount(station[te],weights=yraw[te],minlength=15)/np.bincount(station[te],minlength=15)
            for mode in ['Raw_normalized','ERP','ARI']:
                if mode=='Raw_normalized':est=centered(raw)
                else:
                    c=fit(Xs['pre_quote',mode],y,te)
                    est=centered(np.r_[0,c[-14:]])
                stationres.append(dict(seed=seed,scenario=name,outcome=outcome,model=mode,cases=int(te.sum()),**station_metrics(est,centered(truth))))
                if r==0 and name=='moderate_report':
                    refstations.append(pd.DataFrame({'station':np.arange(1,16),'outcome':outcome,'model':mode,'estimated_log_effect':est,'audit_true_log_effect':centered(truth)}))
        if r==0 and name=='moderate_report':
            def keep(v):return np.where(completed,v,np.nan)
            def seen(v):return np.where(doc,v,np.nan)
            refdata=pd.DataFrame({'job':j.job,'request_overhaul':f['scope'],'report_available':doc.astype(int),
                'report_severity':seen(f['severity']),'report_routine_material_lines':seen(j.routine_lines),'report_critical_requirement':seen(need),'report_additional_finding':seen(f['extra']),
                'synthetic_quote_eur':keep(np.round(quote,2)),'synthetic_invoice_eur':keep(invoice),
                'synthetic_labor_eur':keep(labor_cost),'synthetic_material_eur':keep(material_cost),'synthetic_bench_eur':keep(bench_fee),
                'synthetic_labor_hours':keep(hours),'synthetic_hourly_rate_eur':keep(f['rate'][station]),'synthetic_tat_days':keep(np.round(tat,2)),
                'audit_latent_severity':f['severity'],'audit_latent_additional_finding':f['extra'],'audit_cost_station_effect':f['cost_effect'][station],
                'audit_tat_station_effect':f['tat_effect'][station],'audit_case_shift':f['case_shift'][station]})
            assert refdata.job.is_unique and len(refdata)==30000
            assert np.allclose(invoice,labor_cost+material_cost+bench_fee)
            assert refdata.loc[~completed,'synthetic_invoice_eur'].isna().all()
            assert refdata.loc[~doc,'report_severity'].isna().all()
    print('Completed augmentation seed',seed,flush=True)
df=pd.DataFrame(res);st=pd.DataFrame(stationres)
write(df,'cost_runs');write(st,'station_runs')
write(df.groupby(['scenario','moment','model'],as_index=False)[['mae','rmse','wape','bias']].mean(),'cost_summary')
write(st.groupby(['scenario','outcome','model'],as_index=False)[['log_effect_mae','spearman','estimate_spread','true_spread']].mean(),'station_summary')
# Paired augmentation-seed intervals; do not imply uncertainty for real repair populations.
from scipy.stats import t
pairs=[]
for (sc,mo),g in df[df.model.isin(['ERP','ARI'])].groupby(['scenario','moment']):
    w=g.pivot(index='seed',columns='model',values='mae');d=w.ARI-w.ERP
    margin=t.ppf(.975,len(d)-1)*d.std(ddof=1)/np.sqrt(len(d)) if len(d)>1 else np.nan
    pairs.append(dict(scenario=sc,moment=mo,runs=len(d),ari_minus_erp_mae=d.mean(),lower95=d.mean()-margin,upper95=d.mean()+margin,ari_better_runs=int((d<0).sum())))
write(pd.DataFrame(pairs),'cost_paired')
write(pd.concat(refpred,ignore_index=True),'reference_cost_predictions')
write(pd.concat(refstations,ignore_index=True),'reference_station_effects')
write(refdata,'synthetic_augmentation_reference')
write(pd.DataFrame([{'source':args.integrated.name,'sha256':hashlib.sha256(args.integrated.read_bytes()).hexdigest(),'original_visits':len(j),'completed_visits':int(completed.sum()),'training_completed':int(tr.sum()),'test_completed':int(te.sum()),'test_complete_reports':int((te&doc).sum()),'augmentation_replications':args.replications}]),'source_manifest')
print('PASS: visit identity, invoice reconciliation, missing-report safeguards, historical time split.')
print('COST SUMMARY\n',pd.read_csv(out/'cost_summary.csv').to_string(index=False))
print('PAIRED\n',pd.read_csv(out/'cost_paired.csv').to_string(index=False))
print('STATION SUMMARY\n',pd.read_csv(out/'station_summary.csv').to_string(index=False))
