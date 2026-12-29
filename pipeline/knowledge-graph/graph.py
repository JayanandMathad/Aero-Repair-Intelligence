"""Local ARI evidence graph. Standard library only, Python 3.10+."""
from pathlib import Path
import sqlite3,csv,re,itertools,sys
def connect(path):
    d=sqlite3.connect(path)
    d.row_factory=sqlite3.Row
    d.execute('pragma foreign_keys=on')
    return d
def subject(row):
    if row['category']=='material':return 'material:'+row['label']
    for pattern,name in [(r'flush valve seals?','flush valve seals'),(r'rubber parts','rubber parts'),(r'anti-siphon valve','anti-siphon valve'),(r'water valve','water valve'),(r'flush valve','flush valve'),(r'bowl coating','bowl coating'),(r'power cable','power cable'),(r'\bseals?\b','seal')]:
        if re.search(pattern,row['clause'],re.I):return name
    return ''
def build(src,dest):
    dest=Path(dest);dest.mkdir(exist_ok=True,parents=True)
    file=dest/'graph.sqlite'
    if file.exists():raise FileExistsError('Use a new folder to keep previous reviews.')
    inp=sqlite3.connect(Path(src).resolve().as_uri()+'?mode=ro',uri=True)
    inp.row_factory=sqlite3.Row
    data=list(inp.execute('select * from observations order by document,page,line,key'))
    inp.close()
    d=connect(':memory:')
    d.executescript("""
    CREATE TABLE documents(doc TEXT PRIMARY KEY,filename TEXT,warnings TEXT,visit TEXT,station TEXT,parent TEXT,serial TEXT,reviewer TEXT);
    CREATE TABLE mentions(id TEXT PRIMARY KEY,doc TEXT REFERENCES documents,pg INTEGER,ln INTEGER,code TEXT,kind TEXT,label TEXT,stage TEXT,assertion TEXT,qty INTEGER,subject TEXT,excerpt TEXT,flags TEXT,review TEXT,version TEXT,UNIQUE(doc,id));
    CREATE TABLE links(id INTEGER PRIMARY KEY,doc TEXT,src TEXT,dst TEXT,relation TEXT,basis TEXT,decision TEXT DEFAULT 'hold' CHECK(decision in ('hold','approved','rejected')),reviewer TEXT,note TEXT,reviewed_at TEXT,
    FOREIGN KEY(doc,src) REFERENCES mentions(doc,id), FOREIGN KEY(doc,dst) REFERENCES mentions(doc,id), UNIQUE(src,dst,relation), CHECK(src<>dst));
    CREATE VIEW evidence AS SELECT l.id,d.filename,d.doc,d.visit,d.station,d.parent,d.serial,a.code first_code,a.label first_label,a.stage first_stage,a.pg first_page,a.ln first_line,a.excerpt first_text,l.relation,b.code second_code,b.label second_label,b.stage second_stage,b.pg second_page,b.ln second_line,b.excerpt second_text,l.basis,l.decision,d.warnings,a.flags first_flags,b.flags second_flags,a.review a_review,b.review b_review,l.note
    FROM links l JOIN documents d ON l.doc=d.doc JOIN mentions a ON a.id=l.src JOIN mentions b ON b.id=l.dst;
    CREATE VIEW verified AS SELECT * FROM evidence WHERE decision='approved' AND a_review='approved' AND b_review='approved' AND length(visit)>0 AND length(station)>0 AND length(parent)>0 AND length(serial)>0;
    CREATE VIEW performed_material AS SELECT DISTINCT d.visit,d.parent,m.label material,m.qty,m.id,m.pg,m.ln FROM documents d JOIN mentions m USING(doc) WHERE m.kind='material' AND m.stage='performed' AND m.review='approved' AND d.visit IS NOT NULL AND m.qty>0;
    """)
    groups={}
    for r in data:
        doc=r['document']
        d.execute('insert or ignore into documents(doc,filename,warnings) values(?,?,?)',(doc,r['filename'],r['source_warnings']))
        d.execute('insert into mentions values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',(r['key'],doc,r['page'],r['line'],r['code'],r['category'],r['label'],r['stage'],r['assertion'],r['quantity'],subject(r),r['evidence'],r['flags'],r['review'],r['rule_version']))
        if r['review']!='rejected' and r['code']!='UNMAPPED':groups.setdefault(doc,[]).append(r)
    for doc,rs in groups.items():
        def link(a,b,rel,basis):
            d.execute('insert into links(doc,src,dst,relation,basis) values(?,?,?,?,?)',(doc,a['key'],b['key'],rel,basis))
        for a,b in itertools.permutations(rs,2):
            if a['page']!=b['page'] or abs(a['line']-b['line'])>14:continue
            if a['assertion'] not in ('stated','as_read') or b['assertion'] not in ('stated','as_read'):continue
            same=subject(a) and subject(a)==subject(b)
            if a['category']=='finding' and a['stage']=='inspection':
                if b['category']=='action' and b['stage'] in ('proposed','performed') and (same or (a['line']==b['line'] and a['clause']==b['clause'])):
                    link(a,b,'finding_with_'+b['stage']+'_action','same clause' if a['clause']==b['clause'] else 'shared subject')
                if b['category']=='material' and b['stage']=='proposed' and subject(a) and re.search(r'\b'+re.escape(subject(a))+r'\b',b['clause'],re.I):
                    link(a,b,'possible_material_for_finding','shared wording only')
            if a['stage']=='proposed' and b['stage']=='performed' and same and a['category']==b['category'] and a['code']==b['code']:
                link(a,b,'proposal_to_performance','matching material identifier' if a['category']=='material' else 'matching subject and action')
    d.commit()
    assert d.execute('pragma integrity_check').fetchone()[0]=='ok' and not d.execute('pragma foreign_key_check').fetchall()
    with sqlite3.connect(file) as target:d.backup(target)
    d.close()
    export(dest)
def export(dest):
    d=connect(Path(dest)/'graph.sqlite')
    for name in ('evidence','verified','performed_material'):
        cur=d.execute('select * from '+name)
        with (Path(dest)/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.writer(f);w.writerow([c[0] for c in cur.description])
            for row in cur:w.writerow(["'"+x if isinstance(x,str) and x.lstrip().startswith(('=','+','-','@')) else x for x in row])
    for name in ('documents','mentions','links','verified'):
        print(name,d.execute('select count(*) from '+name).fetchone()[0])
    d.close()
if __name__=='__main__':build(sys.argv[1],sys.argv[2])
