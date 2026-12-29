"""Review one mention at a time against the PDF. All edits logged."""
from pathlib import Path
import sqlite3,sys
p=Path(sys.argv[1])/'standard.sqlite'
if not p.exists():raise SystemExit('Supply the standardised output folder.')
db=sqlite3.connect(p)
db.execute('create table if not exists decisions(key text primary key, reviewer text, decision text, note text, reviewed_at text default current_timestamp)')
user=input('Reviewer initials: ').strip()
if not user:raise SystemExit('Initials required')
rows=db.execute("select key,filename,page,line,evidence,code,label,stage,assertion,flags,source_warnings from observations where review='hold' order by filename,page,line").fetchall()
for key,f,p,l,ev,c,label,s,a,flag,w in rows:
 print('\n',f,'page',p,'line',l,'\n',ev,'\n',c,label,s,a,'\n',w,flag)
 x=input('Check the PDF. [a]pprove [r]eject [s]kip [q]uit: ').strip().lower()
 if x=='q':break
 if x not in ('a','r'):continue
 state='approved' if x=='a' else 'rejected'
 note=input('Verification note (required): ').strip()
 if not note:continue
 with db:
  db.execute('insert into decisions(key,reviewer,decision,note) values(?,?,?,?)',(key,user,state,note))
  db.execute('update observations set review=? where key=?',(state,key))
print('Approved stated findings:',db.execute('select count(*) from approved_findings').fetchone()[0])
db.close()
