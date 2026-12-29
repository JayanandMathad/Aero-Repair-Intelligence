"""Fictional research data, Python 3.10+, standard library."""
from collections import Counter,defaultdict
from pathlib import Path
import random,csv,statistics as st,math
root=Path(__file__).resolve().parent
def save(name,head,rows):
    with (root/(name+'.csv')).open('w',newline='',encoding='utf8') as f:
        w=csv.writer(f);w.writerow(head.split());w.writerows(rows)
# fictional scope, unit cost, base frequency, first discontinued month (99 = active), alternative month
parts={
'E1':('power instability','power module',650,.28,32,55),
'E2':('logic fault','logic board',3200,.16,46,99),
'E3':('connector damage','connector kit',45,.12,99,99),
'D1':('low brightness','backlight assembly',520,.26,40,99),
'D2':('image artefacts','display panel',4100,.15,53,99),
'D3':('intermittent video','interface board',900,.13,99,99)}
def supply(k,m):
    end,alt=parts[k][-2:]
    if m<end:return 'active',.07
    if m>=alt:return 'discontinued_with_alternative',.16
    return 'discontinued',min(.82,.30+.035*(m-end))
def trial(seed,case,write=False):
    rng=random.Random(seed)
    hist=defaultdict(list); audits=[]; jobs=[]; docs=[]; supply_rows=[]; scores=[]; summary=[]
    for m in range(1,61):
        risk={}; cache={}
        for k in parts:
            state,p=supply(k,m)
            if case=='no_discontinuations':state,p='active',.07
            # independent prior market checks, observed before candidate decisions
            missed=sum(rng.random()<p for _ in range(40))
            risk[k]=(missed+1)/42
            supply_rows.append([m,k,state,missed,40,round(risk[k],6)])
        for n in range(50):
            j=f'AR{50*(m-1)+n+1:04}'; f='ED'[n%2]; age=rng.randint(3,25)
            group=(f,age>=15); station=rng.randint(1,15)
            jobs.append([j,m,f,age,station])
            # Forecast before generating this job's inspection
            if m>=37 and group not in cache:
                old=[row for month,row in hist[group] if month<= (35 if m<=48 else 47)]
                preds=[st.fmean(x[0] for x in old)]
                for b in (1,2):
                    preds.append(st.fmean(1-math.prod(1-risk[k] for k in x[b]) for x in old))
                cache[group]=preds
            if m>=37:preds=cache[group]
            shock=rng.uniform(.5,1.5)*(.75 if age<15 else 1.35)
            visible=rng.random()>=.12
            need=[];blocked=[];erp=[];report=[]
            for k,(_,_,cost,base,_,_) in parts.items():
                if k[0]!=f:continue
                a,b,c=[rng.random() for _ in range(3)]
                if a<base*shock:
                    need.append(k)
                    if b<(supply(k,m)[1] if case!='no_discontinuations' else .07):blocked.append(k)
                    if visible and case!='no_reports':report.append(k)
                    if c<.65:erp.append(k)
            if case=='noisy_reports' and visible and n%5==0: report.append(f+'1')
            if not blocked or case=='complete_erp':erp=need.copy()
            y=int(bool(blocked)); combo=sorted(set(erp+report))
            hist[group].append((m,(y,erp,combo)))
            docs.append([j,int(visible and case!='no_reports'),'|'.join(report),'|'.join(erp),'|'.join(need if not blocked else []),y])
            audits.append([j,'|'.join(need),'|'.join(blocked)])
            assert set(blocked)<=set(need) and set(erp)<=set(need)
            if m>=37:
                if case in ('no_reports','complete_erp'): assert preds[1]==preds[2]
                scores.append([j,'test' if m>48 else 'validation',y,*preds])
    for split in ['validation','test']:
        sub=[r for r in scores if r[1]==split]
        assert len(sub)==600
        metrics=[st.fmean((r[2]-r[i])**2 for r in sub) for i in [3,4,5]]
        summary.append([seed,case,split,sum(r[2] for r in sub),*metrics,metrics[1]-metrics[2]])
    if write=="pricing": return jobs,scores
    if write:
        save('intake','job month family age_years station',jobs)
        save('records','job report_available report_lines erp_lines issued_lines blocked_30d',docs)
        save('audit_only','job actual_requirements blocking_items',audits)
        save('market','month material state missed_checks checks estimated_risk',supply_rows)
        save('predictions','job split blocked_30d history_only erp reports_plus_erp',scores)
        save('materials','id finding assumed_material euro base_probability discontinuation_month alternate_month',[[k,*v] for k,v in parts.items()])
        print(summary)
    return summary
if __name__=='__main__':
    rows=[]; stats=[]
    for case in ['base','complete_erp','no_reports','no_discontinuations','noisy_reports']:
        for s in range(2026,2046):rows.extend(trial(s,case,s==2026 and case=='base'))
        sub=[r for r in rows if r[1]==case and r[2]=='test']
        stats.append([case,*[round(st.fmean(r[i] for r in sub),7) for i in range(3,8)],sum(r[-1]>0 for r in sub)])
        print(stats[-1])
    save('runs','seed case split blocked history_brier erp_brier combined_brier improvement',rows)
    save('summary','case mean_blocked history_brier erp_brier combined_brier improvement wins_of_20',stats)
