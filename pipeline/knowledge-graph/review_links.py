from graph import connect,export,Path,sys
def review(folder):
    db=Path(folder)/'graph.sqlite'
    if not db.exists():raise FileNotFoundError(db)
    d=connect(db)
    user=input('Reviewer initials: ').strip()
    if not user:return
    for doc in list(d.execute('select * from documents where visit is null')):
        print(doc['filename'],doc['warnings'])
        for r in d.execute("select pg,ln,code,label,review from mentions where doc=? and kind='identity'",(doc['doc'],)):print(*r)
        print('Verify the PDF and resolve identifiers. Skip if it contains multiple visits or remains ambiguous.')
        fields=input('One confirmed visit only. Enter visit ID | station | part | serial or press Enter to skip: ').split('|')
        if len(fields)!=4 or not all(v.strip() for v in fields):continue
        v,s,p,n=[x.strip() for x in fields]
        if d.execute('select 1 from documents where visit=? and (station<>? or parent<>? or serial<>?)',(v,s,p,n)).fetchone():
            print('Conflicting visit. Skipped.');continue
        with d:d.execute('update documents set visit=?,station=?,parent=?,serial=?,reviewer=? where doc=?',(v,s,p,n,user,doc['doc']))
    for r in list(d.execute("select * from evidence where decision='hold' and visit is not null")):
        print(r['filename'],r['visit'],r['relation'],r['basis'])
        for side in ['first','second']:
            print(r[side+'_page'],r[side+'_line'],r[side+'_text'],r[side+'_flags'])
        if r['a_review']!='approved' or r['b_review']!='approved':
            print('Review both mentions upstream first. Rebuild in a new folder.');continue
        answer=input('Confirm relation against original PDF [a]pprove [r]eject [s]kip: ').lower().strip()
        if answer not in ('a','r'):continue
        note=input('Record source justification: ').strip()
        if note:
            with d:d.execute("update links set decision=?,reviewer=?,note=?,reviewed_at=current_timestamp where id=?",('approved' if answer=='a' else 'rejected',user,note,r['id']))
    d.close();export(folder)
if __name__=='__main__':review(sys.argv[1])
