from normalise import *
import tempfile
cases=[
('Corrosion observed','CORROSION','inspection','stated'),
('Corroded surface','CORROSION','inspection','stated'),
('No evidence of corrosion','CORROSION','inspection','negated'),
('Corrosion not detected','CORROSION','inspection','negated'),
('Corrosion suspected','CORROSION','inspection','uncertain'),
('No cracks found','CRACK','inspection','negated'),
('Cracking cannot be ruled out','CRACK','inspection','uncertain'),
('No internal leakage','INTERNAL_LEAK','inspection','negated'),
('External leakage','EXTERNAL_LEAK','inspection','stated'),
('Seal degradation','SEAL_DEGRADATION','inspection','stated'),
('Seal found deteriorated','SEAL_DEGRADATION','inspection','stated'),
('Failed operational check','TEST_FAIL','unspecified','stated'),
('Final test passed','TEST_PASS','final','stated'),
('Initial test failed','TEST_FAIL','initial','stated'),
('Seals to be replaced','REPLACE','proposed','stated'),
('Seals replaced','REPLACE','performed','stated'),
('No replacement required','REPLACE','unconfirmed','negated'),
('Replace if damaged','REPLACE','unconfirmed','conditional'),
('Fee if BER','BER','inspection','conditional'),
('ZZZ','UNMAPPED','inspection','unknown')]
def run(s,k='finding'):return list(classify(k,'inspection','observation',s))
for s,c,p,a in cases:
 t=run(s)[0];assert (t[0],t[3],t[4])==(c,p,a),(s,t)
assert run('Leakage','request')[0][4]=='reported'
assert run('Severe corrosion')[0][5]=='severe'
assert [t[4] for t in run('No cracks but corrosion found')]==['negated','stated']
assert [t[0] for t in run('Seal worn and replacement required')]==['WEAR','REPLACE']
assert run('No fault found')[0][0]=='NFF'
with tempfile.TemporaryDirectory() as tmp:
 out=Path(tmp);main(home/'demo/ARI-stage.sqlite',out)
 db=sqlite3.connect(out/'standard.sqlite')
 assert db.execute('select count(*) from observations').fetchone()[0]==8
 assert db.execute("select label from observations where code='ID_SERIAL'").fetchone()[0]=='001457'
 assert set(db.execute("select stage,quantity from observations where category='material'"))=={('performed',2),('proposed',2)}
 assert db.execute('select count(*) from approved_findings').fetchone()[0]==0
 db.close()
print('25 wording checks and demo checks passed')
