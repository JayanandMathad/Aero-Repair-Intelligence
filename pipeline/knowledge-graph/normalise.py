"""ARI terminology review. Python 3.10+, standard library."""
import csv,sqlite3,re,sys,hashlib,unicodedata
from pathlib import Path
from collections import Counter
from difflib import SequenceMatcher
home=Path(__file__).resolve().parent
vocab=home/'vocabulary.tsv'
version='1.0-'+hashlib.sha256(vocab.read_bytes()).hexdigest()[:10]
with vocab.open(encoding='utf8') as f:
    rules=[(r['code'],r['category'],r['label'],re.compile(r'\b(?:'+r['pattern']+r')\b',re.I)) for r in csv.DictReader(f,delimiter='\t')]
def clean(s):return ' '.join(unicodedata.normalize('NFC',s).split())
def classify(kind,stage,subject,raw):
    s=clean(raw)
    if kind=='identity':
        yield ('ID_'+subject.upper(),'identity',s,stage,'as_read','','',s,'')
        return
    if kind=='material':
        match=re.fullmatch(r'(\d+)\s*\|\s*(.+)',s)
        qty=int(match[1]) if match and int(match[1]) else None
        yield ('MATERIAL','material',clean(subject),stage,'as_read','',qty,s,'' if qty else 'check quantity')
        return
    found=False
    for clause in re.split(r'[.;!?]+\s+|\s+(?:but|however|whereas)\s+|,\s*',s,flags=re.I):
        hits=[]
        for code,cat,label,rx in rules:
            for m in rx.finditer(clause):
                if any(m.start()<end and m.end()>start for start,end,*_ in hits):continue
                hits.append((m.start(),m.end(),code,cat,label))
        for start,end,code,cat,label in sorted(hits):
            found=True
            before=clause[:start].lower()
            after=clause[end:].lower()
            def has(pattern):return bool(re.search(pattern,clause,re.I))
            neg=bool(re.search(r'\b(?:no|without|denies|absent|negative for|not)\b(?:\s+[\w-]+){0,4}\s*$',before) or re.match(r'\s+(?:was |is |were )?(?:absent|negative|not (?:detected|observed|found|present|required|performed|seen|evident))\b',after))
            unsure=has(r'\b(?:possible|suspect(?:ed)?|potential|indication|may|might|unconfirmed|cannot (?:be )?exclude[d]?|cannot (?:be )?rule[d]? out|not ruled out|not confirmed|not excluded|not established)\b')
            conditional=has(r'\b(?:if|unless|subject to|conditional|pending)\b')
            status='uncertain' if unsure else 'conditional' if conditional else 'negated' if neg else 'stated'
            phase=stage;flags=[]
            if kind=='request':phase='reported';status='reported' if status=='stated' else status
            elif kind=='outcome':cat='outcome';phase='disposition'
            elif cat=='test':
                phase='final' if has(r'\bfinal\b') else 'initial' if has(r'\binitial\b') else 'unspecified'
            elif cat=='action':
                proposed=has(r'\b(?:required|requires?|recommended|proposed|must|need|needs|should|to be|pending|planned|shall)\b')
                phase='proposed' if proposed else 'performed' if re.search('ed$',clause[start:end],re.I) else 'unspecified'
                if status!='stated':phase='unconfirmed'
                if phase=='unspecified':flags.append('action stage unclear')
            elif cat=='finding':phase='inspection'
            if len(hits)>1 and (neg or unsure or conditional or has(r'\bno\b')): flags.append('check qualifier scope')
            if status in ('conditional','uncertain'):flags.append('check qualifier')
            severity=re.search(r'\b(minor|slight|moderate|severe|heavy|excessive)\b',clause,re.I)
            if severity and len(hits)>1:flags.append('check severity scope')
            yield code,cat,label,phase,status,severity[0].lower() if severity and len(hits)==1 else '',None,clause,'; '.join(flags)
    if not found:yield 'UNMAPPED',kind,'Manual coding needed',stage,'unknown','',None,s,'unmapped text'
def main(src,out):
    if (out/'standard.sqlite').exists():raise SystemExit('Choose a fresh output folder to protect earlier reviews.')
    out.mkdir(parents=True,exist_ok=True)
    source=sqlite3.connect(src.resolve().as_uri()+'?mode=ro',uri=True)
    d=sqlite3.connect(':memory:')
    d.executescript("""CREATE TABLE observations(key TEXT PRIMARY KEY,document TEXT,filename TEXT,page INTEGER,line INTEGER,source_kind TEXT,source_stage TEXT,source_subject TEXT,source_detail TEXT,evidence TEXT,code TEXT,category TEXT,label TEXT,stage TEXT,assertion TEXT,severity TEXT,quantity INTEGER,clause TEXT,flags TEXT,source_warnings TEXT,rule_version TEXT,review TEXT DEFAULT 'hold' CHECK(review IN ('hold','approved','rejected')));
    CREATE VIEW approved_findings AS SELECT * FROM observations WHERE review='approved' AND category='finding' AND assertion='stated' AND stage='inspection' AND code!='UNMAPPED';""")
    seen={};n=0
    for doc,name,page,line,kind,stage,sub,raw,ev,notes in source.execute('select id,filename,page,line,kind,stage,subject,detail,evidence,notes from candidates join files using(id) order by id,page,line'):
        n+=1
        for seq,t in enumerate(classify(kind,stage,sub,raw)):
            key=f'{doc}:{page}:{line}:{n}:{seq}'
            code,cat,label,phase,status,sev,qty,clause,flag=t
            idx=(doc,page,code,phase,status,label)
            if idx in seen and SequenceMatcher(None,seen[idx].lower(),clause.lower()).ratio()>.72:
                flag+=' possible duplicate'
            seen[idx]=clause
            values=[key,doc,name,page,line,kind,stage,sub,raw,ev,code,cat,label,phase,status,sev,qty or None,clause,flag.strip(),notes,version,'hold']
            d.execute('insert into observations values('+','.join('?'*len(values))+')',values)
    source.close();d.commit()
    assert d.execute('pragma integrity_check').fetchone()==('ok',)
    assert d.execute('select count(*) from approved_findings').fetchone()==(0,)
    with sqlite3.connect(out/'standard.sqlite') as dest:d.backup(dest)
    for filename,sql in [('review','select * from observations'),('counts','select code,category,stage,assertion,count(*) as candidate_mentions,count(distinct document) as documents from observations group by 1,2,3,4')]:
        cur=d.execute(sql)
        with (out/(filename+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.writer(f);w.writerow([c[0] for c in cur.description])
            for row in cur:w.writerow([("'"+v if isinstance(v,str) and v.lstrip().startswith(('=','-','+','@')) else v) for v in row])
    print(n,'inputs',d.execute('select count(*),sum(code="UNMAPPED"),sum(flags like "%duplicate%") from observations').fetchone(),'mentions / unmapped / possible duplicates')
if __name__=='__main__':
    main(Path(sys.argv[1]) if len(sys.argv)>1 else home/'demo/ARI-stage.sqlite',Path(sys.argv[2]) if len(sys.argv)>2 else home/'standard-output')
