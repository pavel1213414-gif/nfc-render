
import bpy,math,sys,random,json,os
from mathutils import Vector,Matrix
from bpy_extras.object_utils import world_to_camera_view
ARGS=sys.argv[sys.argv.index('--')+1:]
HERE=os.path.dirname(os.path.abspath(__file__))
A0,A1=[int(x) for x in ARGS[0].split(':')];SMP=int(ARGS[1]);RX,RY=[int(x) for x in ARGS[2].split('x')]
OUT=os.environ.get('OUT','/tmp/gb/out');os.makedirs(OUT,exist_ok=True)
ASSETS=os.environ.get('ASSETS',HERE+'/assets')
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=SMP;sc.cycles.use_denoising=True;sc.cycles.adaptive_threshold=.02
sc.cycles.max_bounces=8;sc.cycles.transparent_max_bounces=16;sc.cycles.transmission_bounces=8
sc.render.resolution_x=RX;sc.render.resolution_y=RY;sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=93
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=-.25
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background'];bg.inputs[0].default_value=(.008,.009,.014,1);bg.inputs[1].default_value=1
def mat(col,rough=.3,metal=0,em=0,alpha=1,trans=0):
    m=bpy.data.materials.new('m');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    if em:b.inputs['Emission Color'].default_value=(*col,1);b.inputs['Emission Strength'].default_value=em
    if trans:b.inputs['Transmission Weight'].default_value=trans;b.inputs['IOR'].default_value=1.4
    b.inputs['Alpha'].default_value=alpha
    return m
def brushed(col,rough=.26,bump=.05):
    m=mat(col,rough,1);nt=m.node_tree;b=nt.nodes['Principled BSDF']
    tc=nt.nodes.new('ShaderNodeTexCoord');mp=nt.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1,1,90)
    ns=nt.nodes.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=260;ns.inputs['Detail'].default_value=3
    bm=nt.nodes.new('ShaderNodeBump');bm.inputs[0].default_value=bump
    nt.links.new(tc.outputs['Object'],mp.inputs[0]);nt.links.new(mp.outputs[0],ns.inputs['Vector']);nt.links.new(ns.outputs[0],bm.inputs[2]);nt.links.new(bm.outputs[0],b.inputs['Normal'])
    return m
# ---- hall ----
bpy.ops.mesh.primitive_plane_add(size=80);fl=bpy.context.object
m=bpy.data.materials.new('fl');m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF']
b.inputs['Base Color'].default_value=(.018,.019,.023,1)
ns=nt.nodes.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=8;ns.inputs['Detail'].default_value=10
mr=nt.nodes.new('ShaderNodeMapRange');mr.inputs[3].default_value=.1;mr.inputs[4].default_value=.32;nt.links.new(ns.outputs[0],mr.inputs[0]);nt.links.new(mr.outputs[0],b.inputs['Roughness'])
bm=nt.nodes.new('ShaderNodeBump');bm.inputs[0].default_value=.05;nt.links.new(ns.outputs[0],bm.inputs[2]);nt.links.new(bm.outputs[0],b.inputs['Normal'])
fl.data.materials.append(m)
for (loc,sz) in (((0,14,4),(40,.3,9)),((-12,0,4),(.3,40,9)),((12,0,4),(.3,40,9)),((0,-16,4),(40,.3,9))):
    bpy.ops.mesh.primitive_cube_add(location=loc);o=bpy.context.object;o.scale=(sz[0]/2,sz[1]/2,sz[2]/2);o.data.materials.append(mat((.012,.013,.018),.6))
for y in (-8,-3,2,7,11):
    bpy.ops.mesh.primitive_cube_add(location=(0,y,6.8));o=bpy.context.object;o.scale=(9,.08,.04);o.data.materials.append(mat((.85,.92,1),.5,0,em=30))
for x in (-5.5,5.5):
    bpy.ops.mesh.primitive_cube_add(location=(x,0,.02));o=bpy.context.object;o.scale=(.05,16,.01);o.data.materials.append(mat((.6,.85,1),.5,0,em=12))
for i in range(-3,4):
    for j in (0,1):
        bpy.ops.mesh.primitive_cube_add(location=(i*1.7,13.8,2.2+j*1.7));o=bpy.context.object;o.scale=(.75,.02,.75);o.data.materials.append(mat((.8,.85,.9),.6,0,em=.3))
def area(loc,tgt,e,size,col):
    bpy.ops.object.light_add(type='AREA',location=loc);l=bpy.context.object;l.data.energy=e;l.data.color=col;l.data.size=size
    l.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area((-4.5,-3,4),(0,0,.8),520,2.4,(1,.9,.78));area((5,3,3.5),(0,0,.8),380,2.4,(.5,.72,1));area((0,-6,3),(0,0,1),170,4,(1,1,1));area((0,6,5),(0,0,.5),260,3,(1,.85,.7))
steel=brushed((.78,.8,.85));dark=mat((.12,.12,.14),.4,.6);amber=mat((1,.55,.12),.3,.8);cyan=mat((.2,.6,1),.3,.8);red=mat((1,.08,.05),.4,0,em=2.5);brass=brushed((.8,.55,.25),.3);rubber=mat((.03,.03,.035),.7,0)

def cyl(r,d,loc,m,par,v=64,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v,radius=r,depth=d,location=loc,rotation=rot);o=bpy.context.object;o.data.materials.append(m);bpy.ops.object.shade_smooth();bv=o.modifiers.new('b','BEVEL');bv.width=.012;bv.segments=2;o.parent=par;return o
def cone(r1,r2,d,loc,m,par):
    bpy.ops.mesh.primitive_cone_add(vertices=96,radius1=r1,radius2=r2,depth=d,location=loc);o=bpy.context.object;o.data.materials.append(m);bpy.ops.object.shade_smooth();o.parent=par;return o
def box(sz,loc,m,par,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot);o=bpy.context.object;o.scale=sz;o.data.materials.append(m);bv=o.modifiers.new('b','BEVEL');bv.width=.004;bv.segments=2;o.parent=par;return o
def ring(R,r,loc,m,par,rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,major_segments=96,minor_segments=24,location=loc,rotation=rot);o=bpy.context.object;o.data.materials.append(m);bpy.ops.object.shade_smooth();o.parent=par;return o
def gear(n,r,wd,loc,m,par,ph=0):
    vs=[];ro=r*1.1;ri=r*.9
    for i in range(n):
        a=2*math.pi*i/n+ph;da=2*math.pi/n
        for t,rr in ((0,ri),(.2,ro),(.5,ro),(.7,ri)):vs.append((rr*math.cos(a+t*da),rr*math.sin(a+t*da),-wd/2))
    me=bpy.data.meshes.new('g');me.from_pydata(vs,[],[list(range(len(vs)))]);ob=bpy.data.objects.new('g',me);sc.collection.objects.link(ob)
    s=ob.modifiers.new('s','SOLIDIFY');s.thickness=wd;s.offset=0
    bv=ob.modifiers.new('b','BEVEL');bv.width=wd*.08;bv.segments=2
    ob.location=loc;ob.data.materials.append(m);ob.parent=par;return ob
def emp(name,loc,par):
    e=bpy.data.objects.new(name,None);sc.collection.objects.link(e);e.location=loc;e.parent=par;return e
random.seed(5)
for i in range(30):
    a=random.uniform(0,6.28);r=random.uniform(2.6,5.0);p=(r*math.cos(a),r*math.sin(a)-.4,.04)
    if random.random()<.55:
        bpy.ops.mesh.primitive_cylinder_add(vertices=6,radius=.09,depth=.06,location=p,rotation=(0,0,random.uniform(0,3)));o=bpy.context.object;o.data.materials.append(steel)
    else:
        bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=.04,depth=.3,location=p,rotation=(math.pi/2,0,random.uniform(0,3)));o=bpy.context.object;o.data.materials.append(steel)
for p,n,r,m_ in (((-2.9,-1.4,.04),20,.35,brass),((3.1,-.6,.04),16,.28,amber),((-2.0,-2.6,.04),24,.4,steel)):
    gear(n,r,.06,p,m_,None,ph=random.random())
ENV=set(o.name for o in bpy.data.objects)
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co
cam.sensor_fit='VERTICAL';cam.dof.use_dof=True;ENV.add('c')
def aim(loc,tgt,f,ap):
    co.location=loc;co.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();cam.dof.focus_distance=(Vector(tgt)-Vector(loc)).length;cam.dof.aperture_fstop=ap;cam.lens=f
def lerp(a,b,u):return a+(b-a)*u
A={}

B_SRC=1
# ---------- builders ----------
def b_conv(R,u,spin=20,**k):
    for nm,z,mm,up,rot in (('imp',0,amber,1,u*spin),('tur',1.0,cyan,-1,-u*spin)):
        g=emp(nm,(0,0,z),R);g.rotation_euler=(0,0,math.radians(rot))
        cyl(1.0,.05,(0,0,0),mm,g);cyl(.2,.12,(0,0,0),steel,g)
        for i in range(40):
            a=2*math.pi*i/40;box((.55,.03,.18),(.62*math.cos(a),.62*math.sin(a),up*.1),mm,g,rot=(0,0,a+.6))
        ring(.9,.06,(0,0,up*.04),mm,g);ring(.3,.05,(0,0,up*.04),mm,g)
    cyl(.07,1.6,(0,0,.5),steel,R)
    o=ring(.62,.1,(0,0,.3),mat((1,.6,.1),.08,0,trans=1),R);o.scale=(1,1,1)
    A['imp']=emp('a1',(.7,0,.12),R);A['tur']=emp('a2',(.7,0,.92),R);A['oil']=emp('a3',(-.62,0,.3),R)
def hullbelt(R1,R2,D,bw,par,m_,plates=False):
    y1,y2=D/2,-D/2;pts=[]
    for i in range(90):
        t=2*math.pi*i/90;pts.append((R1*math.cos(t),y1+R1*math.sin(t)));pts.append((R2*math.cos(t),y2+R2*math.sin(t)))
    def cr(o,a,b):return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    P=sorted(set(pts));lo=[]
    for p in P:
        while len(lo)>=2 and cr(lo[-2],lo[-1],p)<=0:lo.pop()
        lo.append(p)
    up=[]
    for p in reversed(P):
        while len(up)>=2 and cr(up[-2],up[-1],p)<=0:up.pop()
        up.append(p)
    hull=lo[:-1]+up[:-1]
    if plates:
        per=[0]
        for i in range(len(hull)):
            a=hull[i];b=hull[(i+1)%len(hull)];per.append(per[-1]+math.hypot(b[0]-a[0],b[1]-a[1]))
        tot=per[-1];n=int(tot/.07);j=0
        for k in range(n):
            s=tot*k/n
            while per[j+1]<s:j+=1
            a=hull[j];b=hull[(j+1)%len(hull)];f=(s-per[j])/max(1e-6,per[j+1]-per[j])
            x=a[0]+(b[0]-a[0])*f;y=a[1]+(b[1]-a[1])*f;ang=math.atan2(b[1]-a[1],b[0]-a[0])
            box((.055,.02,bw),(x,y,0),m_,par,rot=(0,0,ang))
        return hull
    vs=[];fs=[];n=len(hull)
    for (x,y) in hull:vs.append((x,y,-bw/2));vs.append((x,y,bw/2))
    for i in range(n):
        j=(i+1)%n;fs.append((2*i,2*j,2*j+1,2*i+1))
    me=bpy.data.meshes.new('belt');me.from_pydata(vs,[],fs);ob=bpy.data.objects.new('belt',me);sc.collection.objects.link(ob)
    s=ob.modifiers.new('s','SOLIDIFY');s.thickness=.025;s.offset=1;ob.data.materials.append(m_);ob.parent=par
    for p in ob.data.polygons:p.use_smooth=True
    return hull
def b_cvt(R,u,r1=(.3,.3),r2=(.62,.62),plates=False,hot=0,**k):
    R1=lerp(*r1,u);R2=lerp(*r2,u);D=1.9;kk=2.75;d=.15;bw=.22
    for cy,r in ((D/2,R1),(-D/2,R2)):
        cone(r+kk*d,r,d,(0,cy,-(bw/2+d/2)),steel,R);cyl(.07,.9,(0,cy,0),dark,R)
    bm_=mat((.55,.02+.04*hot,.01),.5,0,em=.5+1.0*hot) if not plates else mat((.85,.15,.08),.25,1,em=.8)
    hull=hullbelt(R1,R2,D,bw,R,bm_,plates)
    A['belt']=emp('a1',(R1+.02,D/2-.1,0),R);A['cone']=emp('a2',(0,-D/2,-(bw/2+d)),R);A['cone2']=emp('a3',(-R1-.1,D/2,-(bw/2+d/2)),R)
def b_planet(R,u,**k):
    gear(16,.32,.16,(0,0,0),amber,R,ph=u*.7).rotation_euler=(0,0,math.radians(40*u))
    cr_=emp('car',(0,0,0),R);cr_.rotation_euler=(0,0,math.radians(18*u))
    for i in range(3):
        a=2*math.pi*i/3
        p=emp('pl%d'%i,(.57*math.cos(a),.57*math.sin(a),0),cr_);p.rotation_euler=(0,0,math.radians(-55*u))
        gear(12,.24,.16,(0,0,0),cyan,p)
        cyl(.05,.3,(0,0,0),steel,p)
    ring(1.0,.09,(0,0,0),steel,R);cyl(.07,.4,(0,0,0),steel,R)
    ring(.9,.05,(0,0,.1),dark,R);ring(.9,.05,(0,0,-.1),dark,R)
    A['sun']=emp('a1',(0,.1,.12),R);A['planet']=emp('a2',(.57,0,.12),R);A['ring']=emp('a3',(-1.0,0,0),R)
def b_pack(R,u,**k):
    g=lerp(.16,.015,u)
    for i in range(9):
        cyl(.8,.035,(0,0,i*(.035+g)),steel if i%2 else brass,R)
    top=9*(.035+g)
    cyl(.58,.2,(0,0,top+.12),amber,R);cyl(.1,.4,(0,0,top+.4),steel,R)
    ring(.86,.06,(0,0,top*.5),dark,R)
    ring(.62,.07,(0,0,top+.12),mat((1,.6,.1),.08,0,trans=1),R)
    A['piston']=emp('a1',(.5,0,top+.18),R);A['disc']=emp('a2',(.78,0,.1),R);A['oil']=emp('a3',(-.62,0,top+.12),R)
def b_gauge(R,u,n0=-110,n1=60,**k):
    R.rotation_euler=(math.radians(-28),0,0)
    cyl(.9,.14,(0,0,0),dark,R,rot=(math.pi/2,0,0));ring(.9,.07,(0,0,0),steel,R,rot=(math.pi/2,0,0))
    face=cyl(.82,.02,(0,-.075,0),mat((.9,.9,.85),.6,0,em=.5),R,rot=(math.pi/2,0,0))
    for i in range(25):
        a=math.radians(-135+270*i/24);hot=i>=19
        box((.03,.01,.12 if i%4==0 else .07),(.7*math.sin(a),-.09,.7*math.cos(a)),mat((1,.1,.05),.5,0,em=3) if hot else dark,R,rot=(0,-a,0))
    nd=emp('nd',(0,-.1,0),R);nd.rotation_euler=(0,math.radians(lerp(n0,n1,u)),0)
    box((.045,.012,.62),(0,0,.28),mat((1,.1,.05),.3,0,em=4),nd);cyl(.07,.04,(0,-.1,0),steel,R,rot=(math.pi/2,0,0))
    A['needle']=emp('a1',(.0,-.12,.55),nd);A['zone']=emp('a2',(.5,-.09,.5),R)
def b_clutch2(R,u,**k):
    gp=lerp(.18,.7,u)
    cyl(.95,.1,(0,0,0),dark,R);gear(18,.2,.2,(0,0,.1),steel,R)
    for z,mm,rr in ((gp,amber,.8),(2*gp,steel,.7),(3*gp,cyan,.62)):
        cyl(rr,.05,(0,0,z),mm,R);ring(rr,.035,(0,0,z),mm,R);gear(18,.16,.2,(0,0,z),steel,R)
    cyl(.05,3*gp+.8,(0,0,(3*gp+.8)/2),steel,R)
    A['c1']=emp('a1',(.8,0,gp),R);A['c2']=emp('a2',(.62,0,3*gp),R);A['fly']=emp('a3',(-.9,0,0),R)
def b_gears(R,u,**k):
    cyl(.09,1.9,(0,0,1.1),steel,R);cyl(.14,1.2,(0,0,.9),dark,R,v=48)
    gs=[(amber,.5,1.45),(cyan,.56,1.2),(amber,.62,.95),(cyan,.68,.7),(amber,.74,.45)]
    for i,(mm,r,z) in enumerate(gs):
        sgn=1 if i%2==0 else -1
        gear(26+i*2,r,.12,(0,0,z+.25),mm,R,ph=i*.1+sgn*u*.5)
        rr=.42;gear(int((26+i*2)*rr/r),rr,.12,(r+rr,0,z+.25),steel,R,ph=.05-sgn*u*.5)
    cyl(.06,1.5,(1.12,0,1.0),steel,R)
    A['odd']=emp('a1',(.45,0,1.7),R);A['even']=emp('a2',(.5,0,1.45),R);A['next']=emp('a3',(-.6,0,.95),R)
def b_watch(R,u,**k):
    R.rotation_euler=(math.radians(-28),0,0)
    cyl(.8,.22,(0,0,0),steel,R,rot=(math.pi/2,0,0));ring(.8,.07,(0,0,0),steel,R,rot=(math.pi/2,0,0))
    cyl(.7,.02,(0,-.12,0),mat((.92,.92,.88),.6,0,em=.6),R,rot=(math.pi/2,0,0))
    cyl(.1,.2,(0,0,.95),steel,R);cyl(.16,.08,(0,0,1.1),steel,R);cyl(.06,.2,(.62,0,.74),steel,R,rot=(0,.8,0))
    for i in range(12):
        a=2*math.pi*i/12;box((.03,.01,.12),(.6*math.sin(a),-.14,.6*math.cos(a)),dark,R,rot=(0,-a,0))
    h=emp('h',(0,-.15,0),R);h.rotation_euler=(0,math.radians(-u*300),0);box((.035,.01,.55),(0,0,.25),mat((1,.1,.05),.3,0,em=4),h)
    cyl(.06,.03,(0,-.16,0),dark,R,rot=(math.pi/2,0,0))
    A['hand']=emp('a1',(0,-.16,.5),h);A['crown']=emp('a2',(0,0,1.1),R)
def b_oil(R,u,**k):
    cyl(.45,.9,(0,0,.45),mat((.5,.04,.03),.35,.2),R);cyl(.47,.12,(0,0,.9),steel,R);cyl(.46,.08,(0,0,.06),steel,R)
    cyl(.46,.5,(0,0,.45),mat((.95,.9,.8),.7,0),R).scale=(1.001,1.001,1)
    cone(.12,.07,.4,(.42,0,1.05),steel,R).rotation_euler=(0,math.radians(55),0)
    box((.03,.012,1.4),(-.75,0,.7+0),steel,R,rot=(0,math.radians(8),0))
    for i in range(8):box((.05,.014,.015),(-.75-.05*0,0,.15+.12*i),dark,R)
    d=bpy.data.objects.new('d',None);bpy.ops.mesh.primitive_uv_sphere_add(radius=.06,location=(.86,0,lerp(1.9,.25,u)));dr=bpy.context.object;dr.scale=(1,1,1.35);dr.data.materials.append(mat((1,.6,.1),.05,0,trans=1));dr.parent=R
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=.3,depth=.04,location=(.86,0,.03));p=bpy.context.object;p.data.materials.append(mat((.1,.07,.02),.03,0));p.parent=R
    A['can']=emp('a1',(.3,.3,.7),R);A['dip']=emp('a2',(-.75,0,1.1),R);A['drop']=emp('a3',(.86,0,lerp(1.9,.25,u)),R)
def b_wheel(R,u,**k):
    R.location=(0,0,0)
    w_=emp('w',(0,0,.78),R);w_.rotation_euler=(0,math.radians(u*160),0)
    ring(.55,.28,(0,0,0),rubber,w_,rot=(0,math.pi/2,0));cyl(.5,.3,(0,0,0),steel,w_,rot=(0,math.pi/2,0));cyl(.12,.36,(0,0,0),dark,w_,rot=(0,math.pi/2,0))
    for i in range(5):
        a=2*math.pi*i/5;box((.2,.1,.4),(0,.28*math.sin(a),.28*math.cos(a)),dark,w_,rot=(-a,0,0))
    for x in (-.15,.15):box((.08,3.2,.008),(x,-1.6-u*.4,.01),mat((.01,.01,.012),.2,0),R)
    for i in range(7):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.15+.05*i,location=(.1*math.sin(i),-.3-.35*i-u*.4,.2+.18*i));s_=bpy.context.object;s_.data.materials.append(mat((.22,.22,.25),1,0));s_.parent=R
    A['tire']=emp('a1',(.28,0,.3),R);A['skid']=emp('a2',(0,-1.4,.05),R)
def b_heat(R,u,**k):
    h=mat((.38,.05+.05*(1-u),.012),.6,0,em=.05+.7*u*u)
    cyl(.9,.06,(0,0,0),h,R);ring(.9,.05,(0,0,0),h,R);ring(.6,.04,(0,0,0),h,R);gear(18,.2,.12,(0,0,0),steel,R)
    cyl(.9,.1,(0,0,-.1),dark,R)
    A['disc']=emp('a1',(.85,0,.05),R);A['hot']=emp('a2',(-.3,.5,.05),R)
def b_city(R,u,**k):
    random.seed(9)
    for gx in range(-4,5):
        for gy in range(0,7):
            if abs(gx)<1:continue
            h=random.uniform(.8,3.8);x=gx*1.1;y=gy*1.3+3
            box((.8,.8,h),(x,y,h/2),mat((.07,.08,.1),.5,0),R)
            for i in range(int(h*3)):
                if random.random()<.55:box((.1,.02,.1),(x+random.uniform(-.3,.3),y-.41,random.uniform(.1,h-.1)),mat((1,.8,.4),.5,0,em=18),R)
    for i in range(10):box((.12,.6,.01),(0,i*1.4-2,.02),mat((1,.8,.2),.5,0,em=3),R)
    R.location=(0,-u*1.2,0)
def b_trio(R,u,**k):
    for i,(fn,x) in enumerate(((b_conv,-1.05),(b_cvt,1.05),(b_gears,-.55))):
        s=emp('s%d'%i,(x,0,(3.9 if i==0 else .1)),R);s.scale=(.6,.6,.6);s.rotation_euler=(0,0,math.radians(u*20))
        if fn is b_conv:s.rotation_euler=(math.radians(-18),0,math.radians(u*20))
        if fn is b_cvt:s.rotation_euler=(math.radians(60),0,math.radians(-30+u*20));s.location=(1.05,0,2.5)
        if fn is b_gears:s.rotation_euler=(math.radians(-10),0,math.radians(-20+u*20))
        fn(s,u,r1=(.3,.3),r2=(.62,.62))
    A['t1']=emp('a1',(-1.05,0,4.3),R);A['t2']=emp('a2',(1.05,0,3.0),R);A['t3']=emp('a3',(-.55,0,.9),R)
B=dict(conv=b_conv,cvt=b_cvt,planet=b_planet,pack=b_pack,gauge=b_gauge,clutch2=b_clutch2,gears=b_gears,watch=b_watch,oil=b_oil,wheel=b_wheel,heat=b_heat,city=b_city,trio=b_trio)

exec(open(HERE+'/shots_old.py').read())   # SHOTS (procedural)
# ---------------- real-model support ----------------
KEEP=set(ENV);CACHE={};ROOTS={};BND={};FRONT=[1]
def gload(fn):
    before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=ASSETS+'/'+fn)
    return [o for o in bpy.data.objects if o not in before]
def wb(objs):
    mn=Vector((1e9,)*3);mx=Vector((-1e9,)*3)
    for o in objs:
        if o.type=='MESH':
            for c in o.bound_box:
                v=o.matrix_world@Vector(c);mn=Vector(map(min,mn,v));mx=Vector(map(max,mx,v))
    return mn,mx
def cached(key,fn,override=None,size=None):
    if key in CACHE:return ROOTS[key]
    objs=gload(fn);E=bpy.data.objects.new('E_'+key,None);sc.collection.objects.link(E)
    tops=[o for o in objs if o.parent is None]
    bpy.context.view_layer.update()
    if key=='ferrari':
        def cy(nm):
            ys=[]
            for o in objs:
                if o.type=='MESH' and any(nm in m.name for m in o.data.materials if m):ys.append(wb([o]))
            return sum((a.y+b.y)/2 for a,b in ys)/max(1,len(ys))
        FRONT[0]=1 if cy('Projector')>cy('Taillight') else -1
    mn,mx=wb(objs);off=Vector(((mn.x+mx.x)/2,(mn.y+mx.y)/2,mn.z))
    if size:
        s=size/(mx-mn).length*1.0
    for o in tops:o.location-=off
    for o in tops:o.parent=E
    bpy.context.view_layer.update();BND[key]=(mx-mn)
    if override:
        for o in objs:
            if o.type=='MESH':o.data.materials.clear();o.data.materials.append(override)
    CACHE[key]=objs;ROOTS[key]=E;KEEP.update(o.name for o in objs);KEEP.add(E.name)
    return E
def hide_all():
    for k,objs in CACHE.items():
        for o in objs+[ROOTS[k]]:o.hide_render=True;o.hide_viewport=True
def show(k):
    for o in CACHE[k]+[ROOTS[k]]:o.hide_render=False;o.hide_viewport=False
def place(E,par,loc,rot=(0,0,0),sc_=1):
    E.parent=par;E.location=loc;E.rotation_euler=rot;E.scale=(sc_,sc_,sc_)
def b_xray(R,u,yaw=-32,alpha_fix=None,gbhi=0,**k):
    car=cached('ferrari','ferrari.glb');show('ferrari')
    eng=cached('engine','four-cylinder-automotive-engine.glb',override=brushed((.5,.52,.56),.3));show('engine')
    gb=cached('gearbox','automotive-gearbox-transmission.glb',override=brushed((.7,.72,.76),.28));show('gearbox')
    car.parent=None;car.location=(0,0,0);car.rotation_euler=(0,0,math.radians(yaw));car.scale=(1,1,1)
    F=FRONT[0];rear=-F
    place(eng,car,(0,rear*.35,.52),(0,0,math.radians(90)),.30)
    place(gb,car,(0,rear*1.05,.50),(0,0,math.radians(90)),.28)
    a=alpha_fix if alpha_fix is not None else (1 if u<.22 else max(.08,1-(u-.22)/.30*.92))
    for m in set(m for o in CACHE['ferrari'] if o.type=='MESH' for m in o.data.materials if m):
        b=m.node_tree.nodes.get('Principled BSDF')
        if not b:continue
        if m.name=='Body_Color':
            b.inputs['Base Color'].default_value=(.9,.2,.03,1);b.inputs['Alpha'].default_value=a
        elif m.name in ('Glass_Gray','Projector_Glass','Taillight_Glass','Carbon_Fiber','Ferrari_Yellow'):
            b.inputs['Alpha'].default_value=min(1,a*1.0) if m.name!='Carbon_Fiber' else a
    for m in set(m for o in CACHE['gearbox'] for m in o.data.materials if m and o.type=='MESH'):
        b=m.node_tree.nodes['Principled BSDF']
        b.inputs['Emission Color'].default_value=(1,.5,.1,1);b.inputs['Emission Strength'].default_value=1.2*gbhi
    A['eng']=emp('a1',(0,rear*.35,.95),car);A['gbx']=emp('a2',(0,rear*1.05,.85),car);A['body']=emp('a3',(0,F*1.2,.6),car)
def b_gbreal(R,u,spin=40,scale=.85,anch=None,**k):
    E=cached('gearbox','automotive-gearbox-transmission.glb',override=brushed((.7,.72,.76),.28));show('gearbox')
    place(E,None,(0,0,0),(0,0,math.radians(35+spin*u)),scale)
    h=BND['gearbox']*scale
    for i,(nm,f) in enumerate((anch or {}).items()):
        A[nm]=emp('a%d'%i,(f[0]*BND['gearbox'].x/2,f[1]*BND['gearbox'].y/2,f[2]*BND['gearbox'].z),E)
B.update(xray=b_xray,gbreal=b_gbreal)
GBA=dict(shaft_a=(.0,-.5,.82),shaft_b=(.0,-.5,.5),shaft_c=(0,-.5,.18))
SHOTS.update(
 xray_car=dict(b='xray',cam=((6.8,-7.6,1.9),(0,0,.5),40,2.2),push=.3,orb=40),
 xray_car2=dict(b='xray',kw=dict(alpha_fix=.1,gbhi=1,yaw=200),cam=((5.6,-6.2,1.5),(0,-.7,.5),42,2.0),push=.3,orb=-35),
 gb_a=dict(b='gbreal',kw=dict(anch=GBA),cam=((3.4,-4.6,2.0),(0,0,.75),50,2.4),push=.25,orb=30),
 gb_b=dict(b='gbreal',kw=dict(spin=-30,anch=GBA),cam=((1.7,-2.7,1.2),(0,0,.7),60,1.6),push=.2,orb=-25),
 gb_c=dict(b='gbreal',kw=dict(spin=25,anch=GBA),cam=((-2.4,-3.0,1.0),(0,0,.7),55,1.8),push=.2,orb=35),
)
ALIAS={'cvt_hot2b':'cvt_hot2','heat2':'heat','clutch2_a2':'clutch2_a','hook_conv':'conv_c','hook_cvt':'cvt_hot','hook_gb':'gb_b'}
TL=json.load(open(HERE+'/shots.json'))
def find(F):
    for n,a,b in TL:
        if a<=F<b:return n,a,b
    return TL[-1]
FR=os.environ.get('FRAMES');RNG=[int(x) for x in FR.split(',')] if FR else range(A0,A1)
for F in RNG:
    name,a,b=find(F);S=SHOTS[ALIAS.get(name,name)];u=(F-a)/max(1,b-a-1)
    for o in list(bpy.data.objects):
        if o.name not in KEEP:bpy.data.objects.remove(o,do_unlink=True)
    hide_all();A.clear()
    root=bpy.data.objects.new('root',None);sc.collection.objects.link(root)
    rx,rz0,dz=S.get('rot',(0,0,0));root.rotation_euler=(math.radians(rx),0,math.radians(rz0+dz*u));root.location=S.get('loc',(0,0,0))
    B[S['b']](root,u,**S.get('kw',{}))
    e=.4*u+.6*(u*u*(3-2*u))
    loc,tgt,f,ap=S['cam'];L=Vector(loc);T=Vector(tgt);d=(L-T)*(1-S.get('push',.2)*e);d=Matrix.Rotation(math.radians(S.get('orb',0))*e,3,'Z')@d;aim(T+d,tgt,f,ap)
    bpy.context.view_layer.update()
    an={k:[(lambda p:(round(p.x*540,1),round((1-p.y)*960,1)))(world_to_camera_view(sc,co,v.matrix_world.translation))][0] for k,v in A.items()}
    json.dump(an,open(f'{OUT}/a_{F:05d}.json','w'))
    sc.render.filepath=f'{OUT}/f_{F:05d}.jpg';bpy.ops.render.render(write_still=True)
    print('frame',F,name,flush=True)
