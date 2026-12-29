import csv
from pathlib import Path
root=Path(__file__).parent
def read(n):
    with (root/(n+'.csv')).open() as f:return list(csv.DictReader(f))
a={r['job']:r for r in read('intake')}
assert len(a)==len(read('orders'))==30000
need={r['job'] for r in read('lines_audit') if r['material'].endswith('-0')}
cost={r['parent']:int(r['critical_unit_eur']) for r in read('bom') if r['critical']=='1'}
fail={(r['parent'],r['month']):int(r['actual_outage_audit']) for r in read('sourcing')}
rows=read('portfolios')
assert len(rows)==6400
for r in rows:
    ids=r['jobs'].split('|') if r['jobs'] else []
    i,m=r['parent'],r['month']
    assert all((a[j]['parent'],a[j]['month'])==(i,m) for j in ids)
    q=int(r['reserved']);c=cost[i];out=fail[i,m]
    left=q;g=-q*c
    for j in ids:
        x=a[j];g-=int(x['fixed'])+int(x['asking'])
        if j in need:
            if left:left-=1
            elif out:g+=int(x['exit']);continue
            else:g-=c
        g+=int(x['sale'])-int(x['repair_bundle'])
    assert abs(g-left*c*.1-float(r['realised']))<.01
for t in read('results'):
    sub=[r for r in rows if (r['scenario'],r['policy'])==(t['scenario'],t['policy'])]
    assert len(sub)==400 and abs(sum(float(r['realised']) for r in sub)-float(t['realised']))<.01
print('All 6400 cash flows and 16 totals reconciled.')
