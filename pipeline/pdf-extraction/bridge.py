"""Copy staging records to a new copy of ARI v1. All imports remain on hold."""
import sqlite3,sys
from pathlib import Path
src,staging,target=map(Path,sys.argv[1:])
assert src.is_file() and staging.is_file()
target.touch(exist_ok=False)
db=sqlite3.connect(target)
sqlite3.connect(src.resolve().as_uri()+'?mode=ro',uri=True).backup(db)
st=sqlite3.connect(staging.resolve().as_uri()+'?mode=ro',uri=True)
db.execute('pragma foreign_keys=on')
run=db.execute
with db:
 run("insert or ignore into station values('PENDING','Station pending verification')")
 for key,name,notes in st.execute('select * from files'):
    vid='PDF-'+key
    if run('select 1 from visit where id=?',(vid,)).fetchone():continue
    did=run('insert into document(source,url,revision) values(?,?,?)',(name,'urn:sha256:'+key,'unknown')).lastrowid
    run("insert into visit values(?, 'PENDING',NULL,'UNVERIFIED',NULL,?,'hold',?)",(vid,name,notes))
    for page,kind,stage,subject,detail,line in st.execute('select page,kind,stage,subject,detail,line from candidates where id=?',(key,)):
        loc=f'Page {page}, extracted line {line}'
        run('insert or ignore into evidence(visit,document,locator) values(?,?,?)',(vid,did,loc))
        eid=run('select id from evidence where visit=? and document=? and locator=?',(vid,did,loc)).fetchone()[0]
        run("insert into fact(visit,evidence,kind,stage,subject,detail,status,review) values(?,?,?,?,?,?,'candidate','hold')",(vid,eid,kind,stage,subject,detail))
 if run('pragma foreign_key_check').fetchall():raise ValueError('Check linked records')
print('Created review copy',target)
