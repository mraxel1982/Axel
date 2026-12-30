import subprocess,sys,re
from concurrent.futures import ThreadPoolExecutor
B=60/126; SEC=[('S1',0,32),('S2',32,64),('S3',64,96),('S4',96,128),('S5',128,160),('S6',160,192),('S7',192,224),('S8',224,240),('S9',240,256),('S10',256,264),('R1-5',264,288),('S11',288,320)]
def run(l):
    e=subprocess.run(['./gdsim','--level',l,'--t0','.5','--t1','151','--fps','2','--w','64','--h','36','--stats','--noshader'],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,text=True).stderr
    return [(float(a),int(b)) for a,b in re.findall(r'T ([\d.]+) .*?movidos (\d+)',e)]
with ThreadPoolExecutor(2) as ex: R=list(ex.map(run,['v8.txt','../v9/v9f.txt']))
for n,a,b in SEC: print(n,*['%8.0f'%(sum(m for t,m in r if a*B<t<=b*B and t>.6)/max(1,sum(1 for t,m in r if a*B<t<=b*B and t>.6))/120*2) for r in R], '  objetos movidos por paso (v8, v9)')
