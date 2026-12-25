"""Terminus 3D art kit. Real 3D models (built in code, metres), rendered with Blender Cycles into the game's pictures.
x = right on screen, y = away from the viewer, z = up. Look A, "Field station": off-white panels, real hardware, one sun."""
import bpy, math, random, os, json
from mathutils import Vector, Matrix
V=Vector; TAU=math.tau
S={}                       # material -> [verts, faces, smooth flags]
_xf=[Matrix.Identity(4)]
def reset():
    S.clear(); _xf[:]=[Matrix.Identity(4)]
class at:                  # with at(x,y,z,rot=deg about z, s=scale, tilt=deg about y):
    def __init__(s,x=0,y=0,z=0,rot=0,s_=1,tilt=0,pitch=0): s.m=Matrix.Translation((x,y,z))@Matrix.Rotation(math.radians(rot),4,'Z')@Matrix.Rotation(math.radians(tilt),4,'Y')@Matrix.Rotation(math.radians(pitch),4,'X')@Matrix.Scale(s_,4)
    def __enter__(s): _xf.append(_xf[-1]@s.m)
    def __exit__(s,*a): _xf.pop()
def add(mat,vs,fs,smooth=False):
    b=S.setdefault(mat,[[],[],[]]); n=len(b[0]); M=_xf[-1]
    b[0].extend([tuple(M@V(v)) for v in vs]); b[1].extend([tuple(i+n for i in f) for f in fs]); b[2].extend([smooth]*len(fs))
def box(mat,x,y,z,w,d,h):  # centred on x,y; bottom at z
    a,b,c,e=x-w/2,x+w/2,y-d/2,y+d/2
    add(mat,[(a,c,z),(b,c,z),(b,e,z),(a,e,z),(a,c,z+h),(b,c,z+h),(b,e,z+h),(a,e,z+h)],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def basis(d):
    d=V(d).normalized(); u=d.cross(V((0,0,1)) if abs(d.z)<.95 else V((1,0,0))).normalized(); return d,u,d.cross(u)
def rev(mat,p,d,prof,n=40,smooth=True):   # solid of revolution: prof = [(distance along axis, radius), ...]
    d,u,w=basis(d); p=V(p)
    for i in range(len(prof)-1):
        (a,ra),(b,rb)=prof[i],prof[i+1]; vs=[];
        for q in range(n):
            c,s=math.cos(q*TAU/n),math.sin(q*TAU/n); r=u*c+w*s; vs+= [p+d*a+r*ra,p+d*b+r*rb]
        add(mat,vs,[(2*q,2*((q+1)%n),2*((q+1)%n)+1,2*q+1) for q in range(n)],smooth)
def cyl(mat,p0,p1,r,r1=None,n=32,caps=True):
    p0,p1=V(p0),V(p1); L=(p1-p0).length
    if L<1e-6: return
    r1=r if r1 is None else r1; pr=[(0,r),(L,r1)]
    if caps: pr=[(0,0)]+pr+[(L,0)]
    rev(mat,p0,p1-p0,pr,n)
def rod(mat,p0,p1,r): cyl(mat,p0,p1,r,n=6,caps=False)
def sph(mat,c,r,n=40,cut=-1,sq=1):       # cut: -1 full, 0 upper half
    m=18; a0=-math.pi/2 if cut<=-1 else math.asin(cut); c=V(c); vs=[];fs=[]
    for i in range(m+1):
        a=a0+(math.pi/2-a0)*i/m
        for q in range(n): vs.append(c+V((math.cos(a)*math.cos(q*TAU/n)*r,math.cos(a)*math.sin(q*TAU/n)*r,math.sin(a)*r*sq)))
    for i in range(m):
        for q in range(n): fs.append((i*n+q,i*n+(q+1)%n,(i+1)*n+(q+1)%n,(i+1)*n+q))
    add(mat,vs,fs,True)
def tor(mat,c,d,R,r,n=64,m=8):
    d,u,w=basis(d); c=V(c); vs=[];fs=[]
    for i in range(n):
        a=i*TAU/n; o=u*math.cos(a)+w*math.sin(a)
        for j in range(m): b=j*TAU/m; vs.append(c+o*(R+r*math.cos(b))+d*(r*math.sin(b)))
    for i in range(n):
        for j in range(m): fs.append((i*m+j,((i+1)%n)*m+j,((i+1)%n)*m+(j+1)%m,i*m+(j+1)%m))
    add(mat,vs,fs,True)
def truss(p0,p1,w,mat='steel',seg=None,r=None,sides=4,w1=None):    # square lattice girder
    p0,p1=V(p0),V(p1); L=(p1-p0).length; d,u,v=basis(p1-p0); w1=w if w1 is None else w1
    seg=seg or max(1,round(L/w)); r=r or w*.05
    def c(i,f): W=w+(w1-w)*f; a,b=[(-1,-1),(1,-1),(1,1),(-1,1)][i%4]; return p0+d*(L*f)+u*(a*W/2)+v*(b*W/2)
    for i in range(4): rod(mat,c(i,0),c(i,1),r*1.5)
    for s in range(seg):
        for i in range(4):
            rod(mat,c(i,s/seg),c(i+1,(s+1)/seg),r) if (s+i)%2 else rod(mat,c(i+1,s/seg),c(i,(s+1)/seg),r)
            rod(mat,c(i,(s+1)/seg),c(i+1,(s+1)/seg),r)
def rail(p0,p1,h=1.1,mat='steel',step=1.5,r=.05):
    p0,p1=V(p0),V(p1); n=max(1,round((p1-p0).length/step)); z=V((0,0,1))
    for i in range(n+1): q=p0.lerp(p1,i/n); rod(mat,q,q+z*h,r)
    for f in(.5,1): rod(mat,p0+z*h*f,p1+z*h*f,r)
def dish(c,r,to=(.5,-.7,.5),mat='white',feed=True):
    d,u,w=basis(to); c=V(c); P=[(r*.34*(i/10)**2,r*i/10) for i in range(11)]
    rev(mat,c,d,P,48); rev('grey',c-d*r*.03,d,[(p[0],p[1]) for p in P],48); tor('steel',c+d*r*.34,d,r,r*.018,48,6)
    if feed:
        f=c+d*r*.85
        for q in range(3): a=q*TAU/3+.4; rod('steel',c+d*r*.3+(u*math.cos(a)+w*math.sin(a))*r*.93,f,r*.014)
        cyl('dark',f-d*r*.05,f+d*r*.1,r*.07,n=12)
def panel(c,w,h,tilt=35,mat='solar',yaw=0,cells=None):    # solar panel, tilted back, facing the viewer
    with at(*c,rot=yaw,pitch=0):
        t=math.radians(tilt)
        with at(0,0,0,pitch=-tilt) if False else at(0,0,0):
            u=V((1,0,0)); v=V((0,math.sin(math.radians(90-tilt)) if 0 else math.cos(t),math.sin(t))); quad(mat,V((0,0,0)),u*w,v*h,.12*min(1,h/2),cells)
def quad(mat,c,u,v,th=.08,cells=None,frame='steel'):      # framed flat panel, centred, spanned by u and v
    c,u,v=V(c),V(u),V(v); n=u.cross(v).normalized(); a=[c-u/2-v/2,c+u/2-v/2,c+u/2+v/2,c-u/2+v/2]
    add(mat,[p+n*th/2 for p in a]+[p-n*th/2 for p in a],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)])
    r=max(th*.35,.02)
    if frame:
        for i in range(4): rod(frame,a[i]+n*th*.6,a[(i+1)%4]+n*th*.6,r)
    if cells:
        nx,ny=cells
        for s in(1,-1):
            for i in range(1,nx): p=c-u/2+u*i/nx+n*s*th*.55; add('cellline',strip(p-v/2,p+v/2,u.normalized()*r*.35),[(0,1,2,3)])
            for i in range(1,ny): p=c-v/2+v*i/ny+n*s*th*.55; add('cellline',strip(p-u/2,p+u/2,v.normalized()*r*.35),[(0,1,2,3)])
def strip(a,b,w): return [a-w,b-w,b+w,a+w]
def wins(x,y,z,n,step,w=.9,h=.7,seed=0,lit=.65,mat='win'):  # a row of windows on a wall facing the viewer (y = wall face)
    R=random.Random(seed*77+n)
    for i in range(n):
        X=x+(i-(n-1)/2)*step; box('dark',X,y-.03,z-.08,w+.16,.08,h+.16); box(mat if R.random()<lit else 'winoff',X,y-.08,z,w,.06,h)
def lamp(x,y,h=7,arm=1):
    cyl('steel',(x,y,0),(x,y,h),.11,.07,8); box('steel',x,y,h,1.7*arm,.18,.14)
    for s in(-1,1): box('lamp',x+s*.55*arm,y,h-.09,.5*arm,.3,.09)
def mast(x,y,h,w=1.2,dishes=0,mat='steel'):
    truss((x,y,0),(x,y,h),w,mat,w1=w*.5,seg=max(3,round(h/w/1.1)),r=w*.04); rod(mat,(x,y,h),(x,y,h*1.16),w*.05); sph('beacon',(x,y,h*1.16),max(.16,w*.12),10)
    for i in range(dishes): dish((x-(.4 if i%2 else -.4)*w,y-w*.5,h*(.55+.2*i)),w*.65,((-.6 if i%2 else .7),-.7,.1))
def truck(x,y,s=1,d=1,load='white',L=5):
    with at(x,y,0,s_=s):
        box('dark',0,0,.55,L,1.7,.3)
        for i in(-.36,.0,.36):
            for q in(-1,1): cyl('rubber',(i*L-.0,q*.95-.2,.5),(i*L,q*.95+.2,.5),.5,n=20); cyl('steel',(i*L,q*.97-.24,.5),(i*L,q*.97+.24,.5),.2,n=10)
        box('white',d*L*.36,0,.85,L*.2,1.8,1.35); box('winoff',d*L*.40,-.02,1.45,L*.14,1.84,.5); box('head',d*L*.462,-.5,1.0,.06,.3,.2)
        if load: box(load,-d*L*.12,0,.85,L*.68,1.9,1.7); box('orange',-d*L*.12,0,1.15,L*.685,1.92,.16)
def cont(x,y,z,mat='white',w=6,h=2.6):
    box(mat,x,y,z,w,2.4,h)
    for i in range(int(w/.5)): box(mat,x-w/2+.25+i*.5,y-1.24,z+.12,.2,.1,h-.24)
def hall(x,y,w,d,h,mat='clad',stripe='orange',roof=True,win=0,door=True,seed=1,vents=3):   # industrial hall with ribs, parapet, windows, door
    box(mat,x,y,0,w,d,h); n=max(2,round(w/1.6)); f=y-d/2
    for i in range(n+1): box(mat,x-w/2+w*i/n,f-.08,0,.16,.2,h)
    for i in range(max(2,round(d/2))+1): box(mat,x+w/2+.08,f+d*i/max(2,round(d/2)),0,.2,.16,h); 
    if roof: box('dark',x,y,h,w+.3,d+.3,.3)
    if stripe: box(stripe,x,y,h*.86,w+.36,d+.36,min(.5,max(.18,h*.03)))
    if win: wins(x-w*.1,f-.1,h*.58,win,w*.8/win,min(1.1,w*.4/win),min(.8,h*.12),seed)
    if door: box('dark',x+w*.3,f-.08,0,min(3,w*.2),.2,min(3.2,h*.45)); box('lamp',x+w*.3,f-.35,min(3.2,h*.45)+.25,min(3,w*.2)*.7,.3,.1)
    R=random.Random(seed)
    for i in range(vents): vx=x-w*.36+w*.72*i/max(1,vents-1); s=min(1.6,w*.1); box('grey',vx,y+R.uniform(-.2,.2)*d,h+.3,s,s,s*.7); cyl('dark',(vx,y,h+.3+s*.7),(vx,y,h+.4+s*.7),s*.35,n=16)
def ball(x,y,r,z,mat='white',band=None,legs=8):    # spherical tank on legs
    sph(mat,(x,y,z),r)
    for q in range(legs): a=q*TAU/legs+.2; X,Y=x+math.cos(a)*r*.93,y+math.sin(a)*r*.93; cyl('grey',(X,Y,0),(X,Y,z+r*.1),r*.05,n=8); b=(q+1)*TAU/legs+.2; rod('steel',(X,Y,z*.2),(x+math.cos(b)*r*.93,y+math.sin(b)*r*.93,z*.8),r*.018)
    tor('steel',(x,y,z+r*.02),(0,0,1),r*1.02,r*.035)
    if band: rev(band,(x,y,z-r*.12),(0,0,1),[(0,r*1.004),(r*.10,r*1.006)],48)
    rail((x-r*.3,y-r*.3,z+r*.92),(x+r*.3,y-r*.3,z+r*.92),r*.2,r=r*.012); cyl('grey',(x,y,z+r*.95),(x,y,z+r*1.12),r*.12,n=12)
def tank(x,y,r,h,mat='white',band='orange',rings=None,z=0,top='dome'):   # upright tank
    cyl(mat,(x,y,z),(x,y,z+h),r,n=48); sph(mat,(x,y,z+h),r,cut=0,sq=.3) if top=='dome' else cyl('grey',(x,y,z+h),(x,y,z+h+.2),r*1.02)
    for i in range(1,rings or max(2,round(h/r/1.2))): tor('grey',(x,y,z+h*i/(rings or max(2,round(h/r/1.2)))),(0,0,1),r*1.0,r*.018,48,6)
    if band: rev(band,(x,y,z+h*.72),(0,0,1),[(0,r*1.008),(max(.15,h*.03),r*1.008)],48)
    for q in(-.18,.18): rod('steel',(x+q*r*.9,y-r*1.06,z),(x+q*r*.9,y-r*1.06,z+h),r*.015)
def can(x,y,z,L,r,mat='white',stripe='orange',win=0,seed=1,ends=True,greeb=True,saddle=False,rings=6,wmat='win'):  # pressure module lying along x, centred on x,y,z
    c=min(r*.35,L*.12); a=x-L/2; e=.62
    rev(mat,(a,y,z),(1,0,0),[(0,0),(0,r*e),(c,r),(L-c,r),(L,r*e),(L,0)],56)
    for i in range(rings): q=a+c+(L-2*c)*i/(rings-1); tor('seam',(q,y,z),(1,0,0),r*1.0,r*.012,56,6)
    if ends:
        for s in(0,1): X=a+(L if s else 0); rev('dark',(X-(.0 if s else r*.12),y,z),(1,0,0),[(0,0),(0,r*.6),(r*.12,r*.6),(r*.12,0)],40); tor('grey',(X,y,z),(1,0,0),r*.6,r*.05,40,8)
    if stripe: rev(stripe,(a+c+L*.05,y,z),(1,0,0),[(0,r*1.006),(max(.12,r*.12),r*1.006)],56)
    if win:
        for i in range(win):
            X=x-L*.02+(i-(win-1)/2)*min(L*.11,r*.62); an=math.radians(18); Y,Z=y-math.cos(an)*r,z+math.sin(an)*r
            cyl('dark',(X,Y+.05*r,Z),(X,Y-.05*r,Z+.0),r*.15,n=24); cyl(wmat if random.Random(seed*9+i).random()<.75 else 'winoff',(X,Y,Z),(X,Y-.062*r,Z),r*.105,n=24)
    if greeb:
        R=random.Random(seed*13+5)
        for i in range(int(6+L/r*3)):
            X=x+R.uniform(-.38,.38)*L; an=R.choice([-62,-45,-30,42,55,66,80]); an=math.radians(an); s=r*R.uniform(.07,.17); w=s*R.uniform(1,2.4)
            with at(X,y-math.cos(an)*r,z+math.sin(an)*r,pitch=math.degrees(an)*-1): box(R.choice([mat,mat,'grey','dark','foil']),0,0,-s*.4,w,s*.7,s*.8)
        for an in(50,-52): an=math.radians(an); Y,Z=y-math.cos(an)*r*1.05,z+math.sin(an)*r*1.05; rod('yellow' if an>0 else 'grey',(x-L*.32,Y,Z),(x+L*.32,Y,Z),r*.016)
    if saddle:
        for s in(-.3,.3): box('grey',x+s*L,y,0,r*.25,r*1.5,z-r*.7)
def bell(p,d,L,r0,r1,mat='nozzle',hot=False):
    P=[(L*(i/8),r0+(r1-r0)*(i/8)**.62) for i in range(9)]; rev(mat,p,d,P,28); rev('black',p,d,[(a,b*.96) for a,b in P],28); d=V(d).normalized(); tor('grey',V(p)+d*L*.45,d,r0+(r1-r0)*.6,r1*.03,28,5)
def rocks(n,x0,x1,y0,y1,s0,s1,seed=1,mat='rock'):
    R=random.Random(seed)
    for i in range(n):
        x,y=R.uniform(x0,x1),R.uniform(y0,y1); s=s0+(s1-s0)*R.random()**3; m=7; vs=[]
        for a,f in((0,1),(.45,.95),(.8,.55)):
            for q in range(m): rr=s*f*R.uniform(.7,1.15); vs.append((x+math.cos(q*TAU/m+a)*rr*1.25,y+math.sin(q*TAU/m+a)*rr,a*s*.85*R.uniform(.85,1.1)-.05*s))
        fs=[(j*m+q,j*m+(q+1)%m,(j+1)*m+(q+1)%m,(j+1)*m+q) for j in range(2) for q in range(m)]+[tuple(2*m+q for q in range(m))]; add(mat,vs,fs)
def ribdome(x,y,r,mat='white',ribs=20,rings=5,sq=1,base=True,wmat='win',nw=9,door=True):
    sph(mat,(x,y,0),r,64,0,sq)
    for q in range(ribs):
        a=q*TAU/ribs; pr=None
        for i in range(13): b=i/12*math.pi/2; p=(x+math.cos(a)*math.cos(b)*r*1.004,y+math.sin(a)*math.cos(b)*r*1.004,math.sin(b)*r*sq*1.004); pr and rod('seam',pr,p,r*.006); pr=p
    for i in range(1,rings+1): b=i/(rings+1)*math.pi/2; tor('seam',(x,y,math.sin(b)*r*sq),(0,0,1),math.cos(b)*r*1.003,r*.006,64,5)
    if base:
        for q in range(ribs): a=(q+.5)*TAU/ribs; 
        rev('concrete',(x,y,0),(0,0,1),[(0,r*1.06),(r*.09,r*1.06),(r*.09,r*.9)],48)
    for i in range(nw):
        a=math.radians(-90+(i-(nw-1)/2)*11); b=.42; c=V((math.cos(a)*math.cos(b),math.sin(a)*math.cos(b),math.sin(b)*sq)); p=V((x,y,0))+c*r
        cyl('dark',p-c*.02*r,p+c*.012*r,r*.042,n=20); cyl(wmat,p,p+c*.018*r,r*.03,n=20)
    if door: box('white',x,y-r*1.0,0,r*.24,r*.2,r*.3); box('dark',x,y-r*1.105,0,r*.15,r*.02,r*.23); box('lamp',x,y-r*1.12,r*.25,r*.14,r*.04,r*.02)
ph=(1+5**.5)/2
def geo(x,y,r,f=4,glass=.6,white=.25,solar=.15,z=0,cut=.02,seed=1,strut='steel',full=False,srad=.012):  # geodesic shell: glass, insulated and solar panels on one frame
    A=[V(v).normalized() for v in[(-1,ph,0),(1,ph,0),(-1,-ph,0),(1,-ph,0),(0,-1,ph),(0,1,ph),(0,-1,-ph),(0,1,-ph),(ph,0,-1),(ph,0,1),(-ph,0,-1),(-ph,0,1)]]
    F=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
    R=random.Random(seed); ed=set(); C=V((x,y,z)); rot=Matrix.Rotation(.3,3,'Y')
    for a,b,c in F:
        g={}
        for i in range(f+1):
            for j in range(f+1-i): g[i,j]=(rot@((A[a]*(f-i-j)+A[b]*i+A[c]*j)/f)).normalized()
        T=[(g[i,j],g[i+1,j],g[i,j+1]) for i in range(f) for j in range(f-i)]+[(g[i+1,j],g[i+1,j+1],g[i,j+1]) for i in range(f) for j in range(f-i-1)]
        for t in T:
            if not full and min(v.z for v in t)<cut-.12: continue
            t=[V((v.x,v.y,max(v.z,cut))) if not full else v for v in t]; m=sum((v for v in t),V())/3; q=R.random(); hi=m.z
            k='white' if q<white*(1.6-hi*1.2) else 'solar' if q<white*(1.6-hi*1.2)+solar*(hi*2) else 'glass'
            add(k,[C+(v-(v-m)*.03)*r for v in t],[(0,1,2)])
            for i in range(3): e=tuple(sorted([tuple(round(q,4) for q in t[i]),tuple(round(q,4) for q in t[(i+1)%3])])); ed.add(e)
    for a,b in ed: rod(strut,C+V(a)*r,C+V(b)*r,r*srad)

# ------------------------------------------------------------------ materials
def _mat(name,col,rough=.5,metal=0,dirt=.25,bump=0,emis=None,es=0,alpha=1,scale=.35,streak=True):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N,L=nt.nodes,nt.links; b=N['Principled BSDF']
    b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Base Color'].default_value=(*col,1)
    if dirt:
        tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.6,1.6,.35) if streak else (1,1,1)
        n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=9; n.inputs['Roughness'].default_value=.68
        r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.32; r.color_ramp.elements[1].position=.68
        r.color_ramp.elements[0].color=(*[c*(1-dirt) for c in col],1); r.color_ramp.elements[1].color=(*[min(1,c*(1+dirt*.25)) for c in col],1)
        L.new(tc.outputs['Object'],mp.inputs[0]); L.new(mp.outputs[0],n.inputs['Vector']); L.new(n.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs['Base Color'])
        if bump: bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; L.new(n.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    if emis: b.inputs['Emission Color'].default_value=(*emis,1); b.inputs['Emission Strength'].default_value=es
    return m
MATS={}
EM={'win':((1,.72,.42),.35,5),'lamp':((1,.93,.8),1.2,26),'head':((1,.95,.85),1,14),'beacon':((1,.08,.03),1.2,16),'hot':((1,.36,.08),5,14),'grow':((1,.9,.95),3.2,5),'sunspot':((1,.62,.2),3.2,.5),'winblue':((.7,.85,1),.35,4)}   # colour, day strength, night strength
def mats():
    if MATS: return
    D=dict(
     white=((.74,.725,.685),.48,0,.20),clad=((.60,.59,.56),.6,.1,.3),grey=((.30,.31,.32),.55,.3,.3),steel=((.27,.285,.30),.42,.75,.25),dark=((.045,.048,.054),.55,.2,.3),black=((.006,.006,.007),.9,0,0),
     seam=((.33,.325,.31),.7,.1,0),orange=((.80,.155,.03),.5,0,.2),yellow=((.62,.36,.05),.5,0,.3),concrete=((.36,.35,.33),.9,0,.35),rubber=((.022,.022,.024),.85,0,0),solar=((.012,.022,.075),.16,.3,.1),cellline=((.42,.45,.5),.4,.5,0),
     sage=((.27,.42,.35),.5,.05,.2),amber=((.62,.33,.07),.48,.1,.25),foil=((.58,.38,.13),.28,.9,.45),alu=((.62,.64,.66),.27,.92,.22),nozzle=((.16,.15,.15),.33,.85,.3),carbon=((.028,.030,.034),.42,.1,.2),soft=((.56,.50,.39),.85,0,.3),
     mirror=((.75,.8,.86),.04,1,0),blue=((.115,.14,.17),.5,.1,.3),rust=((.24,.10,.055),.8,.1,.4),stripeb=((.22,.33,.60),.5,0,.1),plant=((.07,.20,.035),.7,0,.5),rock=((.16,.15,.14),.95,0,.4),hotrad=((.23,.10,.07),.55,.3,.35),radw=((.78,.78,.76),.35,.05,.1),vaultm=((.22,.25,.29),.42,.6,.3),winoff=((.012,.016,.022),.12,.2,0))
    for k,(c,r,m,d) in D.items(): MATS[k]=_mat(k,c,r,m,d,bump=.12 if k in('foil','soft') else .25 if k in('concrete','rock') else 0,scale=6 if k=='foil' else 3 if k=='plant' else .35,streak=k not in('foil','plant','rock','concrete'))
    for k,(c,d,n) in EM.items(): MATS[k]=_mat(k,(.02,.02,.022) if k in('win','winblue') else (.5,.5,.5),.2,0,0,emis=c,es=d)
    g=bpy.data.materials.new('glass'); g.use_nodes=True; nt=g.node_tree; N,L=nt.nodes,nt.links; b=N['Principled BSDF']; b.inputs['Base Color'].default_value=(.02,.03,.035,1); b.inputs['Roughness'].default_value=.05; b.inputs['Metallic'].default_value=.0
    t=N.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(.8,.87,.88,1); mx=N.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.36; L.new(t.outputs[0],mx.inputs[1]); L.new(b.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],N['Material Output'].inputs[0]); MATS['glass']=g

# ------------------------------------------------------------------ scene and rendering
def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear(); mats(); sc=bpy.context.scene; sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'
    c.max_bounces=5; c.diffuse_bounces=2; c.glossy_bounces=3; c.transparent_max_bounces=12; c.transmission_bounces=3; c.caustics_reflective=False; c.caustics_refractive=False; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.sample_clamp_indirect=4
    sc.render.film_transparent=True; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.render.use_persistent_data=False
    cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; cam=bpy.data.objects.new('c',cd); sc.collection.objects.link(cam); sc.camera=cam; cd.clip_end=6000
    for n in('sun','fill'): l=bpy.data.lights.new(n,'SUN'); o=bpy.data.objects.new(n,l); sc.collection.objects.link(o)
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True
def aim(o,d): o.rotation_euler=V(d).to_track_quat('-Z','Y').to_euler()
def light(kind):
    sun,fill=bpy.data.objects['sun'],bpy.data.objects['fill']; bg=bpy.context.scene.world.node_tree.nodes['Background']
    aim(sun,(.92,.42,-.42) if kind=='rocket' else (.80,.52,-.58)); sun.data.angle=.03; aim(fill,(-.6,.7,.35)); fill.data.angle=1
    P=dict(rocket=((1,.94,.85),4.6,(.62,.74,.95),.10,(.50,.58,.70),.42),day=((1,.93,.83),3.6,(.62,.74,.95),.25,(.50,.58,.70),.62),space=((1,.97,.92),4.5,(.55,.68,.95),.42,(.10,.12,.16),.45),night=((1,1,1),0,(1,1,1),0,(0,0,0),0))[kind]
    sun.data.color,sun.data.energy,fill.data.color,fill.data.energy=P[0],P[1],P[2],P[3]; bg.inputs[0].default_value=(*P[4],1); bg.inputs[1].default_value=P[5]
    for k,(c,d,n) in EM.items(): MATS[k].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=n if kind=='night' else d
def commit():
    objs=[]
    for k,(v,f,sm) in S.items():
        me=bpy.data.meshes.new(k); me.from_pydata(v,[],f); me.polygons.foreach_set('use_smooth',sm); me.materials.append(MATS[k]); me.update(); o=bpy.data.objects.new(k,me); bpy.context.scene.collection.objects.link(o); objs.append(o)
    return objs
def bounds(yaw,pitch):
    y,p=math.radians(yaw),math.radians(pitch); f=V((math.sin(y)*math.cos(p),math.cos(y)*math.cos(p),-math.sin(p))); r=V((math.cos(y),-math.sin(y),0)); u=r.cross(f)
    xs=[];zs=[];ds=[]
    for v,_,_ in S.values():
        for q in v: q=V(q); xs.append(q.dot(r)); zs.append(q.dot(u)); ds.append(q.dot(f))
    return min(xs),min(zs),max(xs),max(zs),f,r,u,min(ds)
def render(out,ppm,yaw=0,pitch=0,mode='day',night=True,maxpx=1500,samples=40,pad=.02,box_=None,keep=False):
    """renders what has been modelled; returns the picture's rectangle in metres (x0, z0 bottom, x1, z1 top)"""
    if yaw:
        k=math.tan(math.radians(yaw))
        for m,(v,_,_) in S.items(): S[m][0]=[(p[0]+k*p[1],p[1],p[2]) for p in v]
        yaw=0
    x0,z0,x1,z1,f,r,u,dm=bounds(yaw,pitch)
    if box_: x0,z0,x1,z1=box_
    m=max(x1-x0,z1-z0)*pad; gl=0
    x0-=m;x1+=m;z0-=m;z1+=m; ppm=min(ppm,maxpx/max(x1-x0,z1-z0)); sc=bpy.context.scene; W,H=max(8,round((x1-x0)*ppm)),max(8,round((z1-z0)*ppm))
    objs=commit(); cam=sc.camera; c=r*((x0+x1)/2)+u*((z0+z1)/2)+f*(dm-50); cam.matrix_world=Matrix((( r.x,u.x,-f.x,c.x),(r.y,u.y,-f.y,c.y),(r.z,u.z,-f.z,c.z),(0,0,0,1)))
    cam.data.ortho_scale=max(x1-x0,z1-z0); sc.render.resolution_x,sc.render.resolution_y=W,H; sc.cycles.samples=samples; light(mode); sc.render.filepath=out+'.png'; bpy.ops.render.render(write_still=True)
    hasn=night and any(k in EM for k in S)
    if hasn: light('night'); sc.cycles.samples=max(24,samples*2//3); sc.render.film_transparent=False; sc.render.resolution_percentage=50; sc.render.filepath=out+'_n.png'; bpy.ops.render.render(write_still=True); sc.render.resolution_percentage=100; sc.render.film_transparent=True
    for o in objs: me=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    return [round(v,3) for v in(x0,z0,x1,z1)]
