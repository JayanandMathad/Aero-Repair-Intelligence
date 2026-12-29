"""ARI Stage 5. Python 3.10+ standard library."""
from collections import defaultdict,Counter
from itertools import permutations
from datetime import date
from pathlib import Path
import csv,sqlite3,sys

def write(path,header,rows):
    with path.open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(header.split())
        for row in rows:w.writerow(["'"+v if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) else v for v in row])
def analyse(src,out,calendar=None):
    out=Path(out);out.mkdir(parents=True,exist_ok=False)
    db=sqlite3.connect(Path(src).resolve().as_uri()+'?mode=ro',uri=True)
    db.row_factory=sqlite3.Row
    dates={};visits={};sets=defaultdict(set);trace=[]
    if calendar:
        with open(calendar,encoding='utf-8-sig',newline='') as f:
            for r in csv.DictReader(f):
                v=r['visit']
                if v in dates:raise ValueError('Duplicate visit in date file')
                dates[v]=date.fromisoformat(r['visit_date']) if r['visit_date'] else None
    for d in db.execute('select * from documents'):
        if not all((d[k] or '').strip() for k in ('visit','parent','serial','station','reviewer')):continue
        v=d['visit'];identity=(d['parent'],d['serial'],d['station'])
        if v in visits and visits[v]!=identity:raise ValueError('Conflicting identity for '+v)
        visits[v]=identity
    q="""SELECT m.*,d.visit,d.filename FROM mentions m JOIN documents d USING(doc)
    WHERE m.review='approved' AND m.code!='UNMAPPED' ORDER BY d.visit,m.pg,m.ln"""
    for r in db.execute(q):
        v=r['visit'];kind,stage,status=r['kind'],r['stage'],r['assertion']
        if v not in visits:continue
        if kind=='finding' and stage=='inspection' and status=='stated':tag='finding/'+r['code']
        elif kind=='material' and stage in ('proposed','performed') and status in ('stated','as_read') and r['label'].strip():tag=stage+'_part/'+r['label']
        elif kind=='action' and stage in ('proposed','performed') and status=='stated':tag=stage+'_work/'+r['code']
        elif kind=='test' and status=='stated':tag='test/'+stage+'/'+r['code']
        elif kind=='outcome' and status=='stated':tag='outcome/'+r['code']
        else:continue
        sets[v].add(tag);trace.append([v,*visits[v],dates.get(v),tag,r['filename'],r['pg'],r['ln'],r['id'],r['excerpt']])
    write(out/'evidence.csv','visit parent serial station date event file page line mention excerpt',trace)
    confirmed=[tuple(r) for r in db.execute('select visit,relation,first_code,second_code,filename,first_page,first_line,second_page,second_line from verified') if r[0] in visits]
    write(out/'reviewed_links.csv','visit relationship first second file page1 line1 page2 line2',confirmed)
    audit={t:db.execute('select count(*) from '+t).fetchone()[0] for t in ['documents','mentions','links','verified']}
    audit.update(held_mentions=db.execute("select count(*) from mentions where review='hold'").fetchone()[0],identified_visits=len(visits),eligible_visits=len(sets),dated_eligible=sum(bool(dates.get(v)) for v in sets))
    db.close()
    write(out/'date_template.csv','visit visit_date',[[v,dates.get(v)] for v in sorted(visits)])
    freq=[];assoc=[];trend=[];seq=[];edges=[]
    for parent in sorted({p for p,_,_ in visits.values()}):
        ids=[v for v in sets if visits[v][0]==parent]
        if not ids:continue
        counts=Counter(t for v in ids for t in sets[v])
        pairs=Counter(pair for v in ids for pair in permutations(sets[v],2))
        n=len(ids)
        for t,k in sorted(counts.items()):freq.append([parent,t,k,n,k/n])
        for (a,b),k in sorted(pairs.items()):
            assoc.append([parent,a,b,k,n,counts[a],counts[b],k/n,k/counts[a],k*n/(counts[a]*counts[b])])
        years=sorted({dates[v].year for v in ids if dates.get(v)})
        prior={}
        for y in years:
            group=[v for v in ids if dates.get(v) and dates[v].year==y]
            for t in sorted(counts):
                c=sum(t in sets[v] for v in group);rate=c/len(group)
                trend.append([parent,t,y,c,len(group),rate,round(100*(rate-prior[t]),5) if t in prior else None]);prior[t]=rate
        serials=defaultdict(list)
        for v,(p,s,_) in visits.items():
            if p==parent:serials[s].append(v)
        denom=Counter();trans=Counter()
        for serial,vs in serials.items():
            if len(vs)<2:continue
            if any(not dates.get(v) or v not in sets for v in vs) or len({dates.get(v) for v in vs})!=len(vs):
                audit['ambiguous_histories_skipped']=audit.get('ambiguous_histories_skipped',0)+1;continue
            vs.sort(key=dates.get)
            for x,y in zip(vs,vs[1:]):
                edges.append([parent,serial,x,y,(dates[y]-dates[x]).days])
                for a in sets[x]:
                    if not a.startswith('finding/'):continue
                    denom[a]+=1
                    for b in sets[y]:
                        if b.startswith('finding/'):trans[a,b]+=1
        for (a,b),k in sorted(trans.items()):seq.append([parent,a,b,k,denom[a],k/denom[a]])
    for name,h,rows in [
        ('frequency','parent event visits eligible_visits share',freq),
        ('associations','parent A B both eligible_visits A_visits B_visits support confidence lift',assoc),
        ('annual','parent event year mentions_by_visit dated_visits share change_pp',trend),
        ('sequence','parent first_finding next_finding pairs eligible_origins share',seq),
        ('successive_visits','parent serial earlier later days',edges)]:write(out/(name+'.csv'),h,rows)
    audit.update(visit_pairs=len(edges),frequency_rows=len(freq),association_rows=len(assoc),annual_rows=len(trend),sequence_rows=len(seq))
    write(out/'audit.csv','measure count',sorted(audit.items()))
    print(audit)
if __name__=='__main__':analyse(*sys.argv[1:])
