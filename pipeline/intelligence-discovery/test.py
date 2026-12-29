from tempfile import TemporaryDirectory
from fixture import generate
from discover import *
with TemporaryDirectory() as t:
    p=Path(t)/'fixture';generate(p)
    def rows(name):return list(csv.DictReader((p/'results'/(name+'.csv')).open(encoding='utf-8-sig')))
    freq={r['event']:int(r['visits']) for r in rows('frequency')}
    assert freq=={'finding/WEAR':30,'finding/CORROSION':24,'proposed_part/KIT-7':38,'performed_part/KIT-7':32,'outcome/REPAIR':120}
    a=next(r for r in rows('associations') if r['A']=='finding/WEAR' and r['B']=='performed_part/KIT-7')
    assert int(a['both'])==24 and float(a['lift'])==3
    assert [r['change_pp'] for r in rows('annual') if r['event']=='finding/WEAR']==['','10.0']
    assert len(rows('successive_visits'))==60
    assert any(r['first_finding']==r['next_finding']=='finding/WEAR' and r['pairs']=='12' for r in rows('sequence'))
    analyse(p/'graph.sqlite',p/'no_dates')
    assert len((p/'no_dates'/'sequence.csv').read_text().splitlines())==1
    print('Checks passed')
