import subprocess,sys,csv
from pathlib import Path
import numpy as np
from concurrent.futures import ThreadPoolExecutor
root=Path(__file__).parent
def run(seed):
    line=subprocess.check_output([sys.executable,str(root/'run.py'),str(seed)],text=True).split('CHECK')[-1]
    return list(map(float,line.split()))
with ThreadPoolExecutor(4) as pool: a=np.array(list(pool.map(run,range(52001,52021))))
with (root/'replications.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['seed','A','B','C','D']);w.writerows(a)
for i,j in [(2,1),(3,1),(4,3),(4,1)]:
    x=a[:,i]-a[:,j];d=2.093*x.std(ddof=1)/np.sqrt(len(x))
    print(i,j,x.mean(),x.mean()-d,x.mean()+d,sum(x>0))
