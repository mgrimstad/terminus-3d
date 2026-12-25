"""python3 art/src/build.py [pattern ...] : renders the models to art/raw (PNG), skipping what is there; --force redoes."""
import sys,os,re,json,time; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
from items import *
import kit
RAW=os.environ.get('RAW','/tmp/w/raw'); os.makedirs(RAW,exist_ok=True); a=[x for x in sys.argv[1:] if x[0]!='-']; force='--force' in sys.argv; q=float(os.environ.get('Q','1'))
part=next((x[7:] for x in sys.argv if x.startswith('--part=')),None); keys=[k for k in ITEMS if not a or any(re.search(p,k) for p in a)]
if part: i,n=map(int,part.split('/')); keys=keys[i::n]
setup(); bpy.context.scene.render.threads_mode='FIXED'; bpy.context.scene.render.threads=1 if part else 2
for k in keys:
    o=f'{RAW}/{k}'
    if os.path.exists(o+'.json') and not force: continue
    t=time.time(); I=ITEMS[k]; reset()
    try: I['fn'](); r=render(o,I['ppm']*q,I['yaw'],I['pitch'],I['mode'],samples=max(8,int(I['samples']*q)),maxpx=I['maxpx'])
    except Exception as e: print('FAIL',k,repr(e),flush=True); import traceback; traceback.print_exc(); continue
    json.dump(r,open(o+'.json','w')); print('ok',k,round(time.time()-t,1),flush=True)
