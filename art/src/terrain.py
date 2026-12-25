"""Ground, hills, mountains (repeating sideways), clouds and planets. python3 terrain.py land|sky|worlds"""
import sys,os,math,json,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
RAW=os.environ.get('RAW','/tmp/w/raw'); Q=float(os.environ.get('Q','1')); os.makedirs(RAW,exist_ok=True)
sm=lambda t:t*t*(3-2*t)
sst=lambda a,b,x:sm(np.clip((x-a)/(b-a),0,1))
def vn(u,v,nx,ny,seed):      # value noise, repeating every nx cells across
    G=np.random.RandomState(seed).rand(ny+2,nx).astype(np.float32); xi=np.floor(u).astype(int); yi=np.clip(np.floor(v).astype(int),0,ny); fx,fy=sm(u-xi),sm(v-np.floor(v)); a,b=xi%nx,(xi+1)%nx
    return (G[yi,a]*(1-fx)+G[yi,b]*fx)*(1-fy)+(G[yi+1,a]*(1-fx)+G[yi+1,b]*fx)*fy
def fbm(x,y,LX,LY,cell,octs,seed,gain=.5,ridge=False):     # x in 0..LX (repeats), y in 0..LY
    t=np.zeros(np.broadcast(x,y).shape,np.float32); a=1;s=0;w=1
    for o in range(octs):
        nx=max(1,round(LX/cell))*2**o; n=vn(x/LX*nx,y/LX*nx,nx,int(LY/LX*nx)+2,seed+o)
        if ridge: n=1-np.abs(2*n-1); n=n*n; n=n*np.clip(w,0,1) if o else n; w=n*1.6
        t+=a*n; s+=a; a*=gain
    return t/s
def land():
    from kit import setup,light,bpy,V,Matrix,MATS
    def scene(key,LX,D,H,fn,col,pitch,ppm,z0,z1,nx=1500,ny=420,trees=None,rock=None,sun=(.80,.52,-.42),es=4.2,sky=.5,opaque=False,samples=28,y0=0):
        if os.path.exists(f'{RAW}/{key}.json') and '--force' not in sys.argv: return
        t=time.time(); setup(); sc=bpy.context.scene
        X=np.linspace(-LX*.15,LX*1.15,int(nx*1.3*Q**.5)); Y=y0+D*np.linspace(0,1,int(ny*Q**.5))**1.35; x,y=np.meshgrid(X,Y); xm=np.mod(x,LX); Z=fn(xm,y-y0,LX,D)*H
        dx=X[1]-X[0]; gx=np.gradient(Z,axis=1)/dx; gy=np.gradient(Z,axis=0)/np.gradient(Y)[:,None]; slope=np.sqrt(gx**2+gy**2); C=col(xm,y-y0,Z/H,slope,LX,D).astype(np.float32)
        n,m=Z.shape; me=bpy.data.meshes.new('t'); idx=np.arange(n*m).reshape(n,m); q=np.stack([idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]],-1).reshape(-1,4)
        me.vertices.add(n*m); me.vertices.foreach_set('co',np.stack([x,y,Z],-1).astype(np.float32).ravel()); me.loops.add(q.size); me.loops.foreach_set('vertex_index',q.ravel().astype(np.int32)); me.polygons.add(len(q)); me.polygons.foreach_set('loop_start',np.arange(0,q.size,4,dtype=np.int32)); me.polygons.foreach_set('use_smooth',np.ones(len(q),bool)); me.update()
        at=me.color_attributes.new('c','FLOAT_COLOR','POINT'); at.data.foreach_set('color',np.concatenate([C,np.ones((n,m,1),np.float32)],-1).ravel())
        def mat(name,bump,scale):
            M=bpy.data.materials.new(name); M.use_nodes=True; N,L=M.node_tree.nodes,M.node_tree.links; b=N['Principled BSDF']; b.inputs['Roughness'].default_value=.95; b.inputs['Specular IOR Level'].default_value=.15; a=N.new('ShaderNodeVertexColor'); a.layer_name='c'
            tc=N.new('ShaderNodeTexCoord'); no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=scale; no.inputs['Detail'].default_value=8; no.inputs['Roughness'].default_value=.7; L.new(tc.outputs['Object'],no.inputs['Vector'])
            mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=.75; r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.3; r.color_ramp.elements[0].color=(.45,.45,.45,1); r.color_ramp.elements[1].position=.7; r.color_ramp.elements[1].color=(1.25,1.25,1.25,1); L.new(no.outputs[0],r.inputs[0]); L.new(a.outputs[0],mx.inputs[6]); L.new(r.outputs[0],mx.inputs[7]); L.new(mx.outputs[2],b.inputs['Base Color'])
            bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=1/scale; L.new(no.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); return M
        me.materials.append(mat('m',.7,26/D*4)); o=bpy.data.objects.new('t',me); sc.collection.objects.link(o)
        def scatter(name,num,shape,place,rgb,seed):      # many small things standing on the ground, repeating like it
            R=np.random.RandomState(seed); P=place(R,num); sv,sf=shape(R); vs=[];fs=[];cs=[]
            base=np.array(sv,np.float32)
            allv=[];allf=[];allc=[];k=0
            for (px,py,s,r) in P:
                j=min(n-1,np.searchsorted(Y,py)); i=int((px+LX*.15)/dx)%m; zz=Z[j,min(i,m-1)]
                v=base*s; c,sn=math.cos(r),math.sin(r); v=np.stack([v[:,0]*c-v[:,1]*sn+px,v[:,0]*sn+v[:,1]*c+py,v[:,2]*(.8+.4*((r*7)%1))+zz-.04*s],-1); g=np.array(rgb)*(.65+.7*((r*13)%1))
                for off in((0,) if LX*.15<px<LX*.85 else (0,LX if px<LX/2 else -LX)): allv.append(v+[off,0,0]); allf.append(np.array(sf)+k); allc.append(np.tile([*g,1],(len(v),1))); k+=len(v)
            me=bpy.data.meshes.new(name); me.from_pydata(np.concatenate(allv).tolist(),[],np.concatenate(allf).tolist()); a=me.color_attributes.new('c','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.concatenate(allc).astype(np.float32).ravel()); me.materials.append(mat(name,.4,8)); sc.collection.objects.link(bpy.data.objects.new(name,me))
        for S in(trees or [],rock or []):
            for a in S: scatter(*a)
        light('day'); s=bpy.data.objects['sun']; s.rotation_euler=V(sun).to_track_quat('-Z','Y').to_euler(); s.data.energy=es; s.data.angle=.02; sc.world.node_tree.nodes['Background'].inputs[1].default_value=sky
        p=math.radians(pitch); f=V((0,math.cos(p),-math.sin(p))); u=V((0,math.sin(p),math.cos(p))); W,Hh=round(LX*ppm*Q),round((z1-z0)*ppm*Q); cam=sc.camera; c=V((LX/2,0,0))+u*((z0+z1)/2)-f*4000; cam.matrix_world=Matrix(((1,u.x,-f.x,c.x),(0,u.y,-f.y,c.y),(0,u.z,-f.z,c.z),(0,0,0,1))); cam.data.clip_end=20000; cam.data.ortho_scale=max(LX,z1-z0); sc.render.resolution_x,sc.render.resolution_y=W,Hh; sc.cycles.samples=samples; sc.render.filepath=f'{RAW}/{key}.png'; sc.render.film_transparent=True; bpy.ops.render.render(write_still=True); json.dump([0,z0,LX,z1],open(f'{RAW}/{key}.json','w')); print('ok',key,round(time.time()-t,1),flush=True)
    c3=lambda *c:np.array(c,np.float32); mx=lambda a,b,t:a*(1-t[...,None])+b*t[...,None]
    def rockshape(R):
        m=7; v=[(math.cos(q*math.tau/m+a)*f*R.uniform(.75,1.15)*1.2,math.sin(q*math.tau/m+a)*f*R.uniform(.75,1.15),a*.85) for a,f in((0,1),(.45,.95),(.8,.5)) for q in range(m)]+[(0,0,.74)]
        return v,[(j*m+q,j*m+(q+1)%m,(j+1)*m+(q+1)%m) for j in range(2) for q in range(m)]+[(j*m+q,(j+1)*m+(q+1)%m,(j+1)*m+q) for j in range(2) for q in range(m)]+[(2*m+q,2*m+(q+1)%m,3*m) for q in range(m)]
    def conifer(R):
        v=[];f=[]
        for z,r,h in((.12,.26,.42),(.36,.20,.38),(.6,.13,.42)):
            k=len(v); v+=[(math.cos(q*math.tau/7+z*9)*r,math.sin(q*math.tau/7+z*9)*r,z-(q%2)*.05) for q in range(7)]+[(0,0,z+h)]; f+=[(k+q,k+(q+1)%7,k+7) for q in range(7)]
        return v,f
    def tuft(R):
        v=[];f=[]
        for i in range(9): a=R.uniform(0,6.3); r=R.uniform(.05,.4); k=len(v); x,y=math.cos(a)*r,math.sin(a)*r; v+=[(x-.03,y,0),(x+.03,y,0),(x*2.2,y*2.2,R.uniform(.5,1))]; f.append((k,k+1,k+2))
        return v,f
    P=lambda D0,D1,s0,s1,LX,pw=3:(lambda R,n:[(R.uniform(0,LX),R.uniform(D0,D1),s0+(s1-s0)*R.rand()**pw,R.uniform(0,6.3)) for _ in range(n)])
    # ---- Terra: a snow-topped range, wooded hills, and the plain the space center stands on
    def mtn(x,y,LX,D): d=y/D; return (fbm(x,y,LX,D,900,8,3,.52,True)*.8+fbm(x,y,LX,D,1500,3,40)*.45)*sst(0,.35,d)*(1-.35*sst(.7,1,d))+.02
    def mcol(x,y,z,s,LX,D): n=fbm(x,y,LX,D,160,5,77); c=mx(c3(.055,.075,.035),c3(.20,.185,.16),sst(.28,.5,z+n*.18-.05)); c=mx(c,c3(.15,.14,.13),sst(.55,1.1,s)); return mx(c,c3(.78,.80,.84),sst(.60,.72,z+n*.22-.06)*(1-sst(1.0,1.9,s)))
    scene('t_far',4096,2600,820,mtn,mcol,5,.5,0,1180)
    def hil(x,y,LX,D): d=y/D; return (fbm(x,y,LX,D,520,4,11)*.9+fbm(x,y,LX,D,130,4,30)*.14)*sst(0,.5,d)
    def hcol(x,y,z,s,LX,D): n=fbm(x,y,LX,D,110,5,5); return mx(mx(c3(.105,.12,.045),c3(.16,.145,.07),sst(.4,.62,n)),c3(.045,.065,.025),sst(.5,.66,fbm(x,y,LX,D,220,4,91)))
    def wood(R,n):
        X,Y=R.uniform(0,2048,n*3),R.uniform(20,880,n*3); k=fbm(X,Y,2048,900,220,4,91)>.485; return [(a,b,R.uniform(9,19),R.uniform(0,6.3)) for a,b in zip(X[k][:n],Y[k][:n])]
    scene('t_mid',2048,900,170,hil,hcol,5,1,0,235,trees=[('tr',int(5200*Q+400),conifer,wood,(.035,.055,.022),3)])
    def flat(a,c=60):
        return lambda x,y,LX,D:(fbm(x,y,LX,D,c,6,21)-.5)*a
    def gcol(x,y,z,s,LX,D): n=fbm(x,y,LX,D,46,6,8); c=mx(c3(.12,.125,.05),c3(.23,.18,.105),sst(.42,.60,n)); return mx(c,c3(.17,.165,.155),sst(.0,1,1-np.abs(y-D*.86)/3.6)*.0)
    scene('t_ground',256,150,1.6,flat(1,40),gcol,24,8,1.2,60,rock=[('tf',int(3800*Q+300),tuft,P(0,135,.6,1.9,256,2),(.14,.14,.05),4),('rk',260,rockshape,P(0,140,.25,1.7,256,5),(.20,.185,.165),5),('bs',240,tuft,P(0,135,1.6,3.4,256,3),(.07,.085,.03),7)],samples=36)
    # ---- the other worlds: a far range and the ground in front
    def craters(x,y,LX,D,n,r0,r1,seed):
        z=np.zeros_like(x); R=np.random.RandomState(seed)
        for _ in range(n):
            cx,cy,r=R.uniform(0,LX),R.uniform(0,D),r0+(r1-r0)*R.rand()**3; dx=np.abs(x-cx); dx=np.minimum(dx,LX-dx); d=np.sqrt(dx**2+(y-cy)**2)/r; z+=np.where(d<1,(d**2-1)*.55+.2*d**6,.2*np.exp(-(d-1)*4))*r
        return z
    W=dict(selene=((.23,.23,.235),(.34,.34,.34),(.15,.15,.155),.55,260),rubra=((.27,.135,.08),(.40,.225,.14),(.15,.07,.045),.95,380),ignis=((.085,.074,.068),(.17,.13,.105),(.045,.038,.036),1.25,420))
    for w,(a,b,k,rg,h) in W.items():
        a,b,k=c3(*a),c3(*b),c3(*k); sd=dict(selene=1,rubra=2,ignis=3)[w]*100; air=w=='rubra'
        def far(x,y,LX,D):
            d=y/D; e=sst(0,.45,d); m=fbm(x,y,LX,D,700,6,sd+1,.45); r=fbm(x,y,LX,D,520,7,sd+9,.5,True)
            if w=='selene': return (m**1.5*1.25)*e+fbm(x,y,LX,D,60,4,sd+4)*.03
            if w=='rubra': z=(m*.75+r*.5)*e; t=np.floor(z*6)/6; return t+(sm(np.clip((z*6-np.floor(z*6))*2.2-.6,0,1)))/6+fbm(x,y,LX,D,50,4,sd+5)*.03
            return (r*.95+m*.3)*e
        def fcol(x,y,z,s,LX,D):
            n=fbm(x,y,LX,D,120,6,sd+20); c=mx(a,b,sst(.35,.65,n)); c=mx(c,k,sst(.6,1.5,s)*.8)
            return mx(c,b*1.1,(np.sin(z*70+n*4)*.5+.5)*.35) if w=='rubra' else c
        S=dict(sun=(.80,.52,-.42),es=4.4,sky=.5 if air else .12)
        scene(f'w_{w}_far',2048,1500,h,far,fcol,5,.8,0,h*1.55,**S)
        def gr(x,y,LX,D): return (fbm(x,y,LX,D,50,6,sd+30)-.5)*2.2+(craters(x,y,LX,D,34,1,10,sd)*.6 if w=='selene' else craters(x,y,LX,D,14,1,7,sd)*.7)
        def gc(x,y,z,s,LX,D): n=fbm(x,y,LX,D,40,6,sd+31); return mx(mx(a,b,sst(.35,.65,n)),k,sst(.5,1.2,s)*.6)
        rc=tuple((a*.85+k*.15).tolist())
        scene(f'w_{w}_ground',256,150,1,gr,gc,24,8,1.2,60,rock=[('rk',int(700*dict(selene=.8,rubra=1.2,ignis=1.4)[w]),rockshape,P(0,140,.15,2.4,256,6),rc,5)],samples=36,**S)
def sky():
    from PIL import Image
    from scipy.ndimage import zoom,gaussian_filter
    for v in range(8):      # heaped and flat clouds: a volume of noise, lit by marching toward the sun; saved as body and light
        R=np.random.RandomState(50+v); W,H,D=384,176,72; kind=v%3
        def n3(c,s):
            G=np.random.RandomState(s).rand(H//c+3,W//c+3,D//c+3).astype(np.float32); return zoom(G,c,order=1)[:H,:W,:D]
        def bl(c,s): return gaussian_filter(n3(c,s),c*.35)
        n=sum(bl(c,v*10+i)*a for i,(c,a) in enumerate(((44,.5),(22,.27),(11,.15),(5,.09),(3,.05)))); n=(n-n.min())/(n.max()-n.min())
        y,x,z=np.mgrid[0:H,0:W,0:D].astype(np.float32); u=x/W; top=np.zeros(W,np.float32); X=np.arange(W)/W
        for i in range(3 if kind==2 else 6): c=R.uniform(.2,.8); w=R.uniform(.09,.2); top=np.maximum(top,R.uniform(.45,1)*np.sqrt(np.clip(1-((X-c)/w/1.3)**2,0,1)))
        top=gaussian_filter(top,9)*np.clip(np.sin(np.pi*X),0,1)**.4; th={0:92,1:52,2:128}[kind]; hgt=(H*.84-y)/th; zz=np.abs(z/D*2-1)
        d=top[None,:,None]*1.05*(1-zz**2*.6)-hgt+(n-.5)*1.75-.14; d=np.where(hgt<0,d+hgt*9,d)-np.clip(.12-np.minimum(u,1-u),0,1)*10; d=np.clip(d*2.0,0,1)**1.3; sig=.10
        T=np.zeros_like(d); a=np.zeros((H,W,D),np.float32)      # light from upper left, a little in front
        for s in range(1,15): dy,dx,dz=int(s*2.6),int(s*2.2),int(s*1.2); a[dy:,dx:,dz:]+=d[:H-dy,:W-dx,:D-dz]
        L=np.exp(-a*.34)*.85+np.exp(-a*.09)*.28; Lm=np.maximum(L,.30)*(.66+.34*np.clip(hgt,0,1)); tr=np.ones((H,W),np.float32); al=np.zeros((H,W),np.float32); li=np.zeros((H,W),np.float32)
        for k in range(D): e=1-np.exp(-d[:,:,k]*sig*1.7); al+=tr*e; li+=tr*e*Lm[:,:,k]; tr*=1-e
        l=np.clip(li/np.maximum(al,1e-4),0,1); im=np.zeros((H,W,4),np.uint8); im[...,0]=im[...,1]=im[...,2]=np.clip(l*255,0,255); im[...,3]=np.clip(al*1.04*255,0,255); Image.fromarray(im).save(f'{RAW}/k_cloud{v}.png'); json.dump([0,0,W,H],open(f'{RAW}/k_cloud{v}.json','w')); print('ok cloud',v,flush=True)
    W,H=1024,256; x,y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
    for v in range(3):      # thin, streaked high cloud
        wx=(x+(fbm(x,y,W,H,300,3,v+200)-.5)*160)%W; yy=np.clip(y*5+(fbm(x,y,W,H,260,3,v+210)-.5)*340+200,0,5*H+400); f=fbm(wx,yy,W,5*H+420,230,7,v*20+223,.58); m=fbm(x,y,W,H,340,3,v+230); a=sst(.50,.80,f)*sst(.40,.62,m)*np.sin(np.pi*np.clip(y/H,0,1))**.8
        im=np.full((H,W,4),255,np.uint8); im[...,3]=np.clip(a*235,0,255); Image.fromarray(im).save(f'{RAW}/k_cirrus{v}.png'); json.dump([0,0,W,H],open(f'{RAW}/k_cirrus{v}.json','w'))
def worlds():
    from PIL import Image
    from scipy.ndimage import gaussian_filter
    def n3(x,y,z,s):
        G=np.random.RandomState(s).rand(32768).astype(np.float32); f=lambda a:np.floor(a).astype(np.int64); i,j,k=f(x),f(y),f(z); u,v,w=sm(x-i),sm(y-j),sm(z-k); h=lambda a,b,c:G[(a*7919+b*104729+c*1299709)&32767]
        L=lambda a,b,t:a+(b-a)*t; return L(L(L(h(i,j,k),h(i+1,j,k),u),L(h(i,j+1,k),h(i+1,j+1,k),u),v),L(L(h(i,j,k+1),h(i+1,j,k+1),u),L(h(i,j+1,k+1),h(i+1,j+1,k+1),u),v),w)
    def F(p,f,o,s,g=.5,ridge=False):
        t=0;a=1;n=0
        for i in range(o):
            q=n3(p[0]*f+50,p[1]*f+50,p[2]*f+50,s+i); q=1-np.abs(2*q-1) if ridge else q; t=t+q*a; n+=a; a*=g; f*=2.07
        return t/n
    mx=lambda a,b,t:np.asarray(a,np.float32)*(1-t[...,None])+np.asarray(b,np.float32)*t[...,None]
    for id,N in dict(terra=1400,selene=900,rubra=900,ignis=900,aurelia=900,jovus=1100).items():
        u,v=np.meshgrid((np.arange(N,dtype=np.float32)+.5)/N*2-1,(np.arange(N,dtype=np.float32)+.5)/N*2-1); rr=np.hypot(u,v); q=np.minimum(rr,1); lat=q*np.pi*.5; k=np.sin(lat)/np.maximum(q,1e-5)*np.where(rr>1,q/np.maximum(rr,1e-5),1); p=(u*k,v*k,np.cos(lat)); s=dict(terra=300,selene=400,rubra=500,ignis=600,aurelia=700,jovus=800)[id]
        def relief(h,st): g=gaussian_filter(h,.7); dx=np.gradient(g,axis=1)*N; dy=np.gradient(g,axis=0)*N; return np.clip(1+(-dx*.7-dy*.7)*st,.35,1.7)[...,None]
        extra={}
        if id=='terra':
            w=tuple(a+(F(p,2.2,4,s+60+i*7)-.5)*.55 for i,a in enumerate(p)); c=F(w,1.7,9,s,.53)+.17*(1-sst(.08,.45,np.hypot(u,v+.95)))-.02; sea=.505; h=np.clip((c-sea)/.25,0,1); r=F(p,6,7,s+20,.55,True)*sst(.0,.35,h); hh=h*.5+r*.5; dry=F(p,2.6,6,s+30); cold=sst(.42,.10,np.hypot(u*.9,v*1.1)+(F(p,5,4,s+33)-.5)*.2)*1.0
            L=mx(mx((34,54,24),(78,84,40),sst(.40,.52,dry)),(158,128,82),sst(.50,.62,dry)); L=mx(L,(104,88,68),sst(.35,.62,hh)); L=mx(L,(222,226,230),np.maximum(sst(.60,.74,hh),cold*.95)); L=L*relief(hh,.055)
            dp=np.clip((sea-c)/.16,0,1); O=mx((28,84,104),(6,22,48),dp**.55); O=mx(O,(206,214,220),sst(.75,1,cold)*.9); lm=sst(sea-.0015,sea+.0015,c); C=mx(O,L,lm)
            W2=tuple(a+(F(p,1.8,3,s+80+i*5)-.5)*1.3 for i,a in enumerate(p)); cl=F(W2,3.2,9,s+90,.56); big=F(p,1.5,3,s+99); a=sst(.50,.70,cl+(big-.5)*.55); im=np.zeros((N,N,4),np.uint8); sh=np.clip(236+(gaussian_filter(a,1)-gaussian_filter(np.roll(a,(3,3),(0,1)),1))*150,150,255); im[...,0]=sh*.985; im[...,1]=sh*.995; im[...,2]=np.clip(sh*1.01,0,255); im[...,3]=np.where(rr<1.05,a*245,0); extra['clouds']=im
            pop=sst(.52,.68,F(p,9,4,s+120))*lm*(1-sst(.3,.5,hh))*(1-cold)*sst(.62,.47,dry); R=np.random.RandomState(9); d=(R.rand(N,N)<.10*pop).astype(np.float32)*R.rand(N,N); g=np.clip(d*1.2+gaussian_filter(d,1.2)*2.6+gaussian_filter(d,4)*1.8,0,1); im=np.zeros((N,N,4),np.uint8); im[...,:3]=(255,200,128); im[...,3]=g*255; extra['lights']=im
        elif id in('selene','ignis'):
            h=F(p,3,8,s,.55)*.5; R=np.random.RandomState(s); alb=np.zeros((N,N),np.float32); x,y=u,v
            for i in range(520):
                r=.006+R.rand()**5*.17; a,b=R.uniform(-1,1,2); 
                i0,i1,j0,j1=[int(np.clip((t+1)/2*N,0,N)) for t in(b-r*3,b+r*3,a-r*3,a+r*3)]
                if i1<=i0 or j1<=j0: continue
                d=np.hypot(x[i0:i1,j0:j1]-a,y[i0:i1,j0:j1]-b)/r; h[i0:i1,j0:j1]+=np.where(d<1,np.maximum(d**2-1,-.6)*.9+.28*d**8+(np.exp(-(d/.16)**2)*.3 if r>.05 else 0),.28*np.exp(-(d-1)*4.5))*r*.9; 
                if R.rand()<.16: alb[i0:i1,j0:j1]+=np.exp(-d*1.6)*.35
            mare=sst(.50,.60,F(p,1.7,6,s+30)); n=F(p,14,6,s+40,.6)
            if id=='selene': C=mx((150,149,146),(78,79,82),mare*.85)*(1+(n-.5)*.5)[...,None]*(1+alb)[...,None]*relief(h,.06)
            else: C=mx(mx((82,72,64),(40,35,33),mare),(122,82,46),sst(.55,.68,F(p,6,5,s+50))*.6)*(1+(n-.5)*.6)[...,None]*relief(h,.06); lv=np.abs(F(p,4,7,s+60)-.5); C=mx(C,(255,112,34),sst(.007,.001,lv)*sst(.52,.62,F(p,2.4,4,s+70)))
        elif id=='rubra':
            h=F(p,2.6,9,s,.55); R=np.random.RandomState(8); can=np.abs(F(p,1.5,6,s+20)-.5); hh=h-sst(.018,.0,can)*.12
            for i in range(240):
                r=.005+R.rand()**5*.07; a,b=R.uniform(-1,1,2); i0,i1,j0,j1=[int(np.clip((t+1)/2*N,0,N)) for t in(b-r*2.4,b+r*2.4,a-r*2.4,a+r*2.4)]
                if i1>i0 and j1>j0: d=np.hypot(u[i0:i1,j0:j1]-a,v[i0:i1,j0:j1]-b)/r; hh[i0:i1,j0:j1]+=np.where(d<1,(d**2-1)*.8+.25*d**8,.25*np.exp(-(d-1)*5))*r*.8
            C=mx((176,104,64),(82,44,32),sst(.50,.62,F(p,2.1,7,s+40,.56))*.85); C=mx(C,(212,160,116),sst(.52,.68,F(p,3.6,6,s+50))*.55); C=mx(C,(58,30,24),sst(.014,.0,can)*.6); C=mx(C,(228,220,212),sst(.17,.10,np.hypot(u,v)+(F(p,8,5,s+70)-.5)*.12)); C=C*relief(hh,.045)*(1+(F(p,16,5,s+60)-.5)*.35)[...,None]
        else:
            th=np.arctan2(v,u); sw=(F(p,2.4,6,s,.55)-.5); r2=rr+sw*(.14 if id=='aurelia' else .085)+(F(p,7,6,s+20,.55)-.5)*.045; t=np.sin(r2*(17 if id=='aurelia' else 26)+np.sin(r2*9)*1.4)*.5+.5; f=np.sin(r2*70+np.sin(r2*23)*2)*.5+.5; n=F((np.cos(th)*r2,np.sin(th)*r2,p[2]*0),13,6,s+30,.55)
            A=((150,116,68),(226,204,150),(246,234,200)) if id=='aurelia' else ((112,72,48),(206,170,128),(238,222,196)); C=mx(mx(A[0],A[1],np.clip(t*.8+f*.2,0,1)),A[2],np.clip((t-.6)*1.6+(n-.5)*1.1,0,1)*.7); C=C*(1+(n-.5)*.35)[...,None]
            if id=='jovus': d=np.hypot((u-.42)/.15,(v+.18)/.095); ang=np.arctan2(v+.18,u-.42); C=mx(C,mx((168,74,48),(214,130,94),np.sin(d*13+ang*2+n*5)*.5+.5),sst(1.05,.8,d)*.92); C=mx(C,(240,226,206),sst(.25,0,np.abs(d-1.12))*.5)
        C=C*(1-.30*np.minimum(1,rr)**3)[...,None]; im=np.zeros((N,N,4),np.uint8); im[...,:3]=np.clip(C,0,255); im[...,3]=255*(rr<1.06); Image.fromarray(im[...,:3]).save(f'{RAW}/g_{id}.png'); json.dump([0,0,N,N],open(f'{RAW}/g_{id}.json','w'))
        for k2,e in extra.items(): Image.fromarray(e).save(f'{RAW}/g_{id}_{k2}.png'); json.dump([0,0,N,N],open(f'{RAW}/g_{id}_{k2}.json','w'))
        print('ok',id,flush=True)
for a in sys.argv[1:]:
    if a in('land','sky','worlds'): globals()[a]()
