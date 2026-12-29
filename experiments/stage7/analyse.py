"""Reuses ARI archive. No generated repair rows. Python 3.10+, pandas, numpy."""
import argparse, io, zipfile, hashlib
from pathlib import Path
import numpy as np
import pandas as pd
p=argparse.ArgumentParser()
p.add_argument('integrated',type=Path)
p.add_argument('--discovery',type=Path)
p.add_argument('--output',type=Path,default=Path(__file__).parent/'results')
a=p.parse_args(); out=a.output; out.mkdir(parents=True,exist_ok=True)
z=zipfile.ZipFile(a.integrated)
def read(n):return pd.read_csv(z.open(n+'.csv'))
def write(df,name):df.to_csv(out/(name+'.csv'),index=False,float_format='%.8f')
i,o,l,b,s=map(read,['intake','orders','lines_audit','bom','sourcing'])
assert len(i)==len(o)==30000 and len(l)==147593 and len(b)==1000
assert i.job.is_unique and o.job.is_unique and not l.duplicated(['job','material']).any()
assert not b.duplicated(['parent','material']).any()
j=i.merge(o,on=['job','month','parent'],validate='one_to_one')
l=l.merge(j[['job','month','parent','observed_status']],on='job',validate='many_to_one').merge(b,on=['parent','material'],validate='many_to_one')
l['combined']=l[['erp_visible','report_visible']].max(axis=1)
l['extra']=l.combined-l.erp_visible
l['truth']=1
assert l.issued.sum()==125204 and l.erp_visible.sum()==132318 and l.combined.sum()==145746
coverage=l.groupby('observed_status').agg(truth=('truth','sum'),issued=('issued','sum'),erp=('erp_visible','sum'),ari=('combined','sum'),extra=('extra','sum')).reset_index()
coverage.loc[len(coverage)]=['ALL',*coverage.iloc[:,1:].sum()]
coverage['erp_coverage']=coverage.erp/coverage.truth
coverage['ari_coverage']=coverage.ari/coverage.truth
write(coverage,'material_coverage')
d=l.groupby(['parent','material','item','critical']).agg(required=('truth','sum'),issued=('issued','sum'),erp=('erp_visible','sum'),ari=('combined','sum'),extra=('extra','sum')).reset_index()
d['visits']=d.parent.map(j.groupby('parent').size())
d['required_frequency_audit']=d.required/d.visits
d['ari_recorded_frequency']=d.ari/d.visits
write(d.sort_values('extra',ascending=False),'material_dependencies')
# Matched rates: train months <=47, frozen; month 48 left unused. Current age known only for acquisition/cost/supplier proxies.
crit=l[l.critical==1][['job','truth','erp_visible','combined']].rename(columns={'truth':'need','erp_visible':'erp_need','combined':'ari_need'})
j=j.merge(crit,on='job',how='left',validate='one_to_one')
for col in ['need','erp_need','ari_need']:j[col]=j[col].fillna(0).astype(int)
j['old']=(j.age>=15).astype(int)
tr=j[j.month<=47]; te=j[j.month>=49].copy()
g=tr.groupby(['parent','old'])
rates=g[['erp_need','ari_need']].sum().add(1).div(g.size()+2,axis=0).rename(columns={'erp_need':'p_erp','ari_need':'p_ari'}).reset_index()
te=te.merge(rates,on=['parent','old'],validate='many_to_one').merge(s,on=['parent','month'],validate='many_to_one').merge(b[b.critical==1][['parent','critical_unit_eur']],on='parent',validate='many_to_one')
te['supply_risk']=(te.missed_checks+1)/(te.checks+2)
te['potential_block']=te.need*te.actual_outage_audit
te['loss_per_block']=te.sale-te.repair_bundle-te.exit-te.critical_unit_eur
te['exposure_audit']=te.potential_block*te.loss_per_block
for mode in ['erp','ari']:
    te['risk_'+mode]=te['p_'+mode]*te.supply_risk
    te['exposure_'+mode]=te['risk_'+mode]*te.loss_per_block
# Portfolio screening: current month's 5 hypothetical intake candidates and contemporaneous prior checks known.
risk=te.groupby(['parent','month']).agg(exposure_erp=('exposure_erp','sum'),exposure_ari=('exposure_ari','sum'),exposure_audit=('exposure_audit','sum'),potential_blocks=('potential_block','sum'),discontinued=('discontinued','first')).reset_index()
rr=[]
for mode in ['erp','ari']:
    risk['rank_'+mode]=risk.groupby('month')['exposure_'+mode].rank(method='first',ascending=False)
    sel=risk[risk['rank_'+mode]<=20]
    rr.append(dict(mode=mode,parent_months_flagged=len(sel),total_parent_months=len(risk),blocks_captured=sel.potential_blocks.sum(),all_potential_blocks=risk.potential_blocks.sum(),exposure_captured_eur=sel.exposure_audit.sum(),all_exposure_eur=risk.exposure_audit.sum()))
write(pd.DataFrame(rr),'obsolescence_screening');write(risk,'obsolescence_rankings')
scores=[]
for mode in ['erp','ari']:
    scores.append(dict(mode=mode,cases=len(te),need_brier=np.mean((te['p_'+mode]-te.need)**2),blockage_brier=np.mean((te['risk_'+mode]-te.potential_block)**2)))
write(pd.DataFrame(scores),'need_blockage_validation')
original=read('forecast_scores').query('start_month==49')
assert np.allclose(original.need_brier,[x['need_brier'] for x in scores]) and np.allclose(original.blockage_brier,[x['blockage_brier'] for x in scores])
# Archived acquisition policy outcome; reuse, do not rerun or double count.
res=read('results').query("scenario=='base'");write(res,'acquisition_reference')
reps=read('replications'); cr=[]
for a1,b1 in [('B','A'),('D','C')]:
    delta=reps[a1]-reps[b1];margin=2.093*delta.std(ddof=1)/np.sqrt(len(delta))
    cr.append(dict(contrast=a1+'-'+b1,runs=len(delta),mean_eur=delta.mean(),lower95=delta.mean()-margin,upper95=delta.mean()+margin,positive_runs=(delta>0).sum()))
write(pd.DataFrame(cr),'acquisition_replications')
# Forecast monthly requirements using historical means, same 5 visits/month fixed in synthetic data.
# Missing source rows become zero visible count, not verified zero requirement in reality.
idx=pd.MultiIndex.from_product([b.material.unique(),range(1,61)],names=['material','month'])
monthly=l.groupby(['material','month'])[['truth','issued','erp_visible','combined']].sum().reindex(idx,fill_value=0).reset_index().merge(b[['material','parent','critical']],on='material',validate='many_to_one')
train=monthly[monthly.month<=47]; test=monthly[monthly.month>=49].copy()
pred=train.groupby('material')[['issued','erp_visible','combined']].mean().rename(columns={'issued':'consumption','erp_visible':'erp','combined':'ari'}).reset_index()
test=test.merge(pred,on='material',validate='many_to_one')
# SBA, alpha 0.1, on consumption only. First nonzero initializes size and interval. Fixed forecasts.
def sba(x,alpha=.1):
    hits=np.flatnonzero(x)
    if not len(hits):return 0.
    size=float(x[hits[0]]); interval=float(hits[0]+1)
    for k in range(1,len(hits)):
        size+=(x[hits[k]]-size)*alpha
        interval+=(hits[k]-hits[k-1]-interval)*alpha
    return (1-alpha/2)*size/interval
sp=train.sort_values('month').groupby('material').issued.apply(lambda v:sba(v.to_numpy())).rename('sba_consumption').reset_index()
test=test.merge(sp,on='material',validate='many_to_one')
metrics=[]
for scope,t in [('all',test),('critical',test[test.critical==1])]:
    for mode in ['consumption','sba_consumption','erp','ari']:
        err=t[mode]-t.truth
        metrics.append(dict(scope=scope,mode=mode,observations=len(t),actual_units=t.truth.sum(),forecast_units=t[mode].sum(),mae=np.abs(err).mean(),wape=np.abs(err).sum()/t.truth.sum(),bias=err.sum()/t.truth.sum()))
write(pd.DataFrame(metrics),'demand_validation')
write(test[['parent','material','month','critical','truth','consumption','sba_consumption','erp','ari']],'monthly_demand_test')
# exploratory uncertainty in paired difference via parent cluster bootstrap
rng=np.random.default_rng(2026);ci=[]
for scope,t in [('all',test),('critical',test[test.critical==1])]:
    t=t.assign(delta=np.abs(t.ari-t.truth)-np.abs(t.erp-t.truth));g=t.groupby('parent').delta.mean().to_numpy()
    samples=g[rng.integers(0,len(g),size=(5000,len(g)))].mean(axis=1)
    ci.append(dict(scope=scope,ari_minus_erp_mae=g.mean(),lower95=np.quantile(samples,.025),upper95=np.quantile(samples,.975)))
write(pd.DataFrame(ci),'demand_cluster_interval')
# Proxy cost if fully repaired and critical item obtainable, NOT invoice/actual cost. Same repair bundle known by generator.
te['cost_proxy_truth']=te.repair_bundle+te.need*te.critical_unit_eur
cost=[]
for mode in ['erp','ari']:
    pred=te.repair_bundle+te['p_'+mode]*te.critical_unit_eur
    err=pred-te.cost_proxy_truth
    cost.append(dict(mode=mode,cases=len(te),mae=np.abs(err).mean(),bias=err.mean(),rmse=np.sqrt(np.mean(err**2))))
write(pd.DataFrame(cost),'cost_proxy_validation')
# Supplier labels have no simulated causal effect. Compare realised block rates for pursued historical jobs only;
# no cost or TAT data. This is a negative control, not a supplier ranking.
st=te[te.observed_status!='declined'].copy()
st['observed_block']=(st.observed_status=='blocked').astype(int)
ss=st.groupby('station').agg(visits=('job','size'),blocked=('observed_block','sum'),expected_erp=('risk_erp','sum'),expected_ari=('risk_ari','sum')).reset_index()
ss['observed_rate']=ss.blocked/ss.visits
ss['ari_observed_minus_expected']=(ss.blocked-ss.expected_ari)/ss.visits
write(ss,'supplier_negative_control')
manifest=[dict(source=a.integrated.name,sha256=hashlib.sha256(a.integrated.read_bytes()).hexdigest(),role='synthetic source archive, existing records')]
if a.discovery:
    zz=zipfile.ZipFile(a.discovery);audit=pd.read_csv(zz.open('public-audit/audit.csv'));write(audit,'public_evidence_gate')
    assert int(audit.loc[audit.measure=='eligible_visits','count'].iloc[0])==0
    manifest.append(dict(source=a.discovery.name,sha256=hashlib.sha256(a.discovery.read_bytes()).hexdigest(),role='public evidence gate; not joined to synthetic data'))
write(pd.DataFrame(manifest),'source_manifest')
print('PASS: existing visibility counts, unique keys, historical score reconciliation, public evidence gate (if supplied).')
for f in ['material_coverage','obsolescence_screening','need_blockage_validation','acquisition_replications','demand_validation','demand_cluster_interval','cost_proxy_validation']:
    print('\n'+f);print(pd.read_csv(out/(f+'.csv')).to_string(index=False))
print('\nStation ranges',ss.observed_rate.min(),ss.observed_rate.max(), 'ARI residual range',ss.ari_observed_minus_expected.min(),ss.ari_observed_minus_expected.max())
