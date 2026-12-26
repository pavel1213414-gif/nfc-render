import os,sys,math,time,random
BASE=os.path.dirname(os.path.abspath(__file__));AS=BASE+'/assets';OUT=os.environ.get('OUT',BASE+'/out');os.makedirs(OUT,exist_ok=True)
sys.path.insert(0,BASE)
import bpy
from mathutils import Vector,Matrix,Euler
import nfc_tl as TL
A=sys.argv[sys.argv.index('--')+1:]
MODE=A[0];SAMP=int(A[2]);RX,RY=[int(x) for x in A[3].split('x')]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=SAMP;sc.cycles.use_denoising=True
sc.render.resolution_x=RX;sc.render.resolution_y=RY;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=-.9
sc.cycles.max_bounces=6;sc.cycles.caustics_reflective=False;sc.cycles.caustics_refractive=False;sc.cycles.use_adaptive_sampling=True
sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=94
# ---------- world
W=bpy.data.worlds.new('w');sc.world=W;W.use_nodes=True
nn=W.node_tree.nodes;bg=nn['Background'];env=nn.new('ShaderNodeTexEnvironment');env.image=bpy.data.images.load(AS+'/pedestrian_overpass_1k.hdr')
W.node_tree.links.new(env.outputs['Color'],bg.inputs['Color']);bg.inputs['Strength'].default_value=.45
# ---------- helpers
def mat(c,r=.5,m=0,e=None,es=3,alpha=None,coat=0):
    M=bpy.data.materials.new('m');M.use_nodes=True;b=M.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=c;b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m
    if e:b.inputs['Emission Color'].default_value=e;b.inputs['Emission Strength'].default_value=es
    if alpha is not None:b.inputs['Alpha'].default_value=alpha
    if coat:b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.03
    return M
def bsdf(M):return M.node_tree.nodes['Principled BSDF']
def imgmat(path,ems=1.0):
    M=mat((0,0,0,1),.04,0,coat=1);n=M.node_tree.nodes;b=bsdf(M);tc=n.new('ShaderNodeTexCoord');t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(path)
    M.node_tree.links.new(tc.outputs['Generated'],t.inputs['Vector']);M.node_tree.links.new(t.outputs['Color'],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=ems;return M
def box(par,s,loc,m,bev=.0005,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object;o.scale=s;bpy.ops.object.transform_apply(scale=True)
    if bev>0:
        b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=6;b.limit_method='NONE'
    bpy.ops.object.shade_smooth();o.data.materials.append(m);o.parent=par;o.location=loc;o.rotation_euler=rot;return o
def cyl(par,r,h,loc,m,rot=(0,0,0),v=48):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,vertices=v);o=bpy.context.object;bpy.ops.object.shade_smooth();o.data.materials.append(m);o.parent=par;o.location=loc;o.rotation_euler=rot;return o
def sph(par,r,loc,m,seg=16):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,segments=seg,ring_count=seg//2);o=bpy.context.object;bpy.ops.object.shade_smooth();o.data.materials.append(m);o.parent=par;o.location=loc;return o
def emp(par=None,loc=(0,0,0)):
    e=bpy.data.objects.new('e',None);sc.collection.objects.link(e);e.parent=par;e.location=loc;return e
def spiral(par,r0,r1,turns,rad,m,sx=1,sy=1.15,ppt=48):
    cv=bpy.data.curves.new('c','CURVE');cv.dimensions='3D';cv.bevel_depth=rad;cv.bevel_resolution=3;sp=cv.splines.new('POLY');N=turns*ppt;sp.points.add(N);P=[]
    for i in range(N+1):
        u=i/N;a=u*turns*2*math.pi;r=r0+(r1-r0)*u;c,s=math.cos(a),math.sin(a);k=1/((abs(c)**4+abs(s)**4)**.25);p=(c*k*r*sx,s*k*r*sy,0);sp.points[i].co=(*p,1);P.append(p)
    o=bpy.data.objects.new('sp',cv);sc.collection.objects.link(o);o.parent=par;o.data.materials.append(m);return o,P
# ---------- materials
cu=mat((.9,.42,.2,1),.2,1);gold=mat((.95,.72,.3,1),.25,1);blk=mat((.01,.01,.012,1),.3,.3);pcbm=mat((.02,.13,.09,1),.4,.2)
CYE=(0.15,.75,1,1)
def emis(c,s):return mat((0,0,0,1),.5,0,e=c,es=s)
# titanium with fine brushed bump
ti=mat((.6,.58,.55,1),.33,1);_n=ti.node_tree.nodes;_nt=_n.new('ShaderNodeTexNoise');_nt.inputs['Scale'].default_value=1500;_nt.inputs['Detail'].default_value=4;_bm=_n.new('ShaderNodeBump');_bm.inputs['Strength'].default_value=.04
ti.node_tree.links.new(_nt.outputs['Fac'],_bm.inputs['Height']);ti.node_tree.links.new(_bm.outputs['Normal'],bsdf(ti).inputs['Normal'])
# wood counter
wd=mat((.3,.16,.07,1),.42,0,coat=.25);_n=wd.node_tree.nodes;_L=wd.node_tree.links
tcw=_n.new('ShaderNodeTexCoord');mp=_n.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1,9,1);wv=_n.new('ShaderNodeTexWave');wv.wave_type='BANDS';wv.bands_direction='X';wv.inputs['Scale'].default_value=14;wv.inputs['Distortion'].default_value=7;wv.inputs['Detail'].default_value=3;wv.inputs['Detail Scale'].default_value=2
nz=_n.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=60;nz.inputs['Detail'].default_value=8;ramp=_n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.05,.02,.008,1);ramp.color_ramp.elements[1].color=(.26,.12,.05,1)
mix=_n.new('ShaderNodeMath');mix.operation='ADD';bm2=_n.new('ShaderNodeBump');bm2.inputs['Strength'].default_value=.12;bm2.inputs['Distance'].default_value=.002
_L.new(tcw.outputs['Object'],mp.inputs['Vector']);_L.new(mp.outputs['Vector'],wv.inputs['Vector']);_L.new(mp.outputs['Vector'],nz.inputs['Vector']);_L.new(wv.outputs['Fac'],mix.inputs[0]);_L.new(nz.outputs['Fac'],mix.inputs[1])
_L.new(mix.outputs['Value'],ramp.inputs['Fac']);_L.new(ramp.outputs['Color'],bsdf(wd).inputs['Base Color']);_L.new(mix.outputs['Value'],bm2.inputs['Height']);_L.new(bm2.outputs['Normal'],bsdf(wd).inputs['Normal'])
# ---------- room: counter, wall, bokeh
box(None,(14,24,.06),(0,8,-.03),wd,0)
box(None,(30,.2,10),(0,15,4),mat((.05,.035,.03,1),.8,0),0)
rnd=random.Random(3)
for i in range(46):
    c=rnd.choice([(1,.62,.25,1),(1,.8,.5,1),(1,.45,.15,1),(1,.9,.75,1)]);s=rnd.uniform(.09,.26)
    sph(None,s,(rnd.uniform(-6,6),rnd.uniform(9,13),rnd.uniform(.2,2.6)),emis(c,rnd.uniform(5,14)),12)
# ---------- terminal
TILT=math.radians(20);TCP=Vector((0,0,.040))
NRM=Vector((0,-math.sin(TILT),math.cos(TILT)))
RXT=Matrix.Rotation(TILT,3,'X')
TERM=emp(None,TCP);TERM.rotation_euler=(TILT,0,0)
dk=mat((.03,.032,.037,1),.35,.6)
TB=mat((.03,.032,.037,1),.35,.6,alpha=1.0)
TB_=box(TERM,(.080,.170,.016),(0,0,0),TB,.007)
tscr_w=imgmat(AS+'/scr_pos.png',.85);tscr_o=imgmat(AS+'/scr_pos_ok.png',.9)
TPL=box(TERM,(.074,.164,.0016),(0,0,-.0015),mat((.05,.052,.058,1),.5,.4),.002)
TS1=box(TERM,(.070,.118,.0004),(0,-.012,.0083),tscr_w,.002);TS2=box(TERM,(.070,.118,.0004),(0,-.012,.0083),tscr_o,.002)
TLED=[box(TERM,(.006,.0016,.0006),(-.012+i*.008,.071,.0083),emis((.2,.85,1,1),4),.0003) for i in range(4)]
tcoil,TP=spiral(TERM,.012,.030,6,.00045,cu,1.0,1.15);tcoil.location=(0,.040,.0);TCOIL=tcoil
BASE_=box(None,(.056,.07,.03),(0,.045,.015),mat((.02,.02,.024,1),.5,.4),.006)
# ruler
RUL=emp(None,(.058,0,0))
box(RUL,(.004,.012,.14),(0,0,.07),mat((.9,.78,.35,1),.4,0),.0004)
for i in range(0,14):
    box(RUL,(.0045,.007 if i%5 else .011,.0008),(0,-.006+0,.0+i*.01),mat((.1,.08,.04,1),.6,0),0)
# ---------- phone
PH=emp(None)
FRAME=box(PH,(.0715,.1495,.0080),(0,0,0),ti,.0095)
FBARS=[box(PH,(.0012,.1495,.0080),(x,0,0),ti,.0004) for x in(.03515,-.03515)]+[box(PH,(.0715,.0012,.0080),(0,y,0),ti,.0004) for y in(.07415,-.07415)]
for y in(.073,-.073):box(PH,(.0655,.0007,.0082),(0,y,0),mat((.03,.03,.035,1),.5,.2),.0002)
box(PH,(.0006,.012,.0035),(-.0358,.04,0),ti,.0002);box(PH,(.0006,.020,.0035),(-.0358,.015,0),ti,.0002);box(PH,(.0006,.020,.0035),(-.0358,-.01,0),ti,.0002);box(PH,(.0006,.028,.0038),(.0358,.03,0),ti,.0002)
box(PH,(.013,.0012,.003),(0,-.0752,0),mat((.004,.004,.005,1),.6,0),.0005)
box(PH,(.0705,.1485,.0003),(0,0,.0042),mat((.002,.002,.003,1),.05,.2,coat=1),.008)
PS={0:box(PH,(.0685,.1465,.0003),(0,0,.00435),imgmat(AS+'/scr_pay.png',.9),.0075),1:box(PH,(.0685,.1465,.0003),(0,0,.00435),imgmat(AS+'/scr_ok.png',.9),.0075),2:box(PH,(.0685,.1465,.0003),(0,0,.00435),imgmat(AS+'/scr_face.png',.9),.0075)}
box(PH,(.016,.0044,.0002),(0,.0650,.0046),mat((0,0,0,1),.2,0),.0021)
BK=mat((.78,.76,.72,1),.38,.05,alpha=1.0,coat=.4);BACK=box(PH,(.0705,.1485,.0006),(0,0,-.0041),BK,.0085)
CAMP=box(BACK,(.032,.032,.0013),(-.0165,.0525,-.001),mat((.3,.29,.29,1),.07,.3,coat=1),.007)
ring=mat((.62,.6,.58,1),.22,1)
for a,b in[(-.008,.008),(-.008,-.008),(.008,0)]:
    cyl(CAMP,.0072,.0020,(a,b,-.0010),ring,(0,0,0),48);cyl(CAMP,.0056,.0022,(a,b,-.0012),mat((.006,.006,.008,1),.1,1),(0,0,0),48);cyl(CAMP,.0046,.0024,(a,b,-.0013),mat((.003,.004,.012,1),.02,1,e=(.05,.1,.4,1),es=.3),(0,0,0),48)
cyl(CAMP,.0017,.0015,(.0118,.011,-.001),mat((1,.95,.8,1),.3,0,e=(1,.95,.8,1),es=.6),(0,0,0),20)
INT=[]
INT.append(box(PH,(.056,.056,.0007),(0,.040,-.0033),mat((.07,.07,.08,1),.5,.3),.001))
sp_,PP=spiral(PH,.0125,.0265,6,.00032,cu,1.0,1.15);sp_.location=(0,.040,-.00365);INT.append(sp_);PCOIL=sp_
INT.append(box(PH,(.060,.066,.0038),(0,-.030,-.0006),mat((.06,.065,.08,1),.5,.4),.002))
BRD=box(PH,(.060,.046,.0009),(0,.008,.0008),pcbm,.001);INT.append(BRD)
CHIP=box(PH,(.012,.012,.0012),(.018,.012,.0017),blk,.0004);INT.append(CHIP);CHM=mat((0,0,0,1),.3,0,e=(.2,.85,1,1),es=0);INT.append(box(PH,(.006,.006,.0003),(.018,.012,.0025),CHM,.0002))
for i in range(11):INT.append(box(PH,(.004+.002*(i%3),.003,.0006),(-.026+i*.0048,-.008+(i%4)*.0035,.0014),gold if i%2 else blk,.0002))
# dots for induced current along phone coil
DOTS=[sph(PH,.0009,(0,0,0),emis((.3,.85,1,1),10),8) for _ in range(26)]
# ---------- field rings, text, pad, bank
RINGS=[];RM=[]
for k in range(6):
    bpy.ops.curve.primitive_bezier_circle_add(radius=1);o=bpy.context.object;o.data.bevel_depth=.0006;o.data.bevel_resolution=3;m=emis((.2,.7,1,1),0);o.data.materials.append(m);o.parent=TERM;RINGS.append(o);RM.append(m)
def text(t,col):
    cv=bpy.data.curves.new('t','FONT');cv.body=t;cv.size=.011;cv.extrude=.0003;cv.align_x='CENTER';cv.align_y='CENTER'
    o=bpy.data.objects.new('t',cv);sc.collection.objects.link(o);m=emis(col,0);o.data.materials.append(m);return o,m
TOK,TOKM=text('A7F3 9C21',(.2,.85,1,1));SIG,SIGM=text('SIG 9F2C 41B8 D07E',(.4,.95,.6,1))
PAD=emp(None,(.42,0,0));cyl(PAD,.048,.008,(0,0,.004),mat((.07,.07,.08,1),.45,.3),(0,0,0),64);PADL=cyl(PAD,.040,.0009,(0,0,.0083),emis((.2,.8,1,1),2),(0,0,0),64)
BANK=emp(None,(2.0,.4,0));box(BANK,(.09,.07,.2),(0,0,.1),mat((.06,.065,.075,1),.4,.7),.004);BL=[]
for i in range(9):
    box(BANK,(.08,.002,.014),(0,-.0355,.02+i*.02),mat((.14,.15,.17,1),.4,.8),.0004)
    for k in range(4):BL.append(box(BANK,(.003,.0015,.003),(-.028+k*.008,-.0368,.02+i*.02),emis((.2,.9,.5,1) if (i+k)%3 else (.2,.7,1,1),6),.0005))
OKM=emis((.2,1,.5,1),0);box(BANK,(.04,.002,.02),(0,-.0358,.19),OKM,.0006)
# ---------- lights
def light(loc,E,sz,col,tgt=(0,0,.04),shape='RECTANGLE',sy=None):
    bpy.ops.object.light_add(type='AREA',location=loc);l=bpy.context.object;l.data.energy=E;l.data.shape=shape;l.data.size=sz;l.data.color=col
    if sy:l.data.size_y=sy
    c=l.constraints.new('TRACK_TO');t=emp(None,tgt);c.target=t;c.track_axis='TRACK_NEGATIVE_Z';c.up_axis='UP_Y';return l
light((-.7,-.8,.9),90,.5,(1,.9,.8));light((.9,.9,.55),70,.3,(1,.7,.45),sy=.9);light((.6,-.9,.4),18,.6,(.7,.85,1))
light((2.0,-.5,.5),50,.4,(1,.9,.8),(2.0,.4,.1));light((.42,-.5,.5),45,.4,(1,.9,.8),(.42,0,.02))
# ---------- camera
cam=bpy.data.cameras.new('c');CO=bpy.data.objects.new('cam',cam);sc.collection.objects.link(CO);sc.camera=CO;cam.sensor_fit='VERTICAL';cam.sensor_height=24;cam.clip_start=.004;cam.dof.use_dof=not os.environ.get('NODOF')
TGT=emp(None);tc=CO.constraints.new('TRACK_TO');tc.target=TGT;tc.track_axis='TRACK_NEGATIVE_Z';tc.up_axis='UP_Y'
for o in(TOK,SIG):
    c=o.constraints.new('TRACK_TO');c.target=CO;c.track_axis='TRACK_Z';c.up_axis='UP_Y'
# ---------- apply state
def setalpha(M,a):bsdf(M).inputs['Alpha'].default_value=a
def hide(o,h):
    o.hide_render=h
    for c in o.children_recursive:c.hide_render=h
def apply(p,t,fr):
    pd=p['pd'];fl=p['pflip'];R=Matrix.Rotation(fl,3,'Y')
    if p['loc']==0:
        off=RXT@Vector((p['pox'],p['poy'],0));c=TCP+NRM*(.009+.0043+pd)+off;PH.location=c;PH.rotation_euler=(RXT@R).to_euler()
    else:
        PH.location=Vector((.42+p['pox'],p['poy'],.008+.0043+pd));PH.rotation_euler=R.to_euler()
    for k,o in PS.items():o.hide_render=(k!=int(round(p['scr'])))
    TS1.hide_render=(int(round(p['pscr']))!=0) or p['tshell']<.9;TS2.hide_render=(int(round(p['pscr']))!=1) or p['tshell']<.9
    for l in TLED:l.hide_render=p['tshell']<.9
    setalpha(TB,p['tshell']);tc_vis=p['tshell']<.99;TCOIL.hide_render=not tc_vis;TB_.hide_render=p['tshell']<.5;TPL.hide_render=not tc_vis
    sh=p['shell'];setalpha(BK,sh);xr=sh<.99;BACK.hide_render=sh<.5
    CAMP.hide_render=xr and sh<.9
    FRAME.hide_render=xr
    for b_ in FBARS:b_.hide_render=not xr
    for o in INT:o.hide_render=not xr
    for d in DOTS:d.hide_render=not(xr and p['cur']>.02)
    if xr and p['cur']>.02:
        n=len(PP)
        for i,d in enumerate(DOTS):
            u=((i/len(DOTS))+t*.55)%1;q=PP[int(u*(n-1))];d.location=(q[0],q[1]+.040,-.00365);bsdf(d.data.materials[0]).inputs['Emission Strength'].default_value=12*p['cur']
    bsdf(CHM).inputs['Emission Strength'].default_value=18*p['chip']*(.6+.4*math.sin(t*14))
    # field rings
    for k,(o,m) in enumerate(zip(RINGS,RM)):
        ph=(t*.8+k/len(RINGS))%1;ri=p['ring']
        o.hide_render=ri<.02;o.scale=(.012+ph*.07,.012*1.15+ph*.08,1);o.location=(0,.045,.010+ph*.035)
        bsdf(m).inputs['Emission Strength'].default_value=ri*12*(1-ph)**1.4
    ruler=p['ruler']>.5;hide(RUL,not ruler)
    a=TILT
    RUL.location=(.058,0,0)
    # text
    base=TCP+NRM*(.095+pd if p['loc']==0 else .1)
    TOK.location=base+Vector((0,0,0));SIG.location=base+Vector((0,0,-.016))
    TOK.hide_render=p['tok']<.02;SIG.hide_render=p['sig']<.02
    r=p['red'];tc_=(.2+.8*r,.85-.7*r,1-.9*r,1);bsdf(TOKM).inputs['Emission Color'].default_value=tc_;bsdf(TOKM).inputs['Emission Strength'].default_value=7*p['tok']
    bsdf(SIGM).inputs['Emission Strength'].default_value=7*p['sig']
    rr=random.Random(fr//2+7);TOK.data.body='A7F3 9C21' if (p['tok']>.97 and fr%7>1) else ' '.join(''.join(rr.choice('0123456789ABCDEF') for _ in range(4)) for _ in range(2))
    bsdf(PADL.data.materials[0]).inputs['Emission Strength'].default_value=2+6*(p['loc']==1)*min(1,p['cur']+.2)
    bsdf(OKM).inputs['Emission Strength'].default_value=10*p['bank']
def setcam(c):
    tx,ty,tz,d,az,el,lens=c;az=math.radians(az);el=math.radians(el)
    CO.location=(tx+d*math.sin(az)*math.cos(el),ty-d*math.cos(az)*math.cos(el),tz+d*math.sin(el));TGT.location=(tx,ty,tz)
    cam.lens=lens;cam.dof.focus_distance=d;cam.dof.aperture_fstop=1.8 if lens>=85 else (2.6 if lens>=60 else 4.0)
def draw(shots,sh,u,t,fr,path):
    p=TL.params(sh,u);c,_=TL.camera(sh,u);c=eval(os.environ['CAMOVR']) if os.environ.get('CAMOVR') else c;apply(p,t,fr);setcam(c)
    if os.environ.get('DBG'):
        bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();o=CO.matrix_world.translation;d_=(TGT.matrix_world.translation-o).normalized();h=sc.ray_cast(dg,o,d_);print('RAY',h[4].name,h[4].parent.name if h[4].parent else None,tuple(round(x,3) for x in h[4].matrix_world.translation),tuple(round(x,3) for x in h[4].dimensions),round((h[1]-o).length,3),'cam',tuple(round(x,3) for x in o),'par',{k:round(v,3) for k,v in p.items() if k in('pd','shell','tshell','pflip')},flush=True)
    sc.render.filepath=path;bpy.ops.render.render(write_still=True)
shots=TL.build();t0=time.time()
if MODE=='key':
    only=[int(x) for x in A[1].split(',')] if A[1]!='all' else None;n=0
    for sh in shots:
        k=len(sh['_cams'])
        for j in range(k):
            n+=1
            if only and n not in only:continue
            u=(j+.5)/k;t=sh['t0']+u*(sh['t1']-sh['t0']);draw(shots,sh,u,t,int(t*8),f'{OUT}/key_{n:02d}.jpg');print('key',n,round(time.time()-t0),flush=True)
else:
    a,b=[int(x) for x in A[1].split(':')];FPS=int(A[4]) if len(A)>4 else 8
    for i in range(a,b):
        t=i/FPS
        sh=next((s for s in shots if s['t0']<=t<s['t1']),shots[-1]);u=min(1,(t-sh['t0'])/max(.01,sh['t1']-sh['t0']))
        draw(shots,sh,u,t,i,f'{OUT}/f{i:05d}.jpg')
        if i%10==0:print('frame',i,round(time.time()-t0),flush=True)
