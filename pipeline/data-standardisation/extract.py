"""Local inspection report staging. No calls to online services."""
from difflib import SequenceMatcher
import csv,os,re,sys,sqlite3,hashlib,subprocess,shutil,html
from pathlib import Path
import pymupdf as pdf
os.environ.setdefault('OMP_THREAD_LIMIT','1')
def read_page(page):
    txt=page.get_text(sort=True)
    if len(re.sub(r'\W','',txt))>60 and not any(abs(b[2]-b[0])*abs(b[3]-b[1])>.55*page.rect.get_area() for b in page.get_image_info() for b in [b['bbox']]):
        return 'text',txt
    exe=shutil.which('tesseract') or str(Path(os.getenv('ProgramFiles','C:/Program Files'))/'Tesseract-OCR/tesseract.exe')
    scale=min(2.0,2600/max(page.rect.width,page.rect.height))
    def ocr(rot,mode):
        image=page.get_pixmap(matrix=pdf.Matrix(scale,scale).prerotate(rot),alpha=False).tobytes('png')
        return subprocess.run([exe,'stdin','stdout','--psm',str(mode)],input=image,capture_output=True,timeout=60).stdout.decode(errors='replace')
    try:
        m=re.search(r'Rotate: (\d+)',ocr(0,0));rot=int(m[1]) if m else 0
        res=ocr(rot,6)
        if rot in (90,270) and not re.search('certificate|workshop|findings|inspection',res,re.I):
            other=ocr(360-rot,6)
            if re.search('certificate|workshop|findings|inspection',other,re.I):rot,res=360-rot,other
        return 'ocr '+str(rot),res if res.strip() else txt
    except (OSError,subprocess.TimeoutExpired):return 'OCR unavailable',txt
def parse(txt):
    rows=[];phase='inspection';pending=False
    for num,line in enumerate(txt.splitlines(),1):
        s=line.strip(' |')
        if not s:continue
        def add(kind,stage,subject,value):
            value=value.strip(' |')
            if value and not any(r[:4]==(kind,stage,subject,value) for r in rows):
                rows.append((kind,stage,subject,value,num,s))
        for key,pat in [('part',r'\b(?:P/N|Part\s*(?:No\.?|Number))\s*[:#]\s*([A-Z0-9][A-Z0-9./-]+)'),('serial',r'\b(?:S/N|Serial\s*(?:No\.?|Number))\s*[:#]\s*([A-Z0-9.-]+(?: +\d+)?)'),('order',r'(?:Cust RO#|Work Order|Our Ref No)\s*:\s*([A-Z0-9/-]+)')]:
            m=re.search(pat,s,re.I)
            if m:add('identity','header',key,m[1])
        if pending:
            m=re.search(r'\b([A-Z0-9]{4,}-[A-Z0-9]+)\s+(\d{5,})\b',s,re.I)
            if m:
                for key,val in zip(('part','serial'),m.groups()):add('identity','header',key,val)
            pending=False
        if 'as rec' in s.lower() and 'seria' in s.lower():pending=True
        m=re.search(r'\b([A-Z0-9-]{5,})\s+\d\s+(\d{4,})\s+.{0,2}(?:REPAIRED|OVERHAULED)',s,re.I)
        if m:
            for key,val in zip(('part','serial'),m.groups()):add('identity','certificate',key,val)
        m=re.match(r'(?:Reason (?:Removed|for Removal)|Complaint)\s*:\s*(.+)',s,re.I)
        if m:add('request','intake','reason',m[1]);continue
        m=re.match(r'(?:Service Performed|Disposition)\s*:\s*(.+)',s,re.I)
        if m:add('outcome','reported','disposition',m[1]);continue
        m=re.match(r'(Required|Replaced)\s*\|\s*([^|]+)\|\s*(\d+)\s*\|\s*(.+)',s,re.I)
        if m:add('material','proposed' if m[1].lower()=='required' else 'performed',m[2].strip(),m[3]+' | '+m[4]);continue
        if re.search(r'\b(?:corrective action|action|work performed)\b',s,re.I):phase='performed'
        if re.match(r'(?:inspection )?findings\b',s,re.I):phase='inspection'
        if re.search(r'failed functional test|initial test.*fail|final test.*pass',s,re.I):add('test',phase,'test',s)
        elif re.search(r'\b(replaced|reassembled|repaired|overhauled|cleaned|recoated|descaled)\b',s,re.I) and not re.search(r'\b(to be|must be|should be|requires?)\b',s,re.I) and not re.search('certificate|status|condition repaired|service performed|overhauled:|\\d{4,}',s,re.I):
            add('action','performed','work',s)
        elif re.search('worn|corro|leak|contaminat|damage|inop|crack|discrepanc|found unit|requires replacement|findings?: .+',s,re.I):
            if not s.upper().endswith(':'):add('finding','inspection','observation',s)
    return rows
def main(folder,out):
    out.mkdir(parents=True,exist_ok=True)
    db=sqlite3.connect(out/'ARI-stage.sqlite')
    db.executescript("""PRAGMA foreign_keys=ON;
    CREATE TABLE IF NOT EXISTS files(id TEXT PRIMARY KEY,filename TEXT,notes TEXT);
    CREATE TABLE IF NOT EXISTS pages(id TEXT REFERENCES files,page INTEGER,method TEXT,raw_text TEXT,PRIMARY KEY(id,page));
    CREATE TABLE IF NOT EXISTS candidates(id TEXT,page INTEGER,kind TEXT,stage TEXT,subject TEXT,detail TEXT,line INTEGER,evidence TEXT,FOREIGN KEY(id,page) REFERENCES pages);
    """)
    for path in sorted(folder.iterdir()):
        if path.suffix.lower()!='.pdf':continue
        data=path.read_bytes();key=hashlib.sha256(data).hexdigest()
        if db.execute('select 1 from files where id=?',(key,)).fetchone():continue
        flags=set();ids={'part':set(),'serial':set()}
        try:
            with db,pdf.open(stream=data,filetype='pdf') as doc:
                if doc.needs_pass or not len(doc):raise ValueError('locked or empty')
                db.execute('insert into files values(?,?,?)',(key,path.name,''))
                for n,p in enumerate(doc,1):
                    method,txt=read_page(p);rows=parse(txt)
                    db.execute('insert into pages values(?,?,?,?)',(key,n,method,txt))
                    if method!='text':flags.add(method)
                    for z,row in enumerate(rows):
                        if any(row[:3]==prev[:3] and len(row[3])>18 and SequenceMatcher(None,row[3],prev[3]).ratio()>.72 for prev in rows[:z]):
                            flags.add('possible duplicate')
                    if not rows:flags.add('page without recognised fields')
                    for row in rows:
                        if row[2] in ids:ids[row[2]].add(row[3])
                        db.execute('insert into candidates values(?,?,?,?,?,?,?,?)',(key,n,*row))
                for k,v in ids.items():
                    if len(v)!=1:flags.add(k+(' conflict' if v else ' missing'))
                db.execute('update files set notes=? where id=?',('Review required. '+', '.join(sorted(flags)),key))
        except Exception as exc:print('Skipped',path.name,str(exc));continue
    for name,query in [('review','select filename,notes,page,kind,stage,subject,detail,line,evidence,id from candidates join files using(id) order by filename,page,line'),('files','select * from files')]:
        cur=db.execute(query)
        with (out/(name+'.csv')).open('w',newline='',encoding='utf-8-sig') as f:
            w=csv.writer(f);w.writerow([c[0] for c in cur.description])
            for row in cur:w.writerow([("'"+v if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) else v) for v in row])
    print('Files / candidates',db.execute('select (select count(*) from files),count(*) from candidates').fetchone())
    db.close()
if __name__=='__main__':main(Path(sys.argv[1] if len(sys.argv)>1 else 'inbox'),Path(sys.argv[2] if len(sys.argv)>2 else 'output'))
