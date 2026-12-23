"""perf.py nivel: objetos visibles y sobredibujo por escena (16:9 y 20:9)."""
import subprocess,sys,re
from concurrent.futures import ThreadPoolExecutor
lvl=sys.argv[1]; B=60/126
SEC=[('S1',0,32),('S2',32,64),('S3',64,96),('S4',96,128),('S5',128,160),('S6',160,192),('S7',192,224),('S8',224,240),('S9',240,256),('S10',256,264),('R1',264,268),('R2',268,272),('R3',272,276),('R4',276,280),('R5',280,288),('S11',288,320)]
def run(a):
    w,h,k=a; T=[round(i*.5+.13+k*.25,3) for i in range(302)]
    e=subprocess.run(['./gdsim','--level',lvl,'--times',','.join(map(str,T)),'--w',str(w),'--h',str(h),'--stats','--noshader'],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,text=True).stderr
    return (w,h),[(float(m[0]),int(m[1]),float(m[2]),float(m[3])) for m in re.findall(r'T ([\d.]+) items (\d+) add \d+ over ([\d.]+) addover ([\d.]+)',e)]
R={}
with ThreadPoolExecutor(2) as ex:
    for k,v in ex.map(run,[(640,360,0),(800,360,0),(640,360,1),(800,360,1)] if len(sys.argv)<3 else [(800,360,0),(800,360,1)]): R.setdefault(k,[]).extend(v)
for k,v in R.items():
    print(k); 
    g=lambda i,a,b:max((q[i],q[0]) for q in v if a*B<=q[0]<b*B)
    print('  '+'  '.join('%s: %d@%.1f/%.0fx@%.1f'%((n,)+g(1,a,b)+g(2,a,b)) for n,a,b in SEC))
    print('   peores objetos',sorted([(q[1],q[0]) for q in v],reverse=True)[:5],'peores sobredibujo',sorted([(q[2],q[0]) for q in v],reverse=True)[:6])
