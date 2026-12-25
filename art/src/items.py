"""Every object in the first system, as a model. item(key, ppm, view, fn) registers one picture."""
from kit import *
ITEMS={}
def item(key,ppm,fn,yaw=0,pitch=0,mode='day',samples=40,maxpx=1500): ITEMS[key]=dict(fn=fn,ppm=ppm,yaw=yaw,pitch=pitch,mode=mode,samples=samples,maxpx=maxpx)
lerp=lambda a,b,f:a+(b-a)*f
def slab(w=64,d=17,y=2.5,mat='concrete'):
    box(mat,0,y,-.5,w,d,.5)
    for i in range(1,8): box('grey',-w/2+w*i/8,y,-.495,.08,d-.2,.5)
    for i in range(6): X=-w/2+3+i*(w-6)/5; box('yellow',X,y-d/2+.5,.0,1.6,.18,.02)
# ================================================================= Terra: the Space Center
def pad(L):
    H=5.2; W=22+L*1.1
    add('concrete',[(-W-8,-9,-.6),(W+8,-9,-.6),(W+8,9,-.6),(-W-8,9,-.6),(-W,-7.5,H),(W,-7.5,H),(W,8,H),(-W,8,H)],[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    box('black',0,-8.2,0,9.5,2.2,H-.9); box('concrete',0,-8.5,H-1,10.5,1.4,1)
    for i in range(int(W*2/3.2)):
        x=-W+1.6+i*3.2
        if abs(x)>5.5: box('orange' if i%2 else 'dark',x,-7.62,H-.62,1.5,.12,.3)
    tor('grey',(0,0,H+.5),(0,0,1),3.2,.45); [cyl('steel',(math.cos(a)*3.1,math.sin(a)*3.1,H),(math.cos(a)*3.1,math.sin(a)*3.1,H+1.4),.28,n=10) for a in(.6,1.6,2.6,3.7,4.7,5.7)]
    rail((-W+.6,-7.2,H),(-6,-7.2,H),1.1); rail((6,-7.2,H),(W-.6,-7.2,H),1.1)
    for s in(-1,1): truss((s*(W-3),5,H),(s*(W-3),5,H+17),1.3,seg=9); [box('lamp',s*(W-3)+q*1.0,4.2,H+17+r*.9,.8,.4,.6) for q in(-1,0,1) for r in(0,1)]; box('steel',s*(W-3),4.6,H+16.8,3.4,.4,2)
    ball(W+4-L*.3,5,2.2+L*.12,3.2,band='orange',legs=6); cont(-W-2+L*.4,4,0,'white',5)
    if L>=2: ball(-W-1,3,2.6,3.6,legs=6); cyl('grey',(-W+2,1,1),(-W-1,1,1),.25)
    truck(W+3,-10.5,.8,-1)
def tower():        # one 12 m bay of the service tower (repeats upward)
    for x in(-3,3):
        for y in(-3,3): cyl('steel',(x,y,0),(x,y,12),.22,n=8,caps=False)
    for z in(0,6):
        box('grey',0,0,z,6.6,6.6,.22); rail((-3.3,-3.3,z+.2),(3.3,-3.3,z+.2),1.1,r=.05)
        for a,b in(((-3,-3),(3,-3)),((3,-3),(3,3)),((-3,3),(3,3)),((-3,-3),(-3,3))):
            rod('steel',(*a,z),(*b,z+6),.12); rod('steel',(*b,z),(*a,z+6),.12)
    box('clad',0,1.2,0,2.4,2.4,12); box('lamp',-1.8,-3.1,5.6,.6,.12,.14); box('lamp',1.8,-3.1,11.6,.6,.12,.14)
def towertop():
    box('dark',0,0,0,8.2,7.4,.5); box('grey',0,0,.5,7,6.4,2.6); box('steel',2.6,0,3.1,11,1.1,.9); truss((0,0,3),(0,0,10),1.4,seg=6); rod('steel',(0,0,10),(0,0,15),.09); sph('beacon',(0,0,15),.4,12); rod('steel',(0,0,8.5),(7.6,0,4),.08); rod('steel',(0,0,8.5),(-3,0,4),.08); rail((-4,-3.6,.5),(4,-3.6,.5))
def arm(kind):      # umbilical arm, hinge at x=0 reaching +10
    truss((0,0,0),(9.2,0,0),1.5,seg=8,r=.07); box('dark',0,0,-1.3,.7,1.8,2.6)
    if kind: box('white',4.6,0,.75,9.2,1.9,2.1); wins(4.6,-.95,1.3,5,1.6,.9,.6); box('white',9,0,-1.2,2.0,2.6,4.2); box('orange',9,0,2.7,2.04,2.64,.25)
    else: [cyl('rubber',(.4,-.7+q*.2,-.8),(9.3,-.7+q*.2,-.5-q*.15),.13,n=8) for q in range(3)]; box('grey',9.5,0,-1.1,.5,1.6,2.2)
def hangar(L):
    slab(66); h=lerp(33,66,(L-1)/4); w=30; x=-3; d=13; y=3.4
    hall(x,y,w,d,h,'white',door=False,vents=5,seed=L)
    n=2 if L>=4 else 1; dw=9 if n==1 else 7.6
    for i in range(n):
        X=x+(0 if n==1 else (i*2-1)*7); box('grey',X,y-d/2-.2,0,dw+1.2,.5,h*.80+.6)
        for j in range(int(h*.8/4)): box('blue',X,y-d/2-.55,j*4+.1,dw,.3,3.7); box('steel',X,y-d/2-.72,j*4+3.6,dw,.14,.2)
        box('dark',X,y-d/2-.6,0,dw*.96,.4,3.4); box('lamp',X,y-d/2-.9,3.6,dw*.7,.2,.18)
    for j in range(int(h/6)): 
        for s in(-1,1): wins(x+s*(w/2-2.2),y-d/2-.1,j*6+3,2,1.7,.9,.7,seed=j*3+s+L)
    truss((x-w/2-1.6,y-d/2+1,0),(x-w/2-1.6,y-d/2+1,h*.98),2,seg=int(h/2.4)); [rod('steel',(x+q,y,h),(x+q,y,h+7),.09) for q in(-10,11)]; [sph('beacon',(x+q,y,h+7),.3,10) for q in(-10,11)]
    P=V((x+(9.5 if n==1 else 0),y-d/2-.32,h*.62)); box('white',P.x,P.y,P.z,5,.3,5); [add('orange',[(P.x-1.6*s,P.y-.2,P.z+1.6),(P.x-1.0*s,P.y-.2,P.z+1.6),(P.x,P.y-.2,P.z+2.9),(P.x,P.y-.2,P.z+3.5)],[(0,1,2,3)]) for s in(1,-1)]
    box('clad',19.5,3,0,13,9,5+L); wins(19.5,-1.6,2.2,6,2,1.2,.9,L); box('orange',19.5,3,4.6+L,13.1,9.1,.2)
    if L>2: wins(19.5,-1.6,4.8,6,2,1.2,.9,L+4)
    truck(17,-4.5,1,1); lamp(-24,-4,8); lamp(29,-4,8); cont(-26,3,0,'white'); cont(-26,3,2.6,'grey') if L>2 else 0
def obs(L):
    slab(60); r=lerp(7.5,12.5,(L-1)/9); x=-3; y=3.5; z=5.2
    cyl('clad',(x,y,0),(x,y,z),r*1.08,n=56); tor('steel',(x,y,z),(0,0,1),r*1.12,.16); 
    for q in range(40): a=q*TAU/40; rod('steel',(x+math.cos(a)*r*1.12,y+math.sin(a)*r*1.12,z),(x+math.cos(a)*r*1.12,y+math.sin(a)*r*1.12,z+1),.04)
    tor('steel',(x,y,z+1),(0,0,1),r*1.12,.05); sph('white',(x,y,z+.4),r,64,0,1); an=-1.25
    for q in range(18):
        a=q*TAU/18
        for i in range(12):
            b,c=i/12*math.pi/2,(i+1)/12*math.pi/2; rod('seam',(x+math.cos(a)*math.cos(b)*r*1.003,y+math.sin(a)*math.cos(b)*r*1.003,z+.4+math.sin(b)*r*1.003),(x+math.cos(a)*math.cos(c)*r*1.003,y+math.sin(a)*math.cos(c)*r*1.003,z+.4+math.sin(c)*r*1.003),.05)
    sw=r*.17
    for i in range(16):       # the open slit, its rails, and the telescope inside
        b,c=.12+i/16*1.6,.12+(i+1)/16*1.6; D=V((math.cos(an),math.sin(an),0)); U=V((-math.sin(an),math.cos(an),0)); C=V((x,y,z+.4))
        A=lambda t,s,k=1.012:C+D*math.cos(t)*r*k+V((0,0,1))*math.sin(t)*r*k+U*s
        add('black' if i<12 else 'white',[A(b,-sw),A(b,sw),A(c,sw),A(c,-sw)],[(0,1,2,3)])
        for s in(-sw,sw): cyl('grey',A(b,s,1.02),A(c,s,1.02),.16,n=8,caps=False)
    T=C+D*r*.62+V((0,0,r*.72)); t=(D*.7+V((0,0,.75))).normalized(); cyl('grey',T,T+t*r*.32,r*.12); tor('orange',T+t*r*.32,t,r*.12,r*.012)
    wins(x,y-r*1.08+.35,2,5,2.4,1.2,.8,L); box('dark',x,y-r*1.1,0,2,.5,2.6)
    if L>=2: ribdome(17,2.5,3.6+L*.12,nw=0,door=False); cyl('clad',(17,2.5,0),(17,2.5,1.4),3.9+L*.12,n=40)
    hall(17 if L<2 else 24.5,3,9 if L<2 else 6,6,3.4,win=3,vents=1,seed=L); mast(-23,3,9+L*.6,1.2,1 if L<4 else 2)
    if L>=6: dish((-17,0,4.4),2.6,(-.5,-.6,.62)); cyl('grey',(-17,0,0),(-17,.3,4),.5)
    lamp(10,-4,6); lamp(-15,-4.5,6); truck(3,-4.6,.75)
def mine(L):
    slab(66); H=lerp(25,30,(L-1)/9); x=-9; y=4
    box('concrete',x,y,0,6.4,6.4,H-5); [box('grey',x,y,z,6.6,6.6,.25) for z in range(5,int(H-6),5)]; [wins(x,y-3.25,z,1,1,.9,1.1,z) for z in range(3,int(H-6),5)]
    box('clad',x,y,H-5,8.6,8,5); box('orange',x,y,H-1,8.7,8.1,.3); box('dark',x,y,H,8.8,8.2,.3); wins(x,y-4.05,H-3.4,3,2.2,1.4,1,L); tor('steel',(x-4.6,y-1.4,H-2.6),(0,1,0),1.9,.18,40); [rod('steel',(x-4.6+math.cos(a)*1.9,y-1.4,H-2.6+math.sin(a)*1.9),(x-4.6-math.cos(a)*1.9,y-1.4,H-2.6-math.sin(a)*1.9),.05) for a in(0,1.05,2.1)]
    truss((-24,y,7.5),(x-5,y,H-3),1.7,seg=14); hall(-25,y,11,8,7.4,win=3,vents=2,door=False,seed=L); tor('orange',(-25,y-4.4,3.6),(0,1,0),1.5,.2); cyl('dark',(-25,y-4.2,3.6),(-25,y-4.5,3.6),1.4)
    sph('beacon',(x,y,H+.7),.3,10)
    a,b=V((x+3.6,y,H*.52)),V((8,y-1,7.5)); truss(a,b,1.6,'grey',seg=10); quad('clad',(a+b)/2+V((0,0,1)),(b-a),V((0,2,0)),.1,None,None)
    with at(9,y-1,0): cyl('clad',(0,0,0),(0,0,4.2),5.2,n=40); rev('white',(0,0,4.2),(0,0,1),[(0,5.4),(3.6,.7),(4.1,.7),(4.1,0)],40,False); [rod('seam',(math.cos(a)*5.42,math.sin(a)*5.42,4.25),(math.cos(a)*.7,math.sin(a)*.7,7.85),.05) for a in[i*TAU/20 for i in range(20)]]; box('dark',0,-5.1,0,3,.4,3)
    rocks(26,1,6,-4.6,-1.5,.3,1.1,L,'rust')
    if L>=4:
        h=11+L*.35; hall(24,y+.5,13,9,h,win=5,vents=0,seed=L+2); truss((13,y,6.8),(18,y,h*.8),1.3,'grey',seg=6)
        for i in range(2 if L<8 else 3): X=20.5+i*3.4; cyl('dark',(X,y+1,h),(X,y+1,h+9-i*1.4),.75,.6,24); tor('orange',(X,y+1,h+8-i*1.4),(0,0,1),.68,.1)
        box('hot',26.8,y-4.15,.9,3,.1,1.4)
    else: cont(23,4,0,'grey'); cont(23,4,2.6,'white') if L>1 else 0
    if L>=7: tank(-16.6,3,1.7,9); 
    if L>=9: tank(-20,1,1.4,7,'grey')
    truck(20,-4.8,1.05,1,'yellow'); lamp(-17,-4.5,7); lamp(30,-4,7)
def fuel(L):
    slab(66); r=4.3+L*.09; n=1 if L<4 else 2 if L<7 else 3
    hall(-23.5,3.5,15,10,7+L*.12,win=6,vents=3,seed=L,door=False); [ (cyl('grey',(-28+i*4.5,3.5,7.5+L*.12),(-28+i*4.5,3.5,10+L*.12),.6,n=20)) for i in range(3)]
    for i in range(n): ball(-8.5+i*(r*2+1.2),4,r,r+3.6,band='amber')
    pz=[1.2,1.8,2.4]
    for z in pz: cyl('grey',(-16,-1.5-z*.3,z),(27,-1.5-z*.3,z),.17,n=10)
    for x in range(-15,28,6): box('steel',x,-2,0,.25,1.4,2.7)
    f=34+L*.42; truss((27.5,4,0),(27.5,4,f),1.5,seg=22,w1=.8); cyl('steel',(27.5,4,0),(27.5,4,f+1),.35,n=14); cyl('dark',(27.5,4,f+.6),(27.5,4,f+2),.5,n=14)
    for a in(0,2.1,4.2): rod('steel',(27.5,4,f*.7),(27.5+math.cos(a)*6,4+math.sin(a)*5,0),.05)
    if L>=6: tank(20.5,4,1.7,25+L*.4,'alu',None,9); [box('grey',20.5,3.4,z,4.4,4.4,.2) for z in(8,16,24)]; [rail((18.3,1.2,z),(22.7,1.2,z),1) for z in(8.2,16.2,24.2)]
    if L>=9: tank(16.4,2,1.3,15,'alu',None,6)
    truck(-6,-4.8,.95,1,'white'); lamp(10,-4.4,7); lamp(-15,-4.4,7)
def heliostat(x,y,s=1,a=0):
    cyl('steel',(x,y,0),(x,y,2.6*s),.16*s,n=8); t=math.radians(52); quad('mirror',(x,y,3.1*s),V((4*s*math.cos(a),4*s*math.sin(a),.35*s)),V((-math.sin(a)*.5,math.cos(t)*2.7*s,math.sin(t)*2.7*s)),.12,(4,2))
def solar(L):
    slab(66); H=lerp(29,39,(L-1)/9); x=21.5; y=4
    rev('concrete',(x,y,0),(0,0,1),[(0,2.9),(H*.78,1.9),(H*.78,0)],40); [ (tor('steel',(x,y,z),(0,0,1),2.9-z/H*1.2+.3,.12),rail((x-2.6,y-2.6,z),(x+2.6,y-2.6,z),1)) for z in(H*.27,H*.54)]
    cyl('sunspot',(x,y,H*.79),(x,y,H*.95),2.0,n=40); [box('dark',x+math.cos(q*TAU/14)*2.02,y+math.sin(q*TAU/14)*2.02,H*.79,.1,.1,H*.16) for q in range(14)]; cyl('dark',(x,y,H*.95),(x,y,H*.985),2.5,n=40); cyl('grey',(x,y,H*.775),(x,y,H*.79),2.5,n=40); rod('steel',(x,y,H),(x,y,H+4),.1); sph('beacon',(x,y,H+4),.32,10)
    n=4+L; R=random.Random(4)
    for i in range(n): heliostat(-29+ (i%7)*5.6+(i//7)*2.6,5.8-(i//7)*5.8,.95+(.12 if i>6 else 0),-.12)
    hall(12,4,8.5,7,5.4,win=4,vents=1,seed=L); cyl('dark',(13.5,5,5.4),(13.5,5,9.5),.6,n=16)
    if L>=4: tank(27.5,1.5,1.9,4.6)
    if L>=7: tank(27.5,-2.6,1.7,4.2)
    truck(4,-4.9,.8); lamp(17,-4.6,6)
def store(L):
    slab(66); n=1 if L<2 else 2 if L<6 else 3 if L<9 else 4; h=12.5+L*.75; r=2.7
    hall(-23,3.5,16.5,10,8.4,vents=0,win=0,door=False,seed=3); [add('dark',[(-31+i*4.1,-1.5,8.7),(-27+i*4.1,-1.5,8.7),(-27+i*4.1,-1.5,10.6),(-31+i*4.1,8.5,8.7),(-27+i*4.1,8.5,8.7),(-27+i*4.1,8.5,10.6)],[(0,1,2),(3,5,4),(0,2,5,3),(1,4,5,2)]) for i in range(4)]
    for i in range(3): box('blue',-28+i*5,-1.62,0,3.7,.25,5.2); [box('steel',-28+i*5,-1.78,z,3.7,.1,.12) for z in(1.2,2.4,3.6,4.8)]
    for i in range(n): tank(-10.5+i*6.1,4,r,h,'white','amber' if i%2 else 'orange',5)
    box('steel',-10.5+(n-1)*3.05,4,h+1,(n-1)*6.1+5,1.2,.25); rail((-13-.2,3.4,h+1.2),(-10.5+(n-1)*6.1+2.6,3.4,h+1.2)); truss((-14.4,4,0),(-14.4,4,h+2),1.3)
    k=0; M=['white','rust','blue','grey','amber','white']
    for i in range(min(9,L)): cont(18+(i%3)*4.6 if i<6 else 20+(i%3)*4.6,2.5 if i%2 else 2.5,(i//3)*2.65,M[i%6],4.4)
    truck(16,-4.6,.95,1,'grey'); lamp(12,-4.5,8); lamp(-15,-4.5,8)
def track(L):
    slab(62); hall(-22,3.5,14.5,9,6,win=6,vents=2,seed=L); mast(-12.5,5,12+L*.35,1.3,2)
    D=[(5,4.0+L*.27)]+([(19,2.7+L*.12)] if L>=4 else [])+([(26.5,2.0+L*.05)] if L>=9 else [])
    for i,(x,r) in enumerate(D):
        z=r*1.0+1.6; cyl('concrete',(x,3.5,0),(x,3.5,1.1),r*.5,n=40); rev('white',(x,3.5,1.1),(0,0,1),[(0,r*.34),(z-1.1,r*.2),(z-1.1,0)],32); box('grey',x,3.5,z-r*.1,r*.5,r*.6,r*.35); dish((x+r*.12,3.0,z+r*.35),r,(.62,-.52,.58)); rail((x-r*.45,3.5-r*.45,1.1),(x+r*.45,3.5-r*.45,1.1),.9)
    if L>=7: sph('white',(12.4,1,1.6),2.2+L*.05,40,-.4); cyl('concrete',(12.4,1,0),(12.4,1,1.2),1.9)
    truck(-6,-4.7,.8); lamp(-15,-4.5,6.5); lamp(13,-4.5,6.5); cont(-28.5 if L<3 else 27,-1 if L<3 else 3,0,'white',4.5) if L<9 else 0
def salvage(L):
    slab(66)
    def hulk(x,y,z,s,seed):
        with at(x,y,z,s_=s,rot=4): 
            rev('white',(-6,0,2),(1,0,0),[(0,2),(8.5,2)],40); rev('dark',(-6,0,2),(1,0,0),[(0,1.9),(8.5,1.9)],40); rev('orange',(-6,0,2),(1,0,0),[(6.6,2.01),(6.9,2.01)],40); rev('dark',(2.5,0,2),(1,0,0),[(0,2.02),(2.2,2.02)],40); rev('black',(2.5,0,2),(1,0,0),[(0,1.9),(2.2,1.9)],40); [bell((-6,math.cos(a)*1.1,2+math.sin(a)*1.1),(-1,0,0),1.2,.25,.55) for a in(0,1.57,3.14,4.7)]; [box('rust',X,-.4,0,.6,3.6,.6) for X in(-4,1)]
    hulk(-21,4,0,1.12,1)
    if L>=4: hulk(-7.5,3.5,0,.95,2)
    if L>=8: hulk(-20.5,4.5,4.5,.8,3)
    x0,x1=3,25; [truss((x,y,0),(x,y,14),1.2,'yellow') for x in(x0,x1) for y in(0,7)]; [truss((x0-2,y,14.7),(x1+2,y,14.7),1.5,'yellow') for y in(0,7)]; box('dark',10,3.5,13.6,2.6,7.4,1); [rod('steel',(10+q,3.5,13.6),(10+q,3.5,7),.05) for q in(-.4,.4)]; rev('grey',(10,3.5,4.6),(0,0,1),[(0,1.1),(2.4,1.1)],30)
    box('rust',18,3.5,0,7.6,5,5.4); [box('dark',14.6+i*1.1,.9,0,.2,.2,5.4) for i in range(7)]; rocks(22+L*3,14,29,-3.6,0,.3,1.2,3,'alu'); rocks(20+L*2,-4,2,-3,1,.3,1.3,5,'rust')
    truck(28.5,-4.8,.95,1); lamp(-12,-4.6,7)
def windbase(L):
    slab(66); hall(-26,3.5,8,6,4.4,win=3,vents=1,seed=L); [ (box('grey',-19+i*3,4,0,2,2.4,2.4),cyl('steel',(-19+i*3,4,2.4),(-19+i*3,4,4.6),.16,n=8)) for i in range(2)]; truck(-10,-4.4,.8); 
    H=26+L*.42; T=[(1.6,H,1)]+([(22,H*.86,.82)] if L>=6 else [])+([(-13.5,H*.8,.75)] if L>=10 else [])
    for x,h,s in T: rev('white',(x,4,0),(0,0,1),[(0,1.25*s),(h*.96,.72*s)],36); rev('orange',(x,4,2.6),(0,0,1),[(0,1.21*s),(.45,1.2*s)],36); box('dark',x,2.7,0,.9*s,.4,2); [tor('seam',(x,4,h*f),(0,0,1),(1.25-.53*f)*s,.03) for f in(.3,.6)]; cyl('concrete',(x,4,0),(x,4,.5),2.4*s,n=36); box('white',x,3.6,h*.95,1.7*s,4.4*s,1.7*s); sph('beacon',(x,4.6,h*.95+2*s),.22,8)
def blades(): 
    cyl('white',(0,-1,0),(0,.6,0),.62,.85,28); sph('white',(0,-1,0),.62,24)
    for q in range(3):
        a=q*TAU/3+math.pi/2; d=V((math.cos(a),0,math.sin(a))); n=V((-math.sin(a),0,math.cos(a))); R=9.4; S=[(.4,.34,.34),(1.6,.62,.24),(R*.5,.40,.12),(R*.85,.24,.06),(R,.08,.03)]; vs=[];
        for r,w,t in S: vs+=[d*r+n*w,d*r+V((0,-t,0)),d*r-n*w*.55,d*r+V((0,t,0))]
        add('white',vs,[(4*i+j,4*i+(j+1)%4,4*i+4+(j+1)%4,4*i+4+j) for i in range(4) for j in range(4)],True); vv=[d*(R*.92)+n*.17,d*(R*.92)+V((0,-.09,0)),d*(R*.92)-n*.1,d*(R)+n*.1,d*R+V((0,-.08,0)),d*R-n*.06]; add('orange',vv,[(0,1,4,3),(1,2,5,4)])
def complex_(L):
    slab(66); box('concrete',0,2,0,54,15,1.2)
    hall(27,6,9,6,6,win=3,vents=1,seed=2); lamp(-28,-4,9); lamp(9,-5,7); lamp(-9,-5,7); tank(-29,6,2,7)
def watertower():
    z=20; r=4.7; [cyl('steel',(math.cos(a)*r*.75*1.25,math.sin(a)*r*.75*1.25,0),(math.cos(a)*r*.75,math.sin(a)*r*.75,z-1),.28,n=10) for a in[q*TAU/6 for q in range(6)]]
    for q in range(6):
        for i in range(4):
            f,g=i/4,(i+1)/4; a,b=q*TAU/6,(q+1)*TAU/6; R=lambda t:r*.75*(1.25-.25*t); rod('steel',(math.cos(a)*R(f),math.sin(a)*R(f),f*(z-1)),(math.cos(b)*R(g),math.sin(b)*R(g),g*(z-1)),.08); rod('steel',(math.cos(b)*R(f),math.sin(b)*R(f),f*(z-1)),(math.cos(a)*R(g),math.sin(a)*R(g),g*(z-1)),.08); rod('steel',(math.cos(a)*R(g),math.sin(a)*R(g),g*(z-1)),(math.cos(b)*R(g),math.sin(b)*R(g),g*(z-1)),.08)
    cyl('grey',(0,0,0),(0,0,z-3),.55); sph('white',(0,0,z),r,56); rev('orange',(0,0,z-1.7),(0,0,1),[(0,r*.94),(.5,r*.97)],56); tor('steel',(0,0,z),(0,0,1),r*1.06,.18); tor('steel',(0,0,z+1.1),(0,0,1),r*1.06,.05); [rod('steel',(math.cos(a)*r*1.06,math.sin(a)*r*1.06,z),(math.cos(a)*r*1.06,math.sin(a)*r*1.06,z+1.1),.035) for a in[q*TAU/30 for q in range(30)]]; cyl('grey',(0,0,z+r),(0,0,z+r+.9),.4); sph('beacon',(0,0,z+r+1.2),.3,10)
BY=dict(yaw=14,pitch=6)
for L in range(1,6): item(f'b_pad{L}',9,lambda L=L:pad(L),yaw=0,pitch=5); item(f'b_hangar{L}',9,lambda L=L:hangar(L),**BY)
for n,f in dict(obs=obs,mine=mine,fuel=fuel,solar=solar,store=store,track=track,salvage=salvage,wind=windbase).items():
    for L in range(1,11): item(f'b_{n}{L}',9.5,lambda L=L,f=f:f(L),**BY)
item('p_lz',12,lambda:(cyl('concrete',(0,1,0),(0,1,.5),6.4,n=64),tor('orange',(0,1,.5),(0,0,1),4.8,.12),tor('grey',(0,1,.5),(0,0,1),6.3,.1),truss((-7.4,3,0),(-7.4,3,15),1.1),[box('lamp',-7.4+q,2.4,15,.7,.3,.5) for q in(-.8,.2)]),pitch=6)
item('b_complex1',9,lambda:complex_(1),yaw=0,pitch=5)
item('p_tower',11,tower,yaw=14,pitch=0); item('p_towertop',11,towertop,yaw=14,pitch=0); item('p_arm0',14,lambda:arm(0),yaw=0,pitch=3); item('p_arm1',14,lambda:arm(1),yaw=0,pitch=3); item('p_blades',14,blades,yaw=14); item('p_water',10,watertower,yaw=10,pitch=2)
item('p_lamp',16,lambda:(cyl('concrete',(0,0,0),(0,0,.5),.5),lamp(0,0,21.5/1,2)),yaw=10)
for i,c in enumerate(['white','yellow','grey']): item(f'p_truck{i}',22,lambda c=c:truck(0,0,1,1,c),yaw=8,pitch=4)
item('p_crawler',18,lambda:([box('dark',x,y,0,6,1.6,1.5) for x in(-6,6) for y in(-3,3)],box('grey',0,0,1.5,19,9,1.6),box('orange',0,-4.55,2.6,19,.1,.3),rail((-9.4,-4.4,3.1),(9.4,-4.4,3.1)),box('white',-7.5,-3,3.1,2.4,2,2)),yaw=8,pitch=4)
# ================================================================= colonies on Selene, Rubra and Ignis
def berm(w,d=9): box('grey',0,1.5,-.35,w,d,.37)
def tube(x0,x1,y=1.5,r=1.15): cyl('dark',(x0,y,r),(x1,y,r),r,n=32); [tor('grey',(x0+(x1-x0)*i/4,y,r),(1,0,0),r,.09,32) for i in range(5)]
def lablock(x,w,h,win=3,mat='white',s='orange',y=1.5,seed=1,d=5):
    box(mat,x,y,.3,w,d,h-.3); f=y-d/2; box('dark',x,y,0,w+.2,d+.2,.35); [box(mat,x-w/2+w*i/max(2,round(w/1.4)),f-.05,.3,.14,.14,h-.3) for i in range(max(2,round(w/1.4))+1)]; box('grey',x,y,h,w+.16,d+.16,.18)
    if s: box(s,x,y,h*.8,w+.06,d+.24,.14)
    wins(x-w*.12,f-.05,h*.45,win,w*.62/max(1,win),.62,.5,seed); box('dark',x+w*.34,f-.08,.1,1.1,.18,1.9); box('lamp',x+w*.34,f-.2,2.1,.8,.14,.08); box('grey',x-w*.2,y,h+.18,1.2,1.4,.6); box('white',x+w*.15,y,h+.18,.9,1.1,.45)
def hub(L):
    w=[20,26,34,44,58][L-1]; berm(w)
    if L==1: can(-3.8,1.5,2.5,8.2,2.1,win=5,saddle=True); tube(.4,2.2); tank(3.6,1.5,2.1,5.4); sph('glass',(3.6,1.5,6),1.4,32,0); tor('dark',(3.6,1.5,6),(0,0,1),1.45,.16); wins(3.4,-.62,3.2,3,1.2,.6,.6,2); mast(8,2,7,1.1,1)
    if L==2: can(-8,1.5,2.4,8,2,win=4,saddle=True); tank(0,1.5,2.6,6.8); sph('glass',(0,1.5,7.3),1.7,32,0); tor('dark',(0,1.5,7.3),(0,0,1),1.8,.2); wins(0,-1.15,4.4,3,1.4,.7,.7,3); tube(-4.2,-2.4); tube(2.4,4); can(6.8,1.5,2.4,6,2,win=3,seed=2,saddle=True); mast(11.6,2,10,1.2,2)
    if L==3: can(-12,1.5,2.4,8,2,win=4,saddle=True); tube(-8,-6.6); geo(1.2,2,7.6,3,.5,.55,.2,seed=3); inner(1.2,2,7.6,1); cyl('concrete',(1.2,2,0),(1.2,2,.5),8,n=56); tube(8.8,10.6); tank(12,1.5,1.7,4.6); mast(15.6,2,11.6,1.3,2)
    if L==4: lablock(-16,8.5,7.6,4,seed=2); wins(-16.8,-1.05,1.7,3,1.7,.8,.6,8); tube(-11.8,-9.4); geo(-.5,2.5,9.2,4,.5,.45,.25,seed=4); inner(-.5,2.5,9.2,2); cyl('concrete',(-.5,2.5,0),(-.5,2.5,.6),9.6,n=64); tube(8.8,14.5); ctower(17.5,16); mast(-20.6,3,14,1.1,1)
    if L==5: lablock(-22,11,9.6,5,seed=3); wins(-23,-1.05,2,4,1.7,.8,.6,8); wins(-23,-1.05,7,4,1.7,.8,.6,5); tube(-16.4,-13); geo(-1,3,12.2,5,.5,.38,.28,seed=7); inner(-1,3,12.2,3); cyl('concrete',(-1,3,0),(-1,3,.7),12.7,n=72); tube(11.2,15); lablock(20,9,6.4,4,seed=6); ctower(26,21.5); mast(-27.4,3,17,1.3,2)
    lamp(-w/2+1,-2.4,4.4,.7)
def inner(x,y,r,n):         # what stands under the glass: housing blocks, crops, lights
    box('white',x,y+r*.35,0,r*.9,r*.3,r*.52); wins(x,y+r*.19,r*.12,5,r*.16,r*.08,r*.07,n,.9); wins(x,y+r*.19,r*.28,5,r*.16,r*.08,r*.07,n+3,.9); 
    for s in(-1,1): box('clad',x+s*r*.5,y,0,r*.26,r*.3,r*.3); wins(x+s*r*.5,y-r*.16,r*.13,2,r*.12,r*.08,r*.07,n+s,.9)
    rocks(16,x-r*.7,x+r*.7,y-r*.6,y-r*.25,r*.03,r*.09,n,'plant'); [cyl('lamp',(x+q*r*.36,y-r*.1,r*.55),(x+q*r*.36,y-r*.1,r*.57),r*.05,n=12) for q in(-1,1)]
def ctower(x,h):
    rev('white',(x,2,0),(0,0,1),[(0,1.5),(h*.72,1.15)],36); [wins(x,.62+i*.03,h*(.15+i*.17),1,1,.6,.7,i) for i in range(4)]; rev('grey',(x,2,h*.72),(0,0,1),[(0,1.2),(h*.05,2.4)],36); cyl('winblue',(x,2,h*.77),(x,2,h*.86),2.3,2.7,36); [rod('steel',(x+math.cos(a)*2.33,2+math.sin(a)*2.33,h*.77),(x+math.cos(a)*2.73,2+math.sin(a)*2.73,h*.86),.06) for a in[i*TAU/14 for i in range(14)]]; cyl('white',(x,2,h*.86),(x,2,h*.89),2.9,n=36); rev('orange',(x,2,h*.875),(0,0,1),[(0,2.92),(.15,2.92)],36); rod('steel',(x,2,h*.89),(x,2,h*1.12),.07); sph('beacon',(x,2,h*1.12),.2,8)
def head(x,h,y=2,w=1): 
    for s in(-1,1): truss((x+s*2.3*w,y,0),(x+s*.55*w,y,h),.6*w,w1=.4*w,seg=round(h/.8)); 
    for z in(.35,.65): rod('steel',(x-2.3*w+1.75*w*z,y,h*z),(x+2.3*w-1.75*w*z,y,h*z),.09)
    tor('orange',(x,y,h+.5),(0,1,0),1.7*w,.16*w,48); [rod('steel',(x+math.cos(a)*1.7*w,y,h+.5+math.sin(a)*1.7*w),(x-math.cos(a)*1.7*w,y,h+.5-math.sin(a)*1.7*w),.05) for a in(.2,1.25,2.3)]; cyl('dark',(x,y-.4,h+.5),(x,y+.4,h+.5),.3*w,n=14); rod('steel',(x,y,0),(x,y,h),.05)
def cmine(L):
    w=[16,24,32,43,50][L-1]; berm(w); x0=-w/2
    if L==1: [truss((-3+s*1.8,2,0),(-3+s*.2,2,8),.5,w1=.3,seg=10) for s in(-1,1)]; cyl('alu',(-3,2,.4),(-3,2,7.4),.24,n=16); box('yellow',-3,2,1,1.6,1.2,1); sph('beacon',(-3,2,8.4),.16,8); lablock(3.4,6,3.4,3); truss((-2.2,1.5,1.4),(.6,1.5,3),.5,'grey'); rocks(16,4,7.4,-3,-1.4,.2,.7,2)
    else:
        h=[0,14.4,17,20,24][L-1]; X=x0+[0,8,8.6,8.6,8][L-1]; head(X,h-1.5); lablock(X-2.6,8,4.4,4,y=-.2,seed=L,d=4)
        B=X+[0,9.8,11.5,13,13][L-1]; bw=[0,8,11,13,14][L-1]; bh=[0,6.4,8,9,10.4][L-1]; hall(B,2.5,bw,7,bh,win=5,vents=2,seed=L); truss((X+1,2,h*.5),(B-bw/2+.5,2,bh+.6),.9,'grey',seg=8); rocks(24,X+4,B,-3.4,-1.6,.25,.9,L)
        if L>=3: [tank(B+bw/2+1.8+i*3,2,1.3,7.6-i*.5,'grey','orange',4) for i in range(L-2)]
        if L>=4:
            S=w/2-4.6; hall(S,2.5,8,7,6.6,'dark',win=0,vents=0,door=False); [box('hot',S-2.4+i*2.4,-1.12,.8,1.2,.1,1.1) for i in range(3)]; [ (cyl('dark',(S-2.4+i*3.2,3,6),(S-2.4+i*3.2,3,14.5-i*2),.6,.48,24),tor('orange',(S-2.4+i*3.2,3,13.2-i*2),(0,0,1),.54,.08)) for i in range(L-3)]
        if L>=5: head(X+6.4,h*.68,3.5,.8)
        truck(X+3.4,-2.9,.6,1,'yellow')
    lamp(w/2-.8,-2.4,4.4,.7)
def rover(x,y,s=1):
    with at(x,y,0,s_=s): box('dark',0,0,.3,4.2,2.2,.7); [cyl('grey',(-1.7+i*.85,-1.2,.45),(-1.7+i*.85,1.2,.45),.42,n=18) for i in range(5)]; box('white',0,0,1,3.8,2,1.5); box('orange',0,0,1.3,3.84,2.04,.12); wins(.9,-1.05,1.7,2,.8,.5,.4,2); rail((-1.8,-1,2.5),(1.8,-1,2.5),.4,step=.7,r=.02); truss((-2,0,1.4),(-3.6,0,.4),.4)
def che3(L):
    w=[16,22,30,42,51][L-1]; berm(w); x=-w/2+3; rover(x,.4,.95); lablock(x+[7,6.4,6.4,6.4,6.4][L-1],6 if L==1 else 5,3.6,3,seed=L); q=x+9.6
    if L>=2: rev('alu',(q,2,2.1),(.98,0,.13),[(0,0),(0,1.25),(7.4,1.25),(7.4,0)],44); [tor('grey',V((q,2,2.1))+V((.99,0,.13))*d,(.98,0,.13),1.3,.1,44) for d in(1,3.6,6.2)]; [box('steel',q+d,2,0,.5,2,1.3) for d in(1.4,5.8)]; q+=8.6
    for i in range({3:1,4:2,5:3}.get(L,0)): h=11.6+i*1.6-(1 if L>3 else 0); tank(q+.9,2,.75,h,'white','sage',6); [tor('steel',(q+.9,2,h*f),(0,0,1),1.15,.07) for f in(.3,.6,.9)]; q+=2.6
    for i in range({4:2,5:3}.get(L,0)): ball(q+2.2,2,2,3.6,'sage',None,6); q+=4.7
    if L==5: [quad('radw',(x+4.6+i*2.4,3.4,7),V((2,0,0)),V((0,0,5)),.1,(1,6)) for i in range(2)]
    lamp(w/2-.7,-2.2,5,.7)
def cice(L):
    w=[14,20,28,36,44][L-1]; berm(w); x=-w/2+3.2; [truss((x+s*1.7,2,0),(x+s*.25,2,9),.42,w1=.28,seg=12) for s in(-1,1)]; cyl('alu',(x,2,.2),(x,2,8),.2,n=14); sph('beacon',(x,2,9.4),.16,8); tank(x+4.4,1.5,1.2,4,'white','orange',3)
    if L>=2: lablock(x+9.6,6,4,3,seed=L); cyl('sage',(x+.6,1,.9),(x+6.8,-.2,1.6),.13,n=10)
    if L>=3:
        X=x+17.4; [ (rev('amber' if i%2 else 'white',(X-3.4,2,1.6+i*2.3),(1,0,0),[(0,0),(.4,.9),(1,1.05),(6,1.05),(6.6,.9),(7,0)],40)) for i in range(2 if L==3 else 3)]; [box('steel',X+s*2.4,2,0,.25,2.3,5 if L==3 else 7.3) for s in(-1,1)]
    for i in range({4:2,5:3}.get(L,0)): tank(x+23+i*3,2,1.3,10+(2 if i==1 else 0),'amber' if i==1 else 'white','orange',5)
    if L==5: [quad('radw',(x+7.6+i*2,4,8),V((1.7,0,0)),V((0,0,5.6)),.1,(1,6)) for i in range(3)]; truss((19.5,2,0),(19.5,2,8),.8)
    lamp(w/2-.7,-2.2,5,.7); rocks(8,-w/2+1,-w/2+6,-2.8,-1.4,.2,.5,L)
def chab(L):
    w=[14,20,33,36,44][L-1]; berm(w); x=-w/2
    if L==1: can(-.6,1.5,2.5,9.6,2.1,win=6,saddle=True)
    else:
        can(x+5.2,1.5,2.4,8.4,2,win=5,saddle=True); can(x+14.6,1.5,2.4,8.4,2,win=5,seed=3,saddle=True); box('dark',x+9.9,1.2,0,1.7,3.6,4.2); box('lamp',x+9.9,-.7,3.4,1,.1,.1); box('orange',x+9.9,1.2,4.2,1.8,3.7,.16)
        if L>=4: lablock(x+9.9,15,8.4,0,'white',seed=2,y=3.4,d=4); wins(x+9.9,1.3,5.6,9,1.55,.95,.8,4,.8); rail((x+2.4,1.5,8.6),(x+17.4,1.5,8.6),.9)
        if L>=3: X=x+[0,0,25.8,28,29][L-1]; r=[0,0,5.8,6.4,7.2][L-1]; tube(x+18.6,X-r+.4); geo(X,2.4,r,3 if L<5 else 4,.55,.42,.22,seed=L+10); inner(X,2.4,r,L); cyl('concrete',(X,2.4,0),(X,2.4,.45),r*1.05,n=56)
        if L>=5: X=w/2-3; box('white',X,3,0,4.6,5,18.4); [wins(X,.45,1.6+i*1.75,3,1.4,.8,.9,i+3,.75) for i in range(9)]; [box('grey',X,3,1+i*1.75,4.7,5.1,.12) for i in range(10)]; box('orange',X,3,17.7,4.72,5.12,.25); dish((X+.6,2,19.4),.9,(.6,-.6,.5)); rod('steel',(X-1,3,18.4),(X-1,3,21.4),.06)
        truck(x+7,-2.9,.55,1,'white')
    lamp(w/2-.8,-2.4,4.6,.7)
def clab(L):
    w=[14,20,28,42,54][L-1]; berm(w); x=-w/2+4.4; lablock(x,6.6,3.8,3,s='stripeb',seed=L); rod('steel',(x-2.4,1.5,3.8),(x-2.4,1.5,7),.05); sph('lamp',(x-2.4,1.5,7),.1,8); q=x+4.4
    if L>=2: cyl('concrete',(q+3,2,0),(q+3,2,1.2),2.4,n=40); sph('alu',(q+3,2,3),2.9,48); box('dark',q+3,-.85,2.6,.7,.4,2.6); tor('steel',(q+3,2,3),(0,0,1),2.95,.09); q+=7
    if L>=3: [ (cyl('grey',(q+i*2.6+.6,1.5,0),(q+i*2.6+.6,1.5,1.7),.16,n=10),dish((q+i*2.6+.6,1.3,2.2),1.15,(.45,-.6,.66))) for i in range(3 if L==3 else 4)]; q+=(8 if L==3 else 10.8)
    if L>=4: hall(q+4.2,2.5,8,7,6.8,'white','stripeb',win=4,vents=2,seed=L); q+=9.2
    if L>=5: truss((q+4.4,2.6,0),(q+4.4,2.6,8),2.6,w1=1.2,seg=6); dish((q+4.6,1.6,10),5,(.42,-.62,.66))
    lamp(w/2-.7,-2.2,4.6,.7)
def ghouse(x,w=5.4,r=2.6,y=1.5):     # glazed growing tunnel seen end-on along x
    n=6
    for i in range(n+1): X=x-w/2+w*i/n; pts=[(X,y+math.cos(a)*r,math.sin(a)*r*1.1+.4) for a in[j*math.pi/10 for j in range(11)]]; [rod('white',pts[j],pts[j+1],.05) for j in range(10)]
    vs=[(x+s*w/2,y+math.cos(j*math.pi/10)*r,math.sin(j*math.pi/10)*r*1.1+.4) for s in(-1,1) for j in range(11)]; add('glass',vs,[(j,j+1,j+12,j+11) for j in range(10)]); box('grey',x,y,0,w+.2,r*2+.2,.45)
    for z in(.5,1.5): box('grey',x,y,z,w*.94,r*1.0,.08); rocks(int(w*6),x-w*.45,x+w*.45,y-r*.55,y+r*.4,.18,.42,int(x*7+z*9),'plant') if z<1 else [sph('plant',(x-w*.42+w*.84*i/9,y-r*.36,z+.2),.24,10) for i in range(10)]
    for z in(1.42,2.5): box('grow',x,y-r*.2,z,w*.86,.2,.05)
def cfarm(L):
    w=[14,20,30,39,54][L-1]; berm(w); x=-w/2+2.4; lablock(x+.6,3.4,3.3,1,seed=L); q=x+3.2; n=[1,2,2,3,3][L-1]; u=5.2
    for i in range(n): ghouse(q+u/2,u-.4); q+=u
    tank(q+.9,1.8,.8,3.8,'sage',None,3); q+=2.2
    if L>=3:
        r=[0,0,4.7,5.6,8.4][L-1]; X=q+r+.2; geo(X,2.6,r,4 if L==5 else 3,.95,.03,.05,seed=L,strut='white'); cyl('concrete',(X,2.6,0),(X,2.6,.5),r*1.04,n=56); q=X+r+.6
        for z in(.5,r*.32,r*.6): R=math.sqrt(max(.1,1-(z/r)**2))*r*.78; cyl('grey',(X,2.6,z),(X,2.6,z+.12),R,n=40); [sph('plant',(X+math.cos(a)*R*.86,2.6+math.sin(a)*R*.86,z+.35),.34+.08*(int(a*9)%3),10) for a in[i*TAU/26 for i in range(26)]]; tor('grow',(X,2.6,z+r*.25),(0,0,1),R*.7,.04,40,5)
    for i in range({4:1,5:2}.get(L,0)): tank(min(q+.8,w/2-1-(0 if i else 2.4*({4:0,5:1}[L]))),1.8,1,8.6+i,'white','orange',4)
    lamp(w/2-.7,-2.2,4.4,.7)
def csolar(L):
    w=[14,20,30,40,48][L-1]; berm(w); n=[2,4,6,6,6][L-1]; x=-w/2+2.8
    for i in range(n): X=x+i*3.1; cyl('steel',(X,2,0),(X,2,2.3),.12,n=8); quad('solar',(X,1.8,2.9),V((2.8,0,.55)),V((0,1.5,1.9)),.1,(5,3))
    q=x+n*3.1; lablock(q+.4,3.6,3.2,1,seed=L); q+=3
    if L>=3: [ (box('dark',q+.8+i*2.2,1.5,0,1.9,2.6,1.9),box('orange',q+.8+i*2.2,1.5,1.2,1.92,2.62,.12)) for i in range(2)]; q+=4.6
    if L>=4: [heliostat(q+1.2+i*3.3,1.5,.8,-.1) for i in range(4)]
    if L>=5: truss((w/2-5,3,0),(w/2-5,3,21),2.2,w1=1.2); cyl('sunspot',(w/2-5,3,21),(w/2-5,3,23.6),1.1,n=30); cyl('dark',(w/2-5,3,23.6),(w/2-5,3,24),1.4,n=30); sph('beacon',(w/2-5,3,24.8),.2,8)
    lamp(w/2-.7,-2.2,4.6,.7)
for n,f in dict(hub=hub,mine=cmine,he3=che3,ice=cice,hab=chab,lab=clab,farm=cfarm,solar=csolar).items():
    for L in range(1,6): item(f'c_{n}{L}',26,lambda L=L,f=f:f(L),yaw=9,pitch=5,maxpx=1150,samples=36)
item('c_cont0',24,lambda:cont(0,0,0,'white',5),yaw=9,pitch=5); item('c_cont1',24,lambda:cont(0,0,0,'rust',5),yaw=9,pitch=5); item('c_cont2',24,lambda:cont(0,0,0,'blue',5),yaw=9,pitch=5)
# ================================================================= craft (drawn flat on, so modules join end to end)
def quilt(L,r,seed=1):       # soft-goods habitat drum
    rev('soft',(-L/2,0,0),(1,0,0),[(0,0),(0,r*.62),(L*.05,r*.86),(L*.12,r*.97),(L*.2,r),(L*.8,r),(L*.88,r*.97),(L*.95,r*.86),(L,r*.62),(L,0)],64)
    for i in range(9): X=-L*.36+L*.72*i/8; tor('foil' if i in(0,8) else 'soft',(X,0,0),(1,0,0),r*1.0,r*.022,64,6)
    for q in range(20): a=q*TAU/20; rod('seam',(-L*.38,math.cos(a)*r*1.012,math.sin(a)*r*1.012),(L*.38,math.cos(a)*r*1.012,math.sin(a)*r*1.012),r*.014)
    for s in(-1,1): rev('dark',(s*L/2-.12*r*(s>0),0,0),(1,0,0),[(0,0),(0,r*.64),(r*.12,r*.64),(r*.12,0)],44); tor('grey',(s*L*.485,0,0),(1,0,0),r*.72,r*.045,44)
    rev('orange',(L*.22,0,0),(1,0,0),[(0,r*1.03),(r*.1,r*1.03)],64)
    for i in range(3): X=(i-1)*L*.14; a=.3; cyl('dark',(X,-math.cos(a)*r*.95,math.sin(a)*r),(X,-math.cos(a)*r*1.07,math.sin(a)*r),r*.13,n=24); cyl('win',(X,-math.cos(a)*r,math.sin(a)*r),(X,-math.cos(a)*r*1.08,math.sin(a)*r),r*.09,n=24)
def smod(m):
    if m=='core': can(0,0,0,11.5,2.65,win=6,seed=3); can_ports(2.65,11.5); dish((3.6,-.3,3.9),.95,(.5,-.6,.5)); rod('steel',(3.6,0,2.5),(3.6,0,3.8),.08); cyl('dark',(-2.6,0,2.4),(-2.6,0,3.2),.85,.55); cyl('winblue',(-2.6,0,2.75),(-2.6,0,3.02),.78,.66)
    if m=='lab': can(0,0,0,8.5,2.1,stripe='stripeb',win=4,seed=5); [box(c,-2.4+i*1.6,-.2,-3.1,1.1,1.4,1.0) for i,c in enumerate(['white','dark','foil','white'])]; box('steel',0,-.2,-2.2,6,1.5,.16); rod('steel',(-1.9,0,2),(-1.9,0,2.9),.05); box('white',-1.9,0,2.8,.5,.3,.2)
    if m=='hab': quilt(7,3.0); box('white',-1.2,0,2.9,.9,.8,.45); box('dark',.6,0,2.9,.8,.8,.5)
    if m=='depot':
        for s in(-1,1): sph('alu',(s*1.8,0,0),1.78,48); rev('amber',(s*1.8,0,-.12),(0,0,1),[(0,1.795),(.24,1.795)],48); tor('steel',(s*1.8,0,0),(1,0,0),1.8,.05)
        cages(7.5,1.95)
    if m=='bio':
        can(0,0,0,8,2.2,stripe='sage',win=0,seed=8,greeb=False); a0=.35
        box('dark',0,-2.05,-1.0,5.2,.5,2.1); [ (box('grow',0,-2.34,-.42+i*.66,5,.04,.05),[sph('plant',(-2.3+j*.31,-2.32,-.85+i*.66),.17,8) for j in range(16)]) for i in range(3)]; [box('grey',-2.6+i*1.04,-2.36,-1,.06,.08,2.1) for i in range(6)]
        for q in range(9): a=q*TAU/9; P=[(math.cos(a)*1.7*math.cos(b),math.sin(a)*1.7*math.cos(b),2.05+1.7*math.sin(b)) for b in[i*math.pi/12 for i in range(7)]]; [rod('white',P[i],P[i+1],.04) for i in range(6)]
        sph('glass',(0,0,2.05),1.68,40,0); [box('grey',0,0,z,2.2-(z-2.1)*.5,1,.05) for z in(2.3,2.9)]; [sph('plant',(-1+i*.25,-.4,2.5+(i%2)*.6),.17,8) for i in range(9)]; box('grow',0,0,3.4,1.2,.1,.04)
    if m=='air': can(0,0,0,5,1.8,win=0,seed=4,stripe='orange'); cyl('grey',(0,-1.55,0),(0,-1.95,0),1.05,n=44); cyl('dark',(0,-1.9,0),(0,-1.98,0),.9,n=44); cyl('white',(0,-1.94,0),(0,-2.06,0),.78,n=44); tor('yellow',(0,-2.05,0),(0,1,0),.45,.04); [rail((-1.9,-1.35,1.2),(1.9,-1.35,1.2),.2,'yellow',.6,.025)]
    if m=='obs':
        can(0,0,0,7.5,2.0,stripe='stripeb',win=2,seed=6); d=V((-.42,-.1,-.9)).normalized(); p=V((.6,-.2,-2.3)); cyl('alu',p,p+d*4.6,.95,n=44); cyl('black',p+d*4.55,p+d*4.62,.82,n=44); tor('foil',p+d*3,d,.96,.05); tor('orange',p+d*4.5,d,.95,.05); [rod('steel',(s,0,-1.8),p+d*1.2+V((s*.8,0,0)),.11) for s in(-.7,.9)]; cyl('dark',p-d*.5,p,.6)
    if m=='silo': can(0,0,0,14,4.3,win=0,seed=11); rev('orange',(4.6,0,0),(1,0,0),[(0,4.32),(.5,4.32)],64); cyl('dark',(2.2,-4,.6),(2.2,-4.45,.6),1.7,n=48); cyl('alu',(2.2,-4.2,.6),(2.2,-4.6,.6),1.45,n=48)
    if m=='he3t': [ (sph('white',((i-1)*4.1,0,0),2.05,44),rev('sage',((i-1)*4.1,0,-.2),(0,0,1),[(0,2.07),(.4,2.07)],44),box('grey',(i-1)*4.1,0,2,.9,.7,.6)) for i in range(3)]; cages(14,2.6)
    if m=='vault': can(0,0,0,12,4.1,'vaultm',win=0,seed=12); [ (cyl('dark',(-3.4+i*2.2,-3.7,.3),(-3.4+i*2.2,-4.35,.3),.95,n=36),cyl(c,(-3.4+i*2.2,-4,.3),(-3.4+i*2.2,-4.45,.3),.72,n=36)) for i,c in enumerate(['stripeb','sage','blue','amber'])]; [box('grey',-4.2+i*2.1,-.5,3.9,1.8,3,.5) for i in range(5)]
    if m=='dock':
        can(-6,0,0,4,2.6,win=3,seed=13); [truss((-4,y,z),(8,y,z),.7,seg=16) for y in(-2.4,2.4) for z in(-3.9,3.9)]; [ (rod('steel',(x,y,-3.9),(x,y,3.9),.13)) for x in(-3.6,0,4,7.8) for y in(-2.4,2.4)]; [box('yellow',7.8,0,z-.3,.5,5.2,.6) for z in(-3.9,3.9)]; [box('lamp',x,-2.6,3.3,.5,.2,.14) for x in(-2,2,6)]
def can_ports(r,L):
    for z in(-1,1): cyl('dark',(0,0,z*r*.9),(0,0,z*(r+.55)),.95,n=32); tor('grey',(0,0,z*(r+.5)),(0,0,1),.95,.09)
    for x in(-L*.36,L*.36): box('dark',x,-.2,r*.9,.7,.7,.5); box('dark',x,-.2,-r*.9-.5,.7,.7,.5)
def cages(L,h):
    [truss((-L/2,y,z),(L/2,y,z),.42,seg=round(L/.7),r=.035) for y in(-1.2,1.2) for z in(-h,h)]
    for s in(-1,1): rev('dark',(s*(L/2)-.3*(s>0),0,0),(1,0,0),[(0,0),(0,h*.9),(.3,h*.9),(.3,0)],40); [rod('steel',(s*(L/2-.3),y,-h),(s*(L/2-.3),y,h),.08) for y in(-1.2,1.2)]
    cyl('grey',(-L/2,0,0),(L/2,0,0),.5,n=20)
SP=dict(mode='space')
for m,p in dict(core=46,lab=48,hab=52,depot=50,bio=50,air=60,obs=44,silo=34,he3t=34,vault=36,dock=32).items(): item(f's_{m}',p,lambda m=m:smod(m),**SP)
item('s_berth',60,lambda:(rev('dark',(-.5,0,0),(1,0,0),[(0,0),(0,.84),(1,.84),(1,0)],48),tor('grey',(-.3,0,0),(1,0,0),.95,.09),tor('grey',(.3,0,0),(1,0,0),.95,.09),tor('orange',(0,0,0),(1,0,0),.9,.05)),**SP)
def wing():     # one half of a solar wing, 10 long upward, 2.1 wide each side of the mast
    truss((0,.05,0),(0,.05,10),.24,seg=26,r=.018); 
    for s in(-1,1): quad('solar',(s*1.2,0,5.35),V((2,0,0)),V((0,0,9.1)),.03,(6,24),'foil')
    box('white',0,0,.55,4.4,.18,.25); box('white',0,0,9.85,4.4,.18,.2)
item('s_wing',42,wing,**SP); item('s_rad',42,lambda:([quad('radw',(0,0,.6+i*.94),V((2,0,0)),V((0,0,.88)),.06,(4,1),'grey') for i in range(6)],rod('steel',(0,-.05,0),(0,-.05,5.9),.05)),**SP)
item('s_truss',36,lambda:truss((-10,0,0),(10,0,0),1.3,seg=16,r=.06),**SP)
def ring(front):    # gravity ring, R=30 seen nearly edge-on, axis x (tilted for the ellipse)
    R=30; n=96; r=1.6; tl=-math.asin(3.4/30)
    ax=V((math.cos(tl),-math.sin(tl),0)); u=V((math.sin(tl),math.cos(tl),0)); z=V((0,0,1)); 
    for i in range(n):
        a,b=i*TAU/n,(i+1)*TAU/n; m=(a+b)/2
        if (math.cos(m)<0)!=front: continue
        p,q=u*math.cos(a)*R+z*math.sin(a)*R,u*math.cos(b)*R+z*math.sin(b)*R; o=(p+q).normalized(); cyl('white',p,q+(q-p)*.04,r,n=20,caps=False)
        if i%4==0: tor('grey',p,(q-p),r*1.02,.1,20,5)
        if i%8==5: tor('orange',p,(q-p),r*1.03,.09,20,5)
        for s in((1,) if front else (-1,)):
            c=(p+q)/2-u*0+V((.0,-1.5,0)); 
            if i%2: box('win' if i%3 else 'winoff',c.x,c.y-.02,c.z-.3,.7,.3,.6)
item('s_ring1',16,lambda:ring(True),mode='space',maxpx=1200); item('s_ring0',16,lambda:ring(False),mode='space',maxpx=1200)
def hubdrum(): can(0,0,0,12,2.35,win=5,seed=21,ends=False); [ (cyl('dark',(s*5.6-.4,0,0),(s*5.6+.4,0,0),2.85,n=48),tor('orange',(s*5.6,0,0),(1,0,0),2.86,.07)) for s in(-1,1)]
item('s_hub',40,hubdrum,**SP)
def depotball():
    geo(0,0,18,5,.12,9,.0,seed=5,full=True,srad=.006); sph('dark',(0,0,0),17.2,48); tor('grey',(0,0,0),(0,0,1),18.1,.45,96); tor('steel',(0,0,.9),(0,0,1),18.2,.09,96); [box('lamp',math.cos(a)*18.6,math.sin(a)*18.6,-.1,.5,.3,.2) for a in[math.pi+i*math.pi/14 for i in range(15)]]
    for s in(-1,1): rev('white',(s*16.5,0,0),(s,0,0),[(0,5.4),(1.6,3.4),(2.4,2.5),(4.9,2.5)],44); rev('dark',(s*20.9,0,0),(s,0,0),[(0,0),(0,2.9),(.5,2.9),(.5,0)],44); tor('orange',(s*21.1,0,0),(1,0,0),2.92,.09); [tor('grey',(s*(18.6+i),0,0),(1,0,0),2.52,.05) for i in range(3)]
    rod('steel',(-3,0,17.8),(-3,0,23),.12); dish((-1.8,-.6,21),1.5,(.5,-.6,.5)); box('grey',5.4,0,17,1,1,1.4); sph('beacon',(5.4,0,18.7),.3,10)
item('s_yard',26,depotball,mode='space',maxpx=1250,samples=48)
def capsule(): rev('white',(0,0,0),(1,0,0),[(0,0),(0,.7),(.5,.8),(2.9,1.95),(3.1,1.95)],52); rev('dark',(3.1,0,0),(1,0,0),[(0,1.97),(.35,1.9)],52); rev('white',(3.45,0,0),(1,0,0),[(0,1.8),(3.4,1.8),(3.4,0)],52); rev('orange',(3.8,0,0),(1,0,0),[(0,1.82),(.2,1.82)],52); [quad('solar',(5.4,-1.83,-.9+i*.62),V((2.6,0,0)),V((0,0,.55)),.03,(6,1),None) for i in range(4)]; [cyl('winoff',(1.9,-1.35,z),(1.9,-1.55,z),.26,n=20) for z in(-.4,.45)]; [box('dark',2.7,-.3,s*1.95-.15,.5,.6,.3) for s in(-1,1)]; bell((6.85,0,0),(1,0,0),.7,.2,.5)
item('s_capsule',60,capsule,**SP)
def sat(k):
    if k=='sat1':
        box('white',.5,0,-1,1.9,1.8,2.1); box('foil',-.62,0,-1,.7,1.82,2.1); box('grey',.5,0,1.1,2,1.9,.1); cyl('dark',(0,0,-1),(0,0,-1.9),.36,n=30); cyl('winblue',(0,0,-1.86),(0,0,-1.92),.27,n=30); [rod('steel',(1.45,0,z*.6),(2.5,0,z*.2),.04) for z in(-1,1)]; [quad('solar',(3.05+i*1.16,0,0),V((1.1,0,0)),V((0,0,1.5)),.05,(5,6),'foil') for i in range(3)]; rod('steel',(.9,0,1.1),(1.2,0,1.85),.02); dish((-.2,-.4,1.5),.45,(-.3,-.6,.7)); box('orange',.5,-.92,.6,1.3,.02,.12); [cyl('dark',(-.6+i*.3,0,1.1),(-.6+i*.3,0,1.45),.1) for i in range(2)]
    if k=='sat2':
        cyl('alu',(0,0,-1.4),(0,0,3.9),1.0,n=52); cyl('black',(0,0,3.86),(0,0,3.93),.9,n=52); tor('dark',(0,0,3.9),(0,0,1),1.0,.06); rev('white',(0,0,1.7),(0,0,1),[(0,1.02),(1.1,1.02)],52); quad('white',(-1.05,.2,4.5),V((.15,0,1.9)),V((0,1.6,0)),.05); box('foil',0,0,-3.2,2.6,2.4,1.8); rev('orange',(0,0,-.6),(0,0,1),[(0,1.01),(.14,1.01)],52); [ (rod('steel',(s*1.3,0,-2.2),(s*2.3,0,-2.2),.05),[quad('solar',(s*(2.95+i*1.2),0,-2.3),V((1.14,0,0)),V((0,0,1.6)),.05,(5,6),'foil') for i in range(3)]) for s in(-1,1)]; rod('steel',(0,0,-3.2),(-.1,0,-4),.05); dish((-.1,-.2,-4.2),.6,(-.4,-.6,-.6)); [tor('seam',(0,0,z),(0,0,1),1.0,.02) for z in(-.9,.3,1.2,3.1)]
    if k=='comm1':
        box('foil',0,0,-1.3,2.3,2,.7); box('white',0,0,-.6,2.3,2,1.3); box('foil',0,0,.7,2.3,2,.7); [box('winblue' if (i+j)%3 else 'grey',-.85+i*.43,-1.02,-.5+j*.6,.36,.05,.5) for i in range(5) for j in range(2)]; [ (dish((s*2.0,-.5,-.75),1.15,(s*.35,-.75,.5)),rod('steel',(s*1.1,0,-.6),(s*1.9,-.3,-.75),.06),[quad('solar',(s*(3.0+i*1.3),.3,.1),V((1.24,0,0)),V((0,0,1.9)),.05,(5,7),'foil') for i in range(4)],rod('steel',(s*1.1,.3,.1),(s*2.4,.3,.1),.05)) for s in(-1,1)]; [bell((x,0,-1.3),(0,0,-1),.5,.12,.24) for x in(-.6,0,.6)]; cyl('dark',(0,0,1.4),(0,0,1.8),.14,.26)
for k in('sat1','sat2','comm1'): item(f'sat_{k}',90,lambda k=k:sat(k),yaw=0,pitch=0,mode='space',maxpx=1150)
# ---- orbital colonies (Jovus, Aurelia)
def ocol(x0,x1): cyl('grey',(x0,0,0),(x1,0,0),.95,n=32); tor('dark',((x0+x1)/2,0,0),(1,0,0),1.0,.1)
def drum(x,z,r=3.3,h=4.6):      # expandable drum below the train, axis vertical
    cyl('grey',(x,0,z+h/2+1.6),(x,0,z+h/2),.7,n=24); rev('white',(x,0,z-h/2),(0,0,1),[(0,r*.7),(.5,r),(h-.5,r),(h,r*.7)],56); [ (cyl('grey',(x,0,z+s*h*.5-.2),(x,0,z+s*h*.5+.2),r*1.02,n=56)) for s in(-1,1)]; [tor('seam',(x,0,z-h*.4+h*.8*i/6),(0,0,1),r,.03,56,5) for i in range(7)]; rev('orange',(x,0,z-h*.16),(0,0,1),[(0,r*1.01),(.22,r*1.01)],56); wins(x,-r-.02,z+.4,5,.95,.6,.55,int(x*3+9)); cyl('dark',(x,0,z-h/2-.7),(x,0,z-h/2),.5)
def orb(m,L):
    W=dict(hab=[6.4,12.4,17.6,25.4,31],lab=[6.6,10.8,17.2,21,25],depot=[6.4,9.4,12.4,15.4,18.6],skimmer=[8,9.4,18,19.8,27.4],column=[6.8,8.4,11,12.6,15])[m][L-1]
    if m=='hab':
        n=[1,2,2,3,3][L-1]; X=[[0],[-3,3],[-4.6,4.6],[-9.4,0,9.4],[-9.4,0,9.4]][L-1]
        for x in X:
            with at(x,0,0): quilt(5.2,2.1)
        ocol(-W/2,X[0]-2.5); ocol(X[-1]+2.5,W/2); [ocol(X[i]+2.5,X[i+1]-2.5) for i in range(n-1)]
        mid=[] if L<3 else [0] if L==3 else [-4.7,4.7]
        for x in mid: cyl('white',(x,0,-1.6),(x,0,1.6),1.35 if L==3 else 1.2,n=40); drum(x,-5.6)
        if L==5: cyl('white',(-12,0,-13),(12,0,-13),1.0,n=40); [truss((s*12.6,0,-2),(s*12.6,0,-11),.8) for s in(-1,1)]; [ (_q(s*12.6,-13)) for s in(-1,1)]
    if m=='lab':
        A=[[('lab',0)],[('air',-3),('lab',1.9)],[('lab',-5.2),('air',.2),('bio',5.2)],[('lab',-5.2),('air',.2),('bio',5.2)],[('lab',-5.2),('air',.2),('bio',5.2)]][L-1]
        ocol(-W/2,W/2)
        for k,x in A:
            with at(x,0,0,s_={'lab':.68,'air':.68,'bio':.66}[k]): smod(k)
        if L>=4: truss((-1.6,0,-1.6),(-1.6,0,-4),.7); truss((3,0,-1.6),(3,0,-4),.7); cyl('white',(-4,0,-5.2),(5.4,0,-5.2),1.25,n=44); cyl('foil',(-5.8,0,-5.2),(-4,0,-5.2),1.35,n=44); tor('orange',(-3.2,0,-5.2),(1,0,0),1.27,.08); cyl('black',(5.35,0,-5.2),(5.5,0,-5.2),1.1,n=44)
        if L>=5: truss((8.4,0,-1.4),(8.4,0,-8.4),.6); dish((8.4,-.3,-9.2),2.9,(.5,-.6,-.6))
    if m=='depot':
        n=[2,3,4,5,5][L-1]; ocol(-W/2,W/2 if L<5 else 6)
        for (z0,k,o) in [(0,n,0)]+([(-6.1,4,0)] if L>=4 else []):
            for i in range(k):
                for z in(-1.15,1.35): x=(i-(k-1)/2)*(3.0)+o-(0 if L<5 else 1.4); sph('alu',(x,-(.4 if z<0 else 0),z0+z),1.3,40); rev('sage',(x,-(.4 if z<0 else 0),z0+z-.1),(0,0,1),[(0,1.31),(.2,1.31)],40)
            for s in(-1,1): box('dark',s*(k*1.5+.05)-(0 if L<5 else 1.4),0,z0-2.4,.3,2.6,5)
            [truss((-k*1.5-(0 if L<5 else 1.4),0,z0+z),(k*1.5-(0 if L<5 else 1.4),0,z0+z),.4) for z in(-2.6,2.7)]
        if L==5: can(7.4,0,0,3.4,2,stripe='sage',win=0)
    if m=='skimmer':
        n=[1,1,2,2,3][L-1]; can(0,0,0,W,1.5,win=min(12,int(W/1.2)),seed=L,rings=2+n*2)
        for i in range(n): x=(i-(n-1)/2)*8.8; rod('steel',(x-1.8,0,-1.4),(x-2.8,0,-2.8),.14); rod('steel',(x-2.8,0,-2.8),(x-1,0,-3.6),.14); sph('orange',(x-2.8,0,-2.8),.24,14); cyl('sage',(x+.6,0,-1.4),(x+.6,0,-3.7),.1,n=10); skim(x,-4.3,.62)
        if L>=4: [truss((s*(W/2-.5),0,-1.4),(s*(W/2-.5),0,-8),.6) for s in(-1,1)]; truss((-W/2,0,-7.9),(W/2,0,-7.9),.6)
    if m=='column':
        n=[3,4,5,6,7][L-1]; can(0,0,-0,W,1.35 if L<3 else 1.5,'alu','yellow',0,L); R=random.Random(L*5)
        for i in range(n):
            x=-W/2+W*(i+.5)/n; h=[6.8,5.4,6.4,7.6,5.2,6.6,5.0][i]+L*.16; tank(x,0,.42,h,'alu','yellow',6,z=1.2); [tor('dark',(x,0,1.2+h*f),(0,0,1),.62,.06,24) for f in(.35,.68)]; sph('beacon',(x,0,1.7+h),.13,8)
        for z in(3,4.6): cyl('grey',(-W/2+W*.5/n,.1,z),(W/2-W*.5/n,.1,z),.09,n=10)
        if L>=3: [(tank(-W*.32+i*1.7,0,.45,1.9,'alu','sage',2,z=-3.9),cyl('grey',(-W*.32+i*1.7,0,-2.2),(-W*.32+i*1.7,0,-1.2),.16,n=10)) for i in range(L-1)]
def _q(x,z):
    with at(x,0,z): quilt(5,2)
def skim(x,z,s):
    P=[(0,.25),(.8,.9),(3,1.5),(7,1.55),(10.4,1.0),(12.4,.12)]; 
    with at(x-3.9*s*1,0,z,s_=s):
        vs=[];n=20
        for a,r in P: vs+=[(a,math.cos(q*TAU/n)*r*1.2,math.sin(q*TAU/n)*r*(.72 if math.sin(q*TAU/n)>0 else .55)) for q in range(n)]
        f=[(i*n+q,i*n+(q+1)%n,(i+1)*n+(q+1)%n,(i+1)*n+q) for i in range(len(P)-1) for q in range(n)]; add('white',vs,[g for g in f if g[0]%n<n//2],True); add('carbon',vs,[g for g in f if g[0]%n>=n//2],True)
        box('winblue',9.6,-.7,.42,1.2,.5,.3); box('orange',4,-1.72,.25,3,.1,.16); bell((0,0,0),(-1,0,0),.9,.25,.6); add('white',[(1,0,.6),(3,0,1),(1.2,0,2.6),(.2,0,2.6)],[(0,1,2,3)]); 
OW=dict(hab=30,lab=32,depot=34,skimmer=32,column=36)
for m in OW:
    for L in range(1,6): item(f'o_{m}{L}',OW[m],lambda m=m,L=L:orb(m,L),mode='space',maxpx=1000,samples=36)
def jhub():
    with at(s_=6/11.5): smod('core')
    ocol(-3.75,-2.9); ocol(2.9,3.75)
item('o_jhub',60,jhub,**SP)
def reel(): cyl('white',(0,0,-3.3),(0,0,3.3),3.4,n=64); [cyl('dark',(0,0,z-.3),(0,0,z+.3),3.75,n=64) for z in(-3.6,3.6)]; [tor('grey',(0,0,z),(0,0,1),3.42,.05) for z in(-1.8,0,1.8)]; rev('orange',(0,0,-2.4),(0,0,1),[(0,3.43),(.24,3.43)],64); wins(0,-3.42,.6,5,1.1,.65,.55,3); [cyl('grey',(0,0,z),(0,0,z+s*.8),.9,.4) for z,s in((3.9,1),(-3.9,-1))]; ocol(-4.2,-3.2); ocol(3.2,4.2)
item('o_reel',46,reel,**SP); item('o_scoop',46,lambda:(skim(-2.4,0,1.06),[rev('alu',(-2.6+i*1.7,0,1.1),(1,0,0),[(0,0),(.2,.5),(1.2,.5),(1.4,0)],24) for i in range(2)],box('grey',2,0,.9,2.4,1.4,.8)),**SP)
item('o_ballast',40,lambda:([sph('alu',(x,y,z),1.3,36) for x in(-1.5,1.5) for z in(-1.4,1.4) for y in(0,)],[truss((-3.2,y,z),(3.2,y,z),.4) for y in(-1.4,1.4) for z in(-2.9,2.9)],[truss((x,y,-2.9),(x,y,2.9),.4) for x in(-3.1,3.1) for y in(-1.4,1.4)],sph('beacon',(0,0,3.7),.2,8)),**SP)
def jring(front):
    s=16/30
    with at(s_=s): ring(front)
item('o_jdrum',46,lambda:(can(0,0,0,7,1.7,win=4,seed=4,ends=False),[cyl('dark',(x-.2,0,0),(x+.2,0,0),2,n=44) for x in(-3.3,3.3)]),**SP)
item('o_climber',60,lambda:(box('white',0,0,-1.2,2,1.4,2.4),box('orange',0,0,-.1,2.02,1.42,.14),box('dark',0,0,1.2,1.2,1,.3),box('dark',0,0,-1.5,1.2,1,.3),wins(0,-.72,.4,2,.7,.45,.4,2)),**SP)
# ================================================================= rockets, in the pieces the game stacks
ROCK=dict(sounding=(.6,'white',[(6.6,3,'booster',0)],None),pathfinder=(.7,'carbon',[(7.6,9,'booster',1.0),(1.9,1,'upper',0)],(2.6,.78)),workhorse=(1.85,'white',[(21,9,'booster',3.2),(6.2,2,'upper',0)],(6.8,2.6)),voyager=(3.2,'white',[(25,7,'booster',3.6),(9.5,2,'nuclear',0)],(8.5,3.2)),colossus=(4.4,'alu',[(29,13,'booster',2.4),(9.5,3,'upper',2.4),(8,2,'nuclear',0)],(9.5,4.4)))
def rbody(k,s):     # a stage's tank section (above its engines), z=0 at its bottom
    W,mat,st,f=ROCK[k]; h,n,kind,_=st[s]; r=W/2; H=h-(W*.38*1.16+W*.21 if kind=='booster' else W*.5 if kind=='nuclear' else 0)
    rev(mat,(0,0,0),(0,0,1),[(0,0),(0,r),(H,r),(H,0)],72); e=W*.95
    for i in range(1,int(H/e)+1): tor('seam' if mat!='carbon' else 'grey',(0,0,min(H*.995,i*e)),(0,0,1),r,r*.010,72,5)
    rev('dark',(0,0,H*.0),(0,0,1),[(0,r*1.012),(W*.16,r*1.012)],72)
    a=math.radians(-62); box('grey' if mat!='carbon' else 'dark',math.cos(a)*r*1.0,math.sin(a)*r*1.0,H*.03,r*.11,r*.11,H*.94)
    if kind=='booster':
        rev('dark',(0,0,H*.93),(0,0,1),[(0,r*1.006),(H*.014,r*1.006)],72); rev('orange',(0,0,H*.90),(0,0,1),[(0,r*1.006),(max(H*.008,W*.06),r*1.006)],72)
        if k=='sounding': [add('dark',[(sx*r,0,0),(sx*r*2.3,0,-.15),(sx*r*2.3,0,.15),(sx*r,0,H*.2)],[(0,1,2,3)]) for sx in(-1,1)]
        elif k!='pathfinder':
            for a in(-112,-20,-160): a=math.radians(a); d=V((math.cos(a),math.sin(a),0)); t=V((-math.sin(a),math.cos(a),0)); p=d*r*1.03; L=W*2.3; vs=[p-t*r*.2,p+t*r*.2,p+t*r*.12+V((0,0,L)),p-t*r*.12+V((0,0,L))]; add('carbon',vs+[v+d*r*.12 for v in vs],[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    else: rev('orange',(0,0,H*.86),(0,0,1),[(0,r*1.006),(W*.05,r*1.006)],72); [box('dark',math.cos(a)*r*1.02,math.sin(a)*r*1.02,H*.8,r*.2,r*.2,r*.25) for a in(-2.6,-.5)]
    return H
def rinter(k,s):
    W,mat,st,f=ROCK[k]; h=st[s][3]; r=W/2; m='grey' if mat=='alu' else 'carbon'; rev(m,(0,0,0),(0,0,1),[(0,0),(0,r),(h,r),(h,0)],72); [box('dark',math.cos(a)*r,math.sin(a)*r,h*.04,r*.06,r*.06,h*.92) for a in[q*TAU/28 for q in range(28)]]; [tor('grey',(0,0,z),(0,0,1),r*1.0,r*.018,72) for z in(h*.02,h*.98)]
def reng(k,s):      # engines, hanging below z=0
    W,mat,st,f=ROCK[k]; h,n,kind,_=st[s]; r=W/2
    if kind=='booster':
        L=W*.38; rev('dark',(0,0,0),(0,0,-1),[(0,r),(W*.21,r*1.05),(W*.21,0)],72); P=[(0,0)] if n<7 else [(0,0)]; m=min(n-1,8) if n>=7 else n; R=r*(.68 if n>=7 else .5); b=W*(.135 if n>=7 else .2); z=-W*.21
        for q in range(m): a=q*TAU/m-math.pi/2+(.39 if n>=7 else .3); bell((math.cos(a)*R,math.sin(a)*R,z-L*.12),(0,0,-1),L*1.04,b*.42,b,'alu' if mat=='alu' else 'nozzle'); cyl('grey',(math.cos(a)*R,math.sin(a)*R,z),(math.cos(a)*R,math.sin(a)*R,z-L*.14),b*.55,n=16)
        if n>=7: bell((0,-r*.12,z-L*.12),(0,0,-1),L*1.04,b*.42,b,'alu' if mat=='alu' else 'nozzle')
    else:
        L=(.6 if kind=='nuclear' else .72)*W; z=0
        if kind=='nuclear': rev('steel',(0,0,W*.5),(0,0,-1),[(0,r*.98),(W*.5,r*.6),(W*.5,0)],60); [rod('steel',(math.cos(a)*r*.95,math.sin(a)*r*.95,W*.5),(math.cos(a+.3)*r*.6,math.sin(a+.3)*r*.6,0),W*.015) for a in[q*TAU/12 for q in range(12)]]; tor('orange',(0,0,W*.44),(0,0,1),r*.94,W*.012)
        else: rev('dark',(0,0,0),(0,0,-1),[(0,r*.94),(W*.05,r*.7),(W*.05,0)],60)
        bw=min(.44,.94/((n-1)*1.08+1)) if n>1 else .66
        for i in range(n): x=(i-(n-1)/2)*bw*1.08*W; bell((x,0,-.04*W),(0,0,-1),L-.04*W,bw*W*.17,bw*W*.5)
def rfair(k,half=0):
    W,mat,st,f=ROCK[k]
    if not f: h,r0,r=1.6,W/2,W/2
    else: h,r0,r=f[0],W/2,f[1]/2
    m='alu' if mat=='alu' else 'white'; P=[(0,0),(0,r0)]+([(h*.09,r)] if r>r0*1.02 else [])+[(h*.52,r)] if f else [(0,0),(0,r)]
    z0=h*.52 if f else 0; P+=[(z0+(h-z0)*t,r*max(0,(1-t**2.1))**.72) for t in[i/14 for i in range(1,15)]]
    rev(m,(0,0,0),(0,0,1),P,80); tor('seam',(0,0,h*.5),(0,0,1),r,r*.01,72,5) if f else 0
    if f: rev('orange',(0,0,h*.14),(0,0,1),[(0,r*1.005),(max(.05,h*.018),r*1.005)],80); [rod('seam',(0,-P[i][1]*1.003,P[i][0]),(0,-P[i+1][1]*1.003,P[i+1][0]),r*.012) for i in range(2,len(P)-1)]
PP=dict(sounding=90,pathfinder=80,workhorse=48,voyager=34,colossus=27)
for k,(W,m,st,f) in ROCK.items():
    for s,S in enumerate(st):
        item(f'r_{k}_b{s}',PP[k],lambda k=k,s=s:rbody(k,s),mode='rocket',maxpx=1100); item(f'r_{k}_e{s}',PP[k]*1.6,lambda k=k,s=s:reng(k,s),mode='rocket')
        if S[3]: item(f'r_{k}_i{s}',PP[k],lambda k=k,s=s:rinter(k,s),mode='rocket')
    item(f'r_{k}_f',PP[k]*1.2,lambda k=k:rfair(k),mode='rocket')
def freight():      # hull only: feet drawn by the game; z=0 at the engine exits
    w=1.05; [bell((x,y,.62),(0,0,-1),.62,.1,.3) for x,y in((-.62,.2),(.62,.2),(0,-.4))]; rev('dark',(0,0,.6),(0,0,1),[(0,0),(0,w*1.08),(.22,w)],60); rev('white',(0,0,.82),(0,0,1),[(0,w),(1.68,w)],60); [tor('seam',(0,0,z),(0,0,1),w,.01,60,5) for z in(1.3,1.9)]; rev('dark',(0,0,2.2),(0,0,1),[(0,w*1.005),(.12,w*1.005)],60); rev('orange',(0,0,2.03),(0,0,1),[(0,w*1.005),(.07,w*1.005)],60)
    rev('carbon',(0,0,2.5),(0,0,1),[(0,w),(1.9,w)],60); [box('dark',math.cos(a)*w,math.sin(a)*w,2.55,.05,.05,1.8) for a in[q*TAU/20 for q in range(20)]]; [box('grey',s*.36,-.99,2.62,.03,.06,1.64) for s in(-1.9,-.08,.08,1.9)]; box('win',-.5,-1.0,3.6,.2,.08,.2); [box('grey',0,-1.05,2.9+i*.55,.16,.05,.08) for i in range(3)]
    rev('grey',(0,0,4.4),(0,0,1),[(0,w*1.03),(.12,w*1.03)],60); [box('dark',s*1.12,0,4.3,.2,.3,.3) for s in(-1,1)]; rev('white',(0,0,4.52),(0,0,1),[(0,w),(.75,w*.62)],60); cyl('grey',(0,0,5.27),(0,0,5.49),w*.52,n=48); sph('beacon',(.3,0,5.55),.05,8); quad('radw',(-.32,-.84,4.9),V((.34,0,0)),V((0,.16,.3)),.02,(1,3),None)
item('r_freighter',110,freight)
item('r_tug',50,lambda:(can(0,0,0,4,.9,win=2,seed=3,greeb=False,rings=4),bell((-2,0,0),(-1,0,0),.7,.15,.4),box('foil',-.8,0,-1.2,1.2,.8,.4)),**SP)
# ================================================================= the Ark, by section (same metres as the game's)
def keel():
    x0,x1=-330,316; truss((x0,0,0),(x1,0,0),6.4,seg=108,r=.3); [ (box('grey',x,0,-6,1.6,9,12),box('orange',x,0,5.4,1.7,9.1,.5)) for x in range(-290,300,80)]; [cyl('grey',(x0,y,z),(x1,y,z),.45,n=10,caps=False) for y,z in((-2,1.6),(-2,-1.6))]
def adrive():
    cyl('steel',(-500,0,0),(-326,0,0),8.6,n=64)
    for i in range(16): x=-494+i*11; tor('dark' if i%2 else 'grey',(x,0,0),(1,0,0),11 if i%2 else 9.2,1.9 if i%2 else .9,64,10)
    [cyl('foil',(-496,math.cos(a)*10.5,math.sin(a)*10.5),(-330,math.cos(a)*10.5,math.sin(a)*10.5),.8,n=10) for a in[q*TAU/6 for q in range(6)]]
    for x,R in((-322,32),(-316,24),(-310,17),(-304,12)): cyl('dark',(x-2.4,0,0),(x+2.4,0,0),R,n=80); tor('grey',(x,0,0),(1,0,0),R,.9,80)
    for x in(-476,-386): 
        for s in(-1,1):
            box('dark',x,0,s*20-3.5,30,10,7)
            for i in range(9): quad('hotrad',(x,0,s*(28+i*10.6+1)),V((32,0,0)),V((0,0,10)),.5,(6,1),'grey')
            truss((x,-2,s*24),(x,-2,s*124),3,'grey',seg=30); box('dark',x,0,s*124-2.5,34,5,5)
    rev('black',(-501,0,0),(-1,0,0),[(0,8),(6,12)],64); rev('steel',(-500,0,0),(-1,0,0),[(0,9),(7,13.5)],64); tor('hot',(-505,0,0),(1,0,0),8,1.4,48)
def atanks():
    for X in(-196,-161.5,-119,-84): 
        for s in(-1,1): z=s*29; sph('dark',(X,0,z),15.4,48); geo(X,0,16,3,.1,9,0,z=z,seed=int(X+s*9),full=True,srad=.012); tor('grey',(X,0,z),(0,0,1),16.2,.7,72); tor('sage' if X<-190 else 'amber' if X<-100 else 'orange',(X,0,z+1.6),(0,0,1),16.2,.4,72); cyl('white',(X,0,s*4),(X,0,s*14.5),3.4,n=32); [box('lamp',X+q*6,-15.4,z-1,1,.6,.5) for q in(-1,0,1)]
    for i,x in enumerate((-284,-256,-228)):
        for s in(-1,1): h=[104,100,96][i]; truss((x,1,s*4),(x,1,s*(h+7)),2,seg=40); [quad('solar',(x+q*6.4,0,s*(8+h/2)),V((11.6,0,0)),V((0,0,h)),.3,(4,22),'foil') for q in(-1,1)]; box('white',x,0,s*(h+8)-.8,26,1.6,1.6)
def aring(front):
    R=82.5; n=120; 
    for X in(8,82):
        tl=-math.asin(11/88); u=V((math.sin(tl),math.cos(tl),0)); z=V((0,0,1)); ax=V((math.cos(tl),-math.sin(tl),0))
        for i in range(n):
            a,b=i*TAU/n,(i+1)*TAU/n; m=(a+b)/2
            if (math.cos(m)<0)!=front: continue
            c=V((X,0,0)); P=lambda t,r,k:c+(u*math.cos(t)+z*math.sin(t))*r+ax*k; w=6.4; r0,r1=77,88
            add('white',[P(a,r1,-w),P(b,r1,-w),P(b,r1,w),P(a,r1,w)],[(0,1,2,3)],True); add('grey',[P(a,r0,-w),P(b,r0,-w),P(b,r0,w),P(a,r0,w)],[(0,1,2,3)],True)
            for k in(-w,w): add('white',[P(a,r0,k),P(b,r0,k),P(b,r1,k),P(a,r1,k)],[(0,1,2,3)])
            for k in(-w-.15,w+.15):
                add('orange',[P(a,r1-1.4,k),P(b,r1-1.4,k),P(b,r1-.5,k),P(a,r1-.5,k)],[(0,1,2,3)])
                for rr in(80.4,84): e=(b-a)*.28; add('win' if (i*7+int(rr))%5 else 'winoff',[P(a+e,rr-.8,k*1.01),P(b-e,rr-.8,k*1.01),P(b-e,rr+.9,k*1.01),P(a+e,rr+.9,k*1.01)],[(0,1,2,3)])
            for rr in(79,83): add('winoff' if (i+int(rr))%3 else 'win',[P(a+.012,r0-.2,-3+(rr-79)),P(b-.012,r0-.2,-3+(rr-79)),P(b-.012,r0-.2,-1+(rr-79)),P(a+.012,r0-.2,-1+(rr-79))],[(0,1,2,3)])
            for rr in(-3.4,0,3.4): add('win' if (i*5+int(rr*2))%7<4 else 'winoff',[P(a+.013,r1+.12,rr-.7),P(b-.013,r1+.12,rr-.7),P(b-.013,r1+.12,rr+.7),P(a+.013,r1+.12,rr+.7)],[(0,1,2,3)])
            if i%10==0: [rod('grey',P(a,r1,-w),P(a,r1,w),.6)]
def ahub():
    rev('white',(-48,0,0),(1,0,0),[(0,0),(0,6),(4,9.6),(182,9.6),(186,6),(186,0)],64); [tor('seam',(-40+i*12,0,0),(1,0,0),9.65,.14,64) for i in range(15)]; [ (cyl('dark',(x-9,0,0),(x+9,0,0),12.4,n=64),tor('orange',(x-8,0,0),(1,0,0),12.5,.4),tor('orange',(x+8,0,0),(1,0,0),12.5,.4)) for x in(8,82)]; [cyl('win' if i%4 else 'winoff',(-34+i*6,-9.2,3),(-34+i*6,-9.7,3),.9,n=16) for i in range(27) if not any(abs(-34+i*6-x)<12 for x in(8,82))]; rev('orange',(24,0,0),(1,0,0),[(0,9.68),(1.6,9.68)],64)
def aspoke(): truss((0,0,11),(0,0,78),4.2,'grey',seg=16,r=.22); cyl('white',(0,0,11),(0,0,78),1.3,n=24); box('dark',0,0,74,8,6,4)
def abridge():
    for i in range(4):
        for s in(-1,1): x=163+i*21; box(['white','dark','foil','white','grey','white','dark','white'][i*2+(s>0)],x,0,s*17-7,18,16,14); box('orange',x,0,s*17+3,18.2,16.2,1); [box('grey',x+q*6,-8.2,s*17-6.6,.8,.8,13.2) for q in(-1,1)]; box('steel',x,0,s*8.4-.8,16,8,1.6)
    can(263,0,0,46,9,win=7,seed=31,rings=9); can(293,0,0,14,6.4,win=0,seed=32); sph('white',(305,0,0),9.4,56); cyl('winblue',(309.6,-3.2,2.2),(313.4,-4,2.8),4,2.6,32); [cyl('winblue',(302+i*4.4,-9,1.6),(302+i*4.4,-9.7,1.7),1.5,n=24) for i in range(3)]; tor('dark',(305,0,0),(1,0,0),9.6,.7,64); tor('orange',(299.4,0,0),(1,0,0),7.6,.5,64)
    truss((272,0,8),(272,0,30),2); dish((274,-2,33),7,(.6,-.6,.4)); cyl('dark',(250,0,-9),(250,0,-13.4),4,n=36)
def ashield():
    tl=math.asin(3.2/110)
    with at(0,0,0):
        for i,(x,R,m) in enumerate(((338,110,'grey'),(360,104,'foil'),(382,98,'alu'))):
            ax=V((math.cos(tl),-math.sin(tl),0)); rev(m,V((x,0,0))-ax*.7,ax,[(0,0),(0,R),(1.4,R),(1.4,0)],96,False); tor('grey',(x,0,0),ax,R,1.1,96); [tor('seam',(x,0,0),ax,R*f,.3,96) for f in(.33,.66)]
        cyl('dark',(312,0,0),(340,0,0),5,n=32); [ (truss((312,0,0),(338,0,s*60),2.4),[rod('steel',(338,0,s*q),(382,0,s*(q-6)),.4) for q in(30,60,92)]) for s in(-1,1)]
AK=dict(mode='space',maxpx=1900,samples=36)
item('a_keel',2.9,keel,**AK); item('a_drive',4.2,adrive,**AK); item('a_tanks',4.4,atanks,**AK); item('a_ring1',5,lambda:aring(True),**AK); item('a_ring0',5,lambda:aring(False),**AK); item('a_hub',6,ahub,**AK); item('a_spoke',5,aspoke,**AK); item('a_bridge',7,abridge,**AK); item('a_shield',4,ashield,**AK)

# ================================================================= the flight view's pad, the town, stowed payloads, depot doors
def front(L):
    D=16+6*L; F=D+16; H=4; Y=-9
    add('concrete',[(-F,Y-3,-H),(F,Y-3,-H),(D,Y,0),(-D,Y,0),(-D,7,0),(D,7,0),(F,7,-H),(-F,7,-H)],[(0,1,2,3),(3,2,5,4),(1,6,5,2),(7,0,3,4)])
    box('black',0,Y-1.6,-H,7,3,H-.7); box('concrete',0,Y-1.2,-.8,8,2.4,.8); n=int(D/2.6)
    for i in range(-n,n+1):
        if abs(i*2.6)>5: box('orange' if i%2 else 'dark',i*2.6,Y-.5,-.55,1.2,.5,.26)
    for s in(-1,1): box('black',s*(D+7),Y-2.7,-H,6.4,2.4,1.9); box('grey',s*(D+7),Y-2.6,-H+1.8,7.4,2.4,.4); rail((s*5.4,Y+.3,0),(s*(D-.5),Y+.3,0),1.1); truss((s*(D-2),2,0),(s*(D-2),2,11),1,seg=8); [box('lamp',s*(D-2)+q*.8,1.4,11+r*.7,.62,.3,.5) for q in(-1,0,1) for r in(0,1)]
    tor('grey',(0,-5,-.1),(0,0,1),3.3,.35); [box('steel',q*2.6,-6.4,0,.6,1,1.1) for q in(-1,1)]
for L in range(1,6): item(f'p_front{L}',11,lambda L=L:front(L),pitch=5,maxpx=1500)
def town(i):
    R=random.Random(i*7+1); w=[18,22,14,26,16,12][i]; h=[26,18,44,14,60,78][i]; d=14; m=['clad','white','grey','concrete','white','clad'][i]; box(m,0,0,0,w,d,h); [wins(0,-d/2-.05,2+q*3.4,int(w/2.6),2.5,1.7,1.5,q+i*9,.5) for q in range(int((h-2)/3.4))]; [box('grey',0,0,q*3.4+1,w+.2,d+.2,.35) for q in range(int(h/3.4))]; box('dark',R.uniform(-3,3),0,h,5,5,2.6)
    if h>40: rod('steel',(0,0,h),(0,0,h+12),.25); sph('beacon',(0,0,h+12),.6,8)
for i in range(6): item(f'p_town{i}',7,lambda i=i:town(i),yaw=20,pitch=3,samples=24)
def stow(k):       # riding on the rocket: 1 m wide-ish, standing on z=0
    if k=='sat': box('foil',0,0,0,2,1.8,.7); box('white',0,0,.7,2.1,1.9,2.4); [quad('solar',(s*1.12,-.1,1.9),V((0,1.6,0)),V((0,0,2.2)),.12,(4,6)) for s in(-1,1)]; quad('solar',(0,-1.0,1.9),V((1.7,0,0)),V((0,0,1.7)),.06,(5,5),'foil'); dish((0,-.3,3.5),.7,(.1,-.6,.8))
    if k=='tel': box('foil',0,0,0,2.4,2.2,1.6); cyl('alu',(0,0,1.6),(0,0,6.6),1,n=48); rev('white',(0,0,4.4),(0,0,1),[(0,1.02),(1.2,1.02)],48); cyl('dark',(0,0,6.6),(0,0,6.8),1.04,n=48); [quad('solar',(s*.7,-1.1,3.4),V((.6,0,0)),V((0,0,3)),.06,(2,8),'foil') for s in(-1,1)]
    if k=='pod': rev('white',(0,0,0),(0,0,1),[(0,0),(0,1.4),(.4,1.9),(3.6,1.9),(4.4,1.2),(4.4,0)],52); rev('orange',(0,0,3),(0,0,1),[(0,1.92),(.2,1.92)],52); [box('grey',math.cos(a)*1.9,math.sin(a)*1.9,.5,.16,.16,3) for a in[q*TAU/14 for q in range(14)]]; cyl('dark',(0,0,4.4),(0,0,4.7),.8,n=32)
    if k=='land': [rod('steel',(s*1.2,-.5,1),(s*2.1,-.9,0),.09) for s in(-1,1)]; rev('foil',(0,0,.5),(0,0,1),[(0,0),(0,1.5),(1.2,1.7),(1.2,0)],8,False); can2=rev('white',(0,0,1.7),(0,0,1),[(0,1.5),(2,1.5),(2.6,1),(2.6,0)],48); rev('orange',(0,0,2.1),(0,0,1),[(0,1.52),(.16,1.52)],48); [cyl('winoff',(q*.5,-1.42,3),(q*.5,-1.55,3),.2,n=20) for q in(-1,1)]
for k in('sat','tel','pod','land'): item(f'pl_{k}',70,lambda k=k:stow(k),mode='rocket')
def hexdoor(k):
    c=dict(silo='clad',he3t='white',vault='vaultm',dock='black',fuel='clad',cryo='white',empty='grey')[k]; s=dict(silo='orange',he3t='stripeb',vault='yellow',dock='steel',fuel='rust',cryo='sage',empty=None)[k]
    H=lambda r,y:[(math.cos(a*TAU/6)*r,y,math.sin(a*TAU/6)*r) for a in range(6)]
    add('dark',H(.86,-.02)+H(.86,.1),[(0,1,2,3,4,5)]); [cyl('grey',H(.8,-.05)[i],H(.8,-.05)[(i+1)%6],.06,n=8) for i in range(6)]; add(c,H(.72,-.06),[(0,1,2,3,4,5)])
    if k=='dock': box('lamp',0,-.1,.42,.7,.04,.06); box('white',-.05,-.1,-.14,.8,.05,.26); box('orange',.2,-.13,-.14,.06,.05,.26)
    else:
        box('seam',0,-.09,-.6,.03,.03,1.2); [box('dark',q*.3,-.1,-.05,.08,.05,.22) for q in(-1,1)]
        if s: box(s,0,-.09,.2,1.1,.03,.14)
        if k!='empty': cyl('beacon' if k in('silo','fuel') else 'winblue',(.42,-.08,-.38),(.42,-.12,-.38),.05,n=12)
for k in('silo','he3t','vault','dock','fuel','cryo','empty'): item(f'd_{k}',90,lambda k=k:hexdoor(k),mode='space',samples=30)
