from graph import *
from tempfile import TemporaryDirectory
from unittest.mock import patch
from review_links import review
with TemporaryDirectory() as t:
    src=Path(t)/'fixture.sqlite'
    with sqlite3.connect(home:=Path(__file__).parent/'demo-results'/'standard.sqlite') as d,sqlite3.connect(src) as f:d.backup(f)
    f.close();d.close()
    build(src,Path(t)/'held')
    c=connect(Path(t)/'held/graph.sqlite')
    assert c.execute('select count(*) from links').fetchone()[0]==2
    assert c.execute('select count(*) from verified').fetchone()[0]==0
    assert c.execute("select count(*) from links join mentions on src=mentions.id where stage='reported'").fetchone()[0]==0
    c.close()
    with sqlite3.connect(src) as f:f.execute("update observations set review='approved'")
    f.close();folder=Path(t)/'checked';build(src,folder)
    with patch('builtins.input',side_effect=['QA','V1 | Demo | A-501 | 001457','r','Wording alone','a','Same material on separate lines']):review(folder)
    c=connect(folder/'graph.sqlite')
    assert c.execute('select relation from verified').fetchone()[0]=='proposal_to_performance'
    assert c.execute('select sum(qty) from performed_material').fetchone()[0]==2
    assert c.execute('select serial from verified').fetchone()[0]=='001457'
    c.close()
    for flag in ('negated','uncertain','conditional'):
        with sqlite3.connect(src) as f:f.execute("update observations set assertion=? where code='WEAR'",(flag,))
        f.close();build(src,Path(t)/flag)
        c=connect(Path(t)/flag/'graph.sqlite')
        assert c.execute('select count(*) from links').fetchone()[0]==1
        c.close()
print('All checks passed')
