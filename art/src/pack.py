"""Trims the renders, writes art/*.webp and art/manifest.js."""
import os,json,glob,hashlib,numpy as np
from PIL import Image
RAW=os.environ.get('RAW','/tmp/w/raw'); OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); M={}; tot=0
for f in sorted(glob.glob(RAW+'/*.json')):
    k=os.path.basename(f)[:-5]
    if not os.path.exists(f'{RAW}/{k}.png'): continue
    r=json.load(open(f)); im=Image.open(f'{RAW}/{k}.png'); W,H=im.size; n=None
    if im.mode!='RGB': im=im.convert('RGBA')
    if os.path.exists(f'{RAW}/{k}_n.png'):
        a=np.asarray(Image.open(f'{RAW}/{k}_n.png').convert('RGB')).astype(np.float32); a=np.clip(a-6,0,255)*255/249; al=a.max(2)
        if al.max()>24: q=np.maximum(al,1)[...,None]; n=Image.fromarray(np.dstack([np.clip(a/q*255,0,255),al]).astype(np.uint8),'RGBA')
    if im.mode=='RGBA' and k[0] not in 'gtwk':
        b=im.getchannel('A').point(lambda v:255 if v>3 else 0).getbbox(); b=(b[0]//2*2,b[1]//2*2,min(W,b[2]+1),min(H,b[3]+1)); sx=(r[2]-r[0])/W; sz=(r[3]-r[1])/H; r=[r[0]+b[0]*sx,r[3]-b[3]*sz,r[0]+b[2]*sx,r[3]-b[1]*sz]; im=im.crop(b)
        if n: n=n.resize((W,H),Image.BILINEAR).crop(b); n=n.resize((max(1,n.width//2),max(1,n.height//2)),Image.BILINEAR)
    im.save(f'{OUT}/{k}.webp',quality=86 if im.mode=='RGBA' else 84,method=5,alpha_quality=90); tot+=os.path.getsize(f'{OUT}/{k}.webp')
    if n: n.save(f'{OUT}/{k}_n.webp',quality=78,method=5,alpha_quality=80); tot+=os.path.getsize(f'{OUT}/{k}_n.webp')
    M[k]=[*[round(v,3) for v in r],im.width,im.height,1 if n else 0]
h=hashlib.md5(b''.join(open(x,'rb').read() for x in sorted(glob.glob(OUT+'/*.webp')))).hexdigest()[:8]
open(OUT+'/manifest.js','w').write(f"// written by art/src/pack.py: [x0, z0, x1, z1 in metres, width, height in px, has a night picture]\nexport const VER = '{h}';\nexport const ART = {json.dumps(M,separators=(',',':'))};\n"); print(len(M),'pictures',round(tot/1e6,1),'MB')
