"""Artificial two-period example with deliberately planted patterns."""
import sqlite3
from pathlib import Path
from discover import analyse,write
from datetime import date
def generate(folder):
    folder=Path(folder);folder.mkdir(exist_ok=False)
    d=sqlite3.connect(folder/'graph.sqlite')
    d.executescript(Path(__file__).with_name('schema.sql').read_text())
    dates=[]
    for period in (0,1):
        for i in range(60):
            v=f'SIM-{period}-{i:03}'
            doc='fictional-'+v
            dates.append([v,date(2024+period,1+i%12,1+i%25)])
            d.execute('insert into documents values(?,?,?,?,?,?,?,?)',(doc,v+'.txt','Fictional example',v,'S'+str(i%3),'DEMO-01',f'X{i:04}','fixture'))
            def event(code,kind,stage,status='stated',label=None,review='approved'):
                global idx
                idx+=1
                excerpt='Invented example '+stage+' '+str(label or code)
                d.execute('insert into mentions values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',(str(idx),doc,1,idx,code,kind,label or code,stage,status,1 if kind=='material' else None,'',excerpt,'',review,'example'))
            event('REPAIR','outcome','disposition')
            if i<12+period*6:
                event('WEAR','finding','inspection')
                event('WEAR','finding','inspection') # duplicate
            if i%5==1:event('CORROSION','finding','inspection')
            if i<12+period*6 or i>=56:event('MATERIAL','material','proposed','as_read','KIT-7')
            if i<10+period*4 or i>=56:event('MATERIAL','material','performed','as_read','KIT-7')
            event('CRACK','finding','inspection','negated')
            event('DAMAGE','finding','inspection','uncertain')
            event('LEAK','finding','reported','reported')
            event('SCRATCH','finding','inspection',review='hold')
    d.commit();d.close()
    write(folder/'dates.csv','visit visit_date',dates)
    analyse(folder/'graph.sqlite',folder/'results',folder/'dates.csv')
idx=0
if __name__=='__main__':generate('fictional-demo')
