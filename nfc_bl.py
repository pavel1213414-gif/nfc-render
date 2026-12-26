import os;BASE=os.path.dirname(os.path.abspath(__file__));AS=BASE+'/assets';OUT=os.environ.get('OUT',BASE+'/out');os.makedirs(OUT,exist_ok=True)
import bpy,math,sys,time,json
from mathutils import Vector
SH=[int(x) for x in sys.argv[sys.argv.index('--')+1].split(',')];SAMP=int(sys.argv[sys.argv.index('--')+2]);RX,RY=[int(x) for x in sys.argv[sys.argv.index('--')+3].split('x')]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=SAMP;sc.cycles.use_denoising=True
sc.render.resolution_x=RX;sc.render.resolution_y=RY;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.cycles.max_bounces=6;sc.cycles.caustics_reflective=False;sc.cycles.caustics_refractive=False
W=bpy.data.worlds.new('w');sc.world=W;W.use_nodes=True
_n=W.node_tree.nodes;_bg=_n['Background'];_env=_n.new('ShaderNodeTexEnvironment');_env.image=bpy.data.images.load(''+AS+'/pedestrian_overpass_1k.hdr');W.node_tree.links.new(_env.outputs['Color'],_bg.inputs['Color']);_bg.inputs['Strength'].default_value=.22
ROOT=bpy.data.objects.new('root',None);sc.collection.objects.link(ROOT);ROOT.rotation_euler=(math.pi/2,0,0)
def mat(c,r=.5,m=0,e=None,es=3,alpha=None,img=None,ems=None):
    M=bpy.data.materials.new('m');M.use_nodes=True;n=M.node_tree.nodes;b=n['Principled BSDF'];b.inputs['Base Color'].default_value=c;b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m
    if e:b.inputs['Emission Color'].default_value=e;b.inputs['Emission Strength'].default_value=es
    if alpha is not None:b.inputs['Alpha'].default_value=alpha
    if img:
        tc_=n.new('ShaderNodeTexCoord');t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(img);M.node_tree.links.new(tc_.outputs['Generated'],t.inputs['Vector']);M.node_tree.links.new(t.outputs['Color'],b.inputs['Base Color']);M.node_tree.links.new(t.outputs['Color'],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=ems or .9;b.inputs['Roughness'].default_value=.15
    return M
def box(par,s,loc,m,bev=.02,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object;o.scale=s;bpy.ops.object.transform_apply(scale=True)
    if bev>0:
        b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=5;b.limit_method='ANGLE'
    bpy.ops.object.shade_smooth();o.data.materials.append(m);o.parent=par;o.location=loc;o.rotation_euler=rot;return o
def cyl(par,r,h,loc,m,rot=(0,0,0),v=48):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,vertices=v);o=bpy.context.object;bpy.ops.object.shade_smooth();o.data.materials.append(m);o.parent=par;o.location=loc;o.rotation_euler=rot;return o
def sph(par,r,loc,m):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,segments=24,ring_count=14);o=bpy.context.object;bpy.ops.object.shade_smooth();o.data.materials.append(m);o.parent=par;o.location=loc;return o
def emp(par=ROOT):
    e=bpy.data.objects.new('e',None);sc.collection.objects.link(e);e.parent=par;return e
def spiral(par,r0,r1,turns,rad,sx=1,sy=.85,m=None,pts_per=60):
    cv=bpy.data.curves.new('c','CURVE');cv.dimensions='3D';cv.bevel_depth=rad;cv.bevel_resolution=4;sp=cv.splines.new('POLY');N=turns*pts_per;sp.points.add(N);P=[]
    for i in range(N+1):
        u=i/N;a=u*turns*2*math.pi;r=r0+(r1-r0)*u;c,s=math.cos(a),math.sin(a);k=1/((abs(c)**4+abs(s)**4)**.25);p=(c*k*r*sx,s*k*r*sy,0);sp.points[i].co=(*p,1);P.append(p)
    o=bpy.data.objects.new('sp',cv);sc.collection.objects.link(o);o.parent=par;o.data.materials.append(m);return o,P
cu=mat((.85,.4,.22,1),.22,1);gold=mat((.9,.7,.3,1),.3,1);alu=mat((.55,.57,.6,1),.25,1);blk=mat((.01,.01,.012,1),.35,.4);pcb=mat((.03,.12,.09,1),.45,.2)
cyE=mat((0,.3,.9,1),.3,0,e=(0,.45,1,1),es=5);cyE2=mat((.1,.1,.8,1),.3,0,e=(.2,.2,1,1),es=5)
# floor + studio
fl=box(ROOT,(60,60,.1),(0,-.05,0),mat((.025,.026,.03,1),.28,.3),0,(math.pi/2,0,0))
def phone(tex):
    g=emp();L={}
    ti=mat((.55,.53,.5,1),.34,1)
    nb=ti.node_tree.nodes;nt=nb.new('ShaderNodeTexNoise');nt.inputs['Scale'].default_value=900;nt.inputs['Detail'].default_value=3;bm=nb.new('ShaderNodeBump');bm.inputs['Strength'].default_value=.05;ti.node_tree.links.new(nt.outputs['Fac'],bm.inputs['Height']);ti.node_tree.links.new(bm.outputs['Normal'],nb['Principled BSDF'].inputs['Normal']);nb['Principled BSDF'].inputs['Anisotropic'].default_value=.4
    L['frame']=box(g,(.78,1.62,.085),(0,0,0),ti,.09)
    for y in(.79,-.79):box(g,(.7,.012,.087),(0,y,0),mat((.03,.03,.035,1),.5,.2),.003)
    for x in(.392,-.392):
        for y in(.72,.5,-.5):box(g,(.012,.012,.088),(x*0+x,y,0),mat((.03,.03,.035,1),.5,.2),.002)
    for y,h in((.5,.1),(.34,.16),(.14,.16)):box(g,(.014,h,.04),(-.39,y,0),ti,.006)
    box(g,(.014,.2,.04),(.39,.42,0),ti,.006)
    box(g,(.15,.02,.03),(0,-.8,0),mat((.004,.004,.005,1),.6,0),.008)
    for i in range(6):cyl(g,.007,.03,(-.28+i*.03,-.808,0),mat((.004,.004,.005,1),.6,0),(math.pi/2,0,0),12);cyl(g,.007,.03,(.13+i*.03,-.808,0),mat((.004,.004,.005,1),.6,0),(math.pi/2,0,0),12)
    box(g,(.762,1.602,.004),(0,0,.0425),mat((0.003,.003,.004,1),.06,.2),.08)
    sm=mat((0,0,0,1),.03,0,img=tex,ems=.9);sm.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=1;sm.node_tree.nodes['Principled BSDF'].inputs['Coat Roughness'].default_value=.02
    L['scr']=box(g,(.742,1.582,.004),(0,0,.045),sm,.075)
    box(g,(.17,.048,.005),(0,.73,.048),mat((0,0,0,1),.2,.2),.022)
    bk=mat((.5,.48,.45,1),.38,.05);bk.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=.4;bk.node_tree.nodes['Principled BSDF'].inputs['Coat Roughness'].default_value=.3
    L['back']=box(g,(.752,1.592,.008),(0,0,-.0425),bk,.07)
    cb=box(L['back'],(.38,.38,.018),(-.17,.57,-.013),mat((.28,.27,.27,1),.06,.2),.075)
    ring=mat((.62,.6,.58,1),.22,1);dgl=mat((.003,.004,.01,1),.02,1,e=(.05,.1,.35,1),es=.25)
    for a,b_ in[(-.085,.085),(-.085,-.085),(.085,0)]:
        cyl(cb,.076,.024,(a,b_,-.014),ring,(math.pi/2,0,0),64);cyl(cb,.062,.03,(a,b_,-.016),mat((.01,.01,.012,1),.15,1),(math.pi/2,0,0),64);cyl(cb,.052,.034,(a,b_,-.018),dgl,(math.pi/2,0,0),64);cyl(cb,.03,.036,(a,b_,-.02),mat((.08,.05,.25,1),.03,1),(math.pi/2,0,0),48);cyl(cb,.012,.038,(a,b_,-.021),mat((.01,.01,.02,1),.02,1),(math.pi/2,0,0),24)
    cyl(cb,.018,.02,(.13,.12,-.012),mat((1,.95,.8,1),.3,0,e=(1,.95,.8,1),es=.8),(math.pi/2,0,0),24);cyl(cb,.02,.02,(.13,-.04,-.012),mat((.004,.004,.005,1),.2,.5),(math.pi/2,0,0),24);cyl(cb,.009,.02,(.13,-.12,-.012),mat((.004,.004,.005,1),.4,.5),(math.pi/2,0,0),12)
    L['plate']=box(g,(.56,.56,.008),(0,.38,-.036),mat((.8,.78,.72,1),.6,0,alpha=.3),.02)
    s_,P=spiral(g,.06,.25,5,.0065,m=cu);s_.location=(0,.38,-.043);L['spiral']=s_;L['P']=P
    L['bat']=box(g,(.6,.72,.03),(0,-.3,-.016),mat((.07,.075,.09,1),.5,.4),.03);box(L['bat'],(.4,.12,.004),(0,0,.017),mat((.1,.3,.9,1),.3,0,e=(.1,.3,1,1),es=1.2),.01)
    L['board']=box(g,(.62,.5,.012),(0,.4,.008),pcb,.02);L['chip']=box(L['board'],(.12,.12,.014),(.12,.05,.012),blk,.01);box(L['chip'],(.03,.03,.004),(0,0,.009),gold,.004)
    box(L['board'],(.16,.16,.014),(-.16,0,.012),mat((.03,.03,.035,1),.3,.6),.01)
    for i in range(14):box(L['board'],(.03+.015*(i%3),.02,.008),(-.26+i*.035,-.19+(i%4)*.03,.01),gold if i%2 else blk,.003)
    PHL[g.name]=L;return g
PHL={}
def setex(g,ex,hide=False):
    L=PHL[g.name];z={'back':-.0425-ex*.5,'plate':-.036-ex*.3,'bat':-.016-ex*.08,'board':.008+ex*.2,'scr':.045+ex*.7,'frame':ex*.15}
    for k,v in z.items():L[k].location.z=v
    L['spiral'].location.z=-.043-ex*.3
    if hide:
        for k in('scr','back'):L[k].hide_render=True
        for c in L['back'].children_recursive:c.hide_render=True
def pos(tex):
    g=emp();dk=mat((.025,.027,.032,1),.38,.5)
    box(g,(.95,1.9,.2),(0,0,0),dk,.1)
    box(g,(.9,1.85,.004),(0,0,.1),mat((.003,.003,.004,1),.05,.2),.09)
    sm=mat((0,0,0,1),.03,0,img=tex,ems=.8);sm.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=1;sm.node_tree.nodes['Principled BSDF'].inputs['Coat Roughness'].default_value=.02
    box(g,(.82,1.5,.004),(0,-.04,.103),sm,.05)
    for i in range(4):box(g,(.05,.016,.006),(-.09+i*.06,.86,.104),mat((.1,.8,1,1),.3,0,e=(.1,.8,1,1),es=2),.005)
    cyl(g,.022,.01,(0,.89,.102),mat((.004,.005,.012,1),.02,1),(math.pi/2,0,0),24)
    box(g,(.012,.22,.05),(.475,.5,0),mat((.1,.1,.12,1),.3,.8),.01);box(g,(.2,.012,.03),(0,-.95,0),mat((.003,.003,.004,1),.6,0),.004)
    global TCOIL
    s,P=spiral(g,.08,.3,5,.008,1.2,.7,cu);s.location=(0,.55,.0);TCOIL=s;return g
def field(col,n=3):
    g=emp()
    for r in(.14,.26,.42):
        for k in range(n):
            for sx in(.32,-.32):
                bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=.005,major_segments=96,minor_segments=6);o=bpy.context.object;o.data.materials.append(col);o.parent=g;o.location=(sx*math.cos(k*math.pi/n),sx*math.sin(k*math.pi/n),0);o.rotation_euler=(math.pi/2,0,0);o.rotation_euler=(math.pi/2,0,k*math.pi/n+0)
    return g
def rack():
    g=emp();box(g,(1.1,2.4,.9),(0,1.2,0),mat((.04,.045,.05,1),.4,.6),.04)
    for i in range(11):
        box(g,(.96,.14,.04),(0,.25+i*.19,.45),mat((.1,.11,.13,1),.4,.8),.01)
        for k in range(5):box(g,(.025,.025,.01),(-.4+k*.06,.25+i*.19,.475),mat((.1,.9,.6,1) if (i+k)%3 else (.1,.7,1,1),.3,0,e=(.1,.9,.6,1) if (i+k)%3 else (.1,.7,1,1),es=6),.004)
    return g
def lock():
    g=emp();box(g,(.56,.44,.22),(0,0,0),gold,.05)
    bpy.ops.mesh.primitive_torus_add(major_radius=.17,minor_radius=.04,major_segments=40,minor_segments=12);o=bpy.context.object;o.parent=g;o.location=(0,.22,0);o.rotation_euler=(math.pi/2,0,0);bpy.ops.object.shade_smooth();o.data.materials.append(alu)
    cyl(g,.04,.1,(0,-.02,.11),blk,(math.pi/2,0,0));return g
P1=phone(AS+'/scr_pay.png');P2=phone(AS+'/scr_ok.png');T=pos(AS+'/scr_pos.png');FL=field(cyE);FL2=field(cyE2);RK=rack();LK=lock()
ALL=[P1,P2,T,FL,FL2,RK,LK]
def hide(o,h):
    o.hide_render=h
    for c in o.children_recursive:c.hide_render=h
def lights():
    for n in('sb','sb2','rim','top'):
        pass
    def L(loc,rot,E,sz,col=(1,1,1),shape='RECTANGLE',sy=None):
        bpy.ops.object.light_add(type='AREA',location=loc);l=bpy.context.object;l.data.energy=E;l.data.shape=shape;l.data.size=sz;l.data.color=col
        if sy:l.data.size_y=sy
        l.rotation_euler=rot
    L((0,-2,6),(0,0,0),1100,5,(1,.93,.85));L((-5,-3,2.5),(math.pi/2.4,0,-1.0),500,.8,(1,.95,.9),sy=4);L((5,-2,2),(math.pi/2.4,0,1.1),550,.8,(.8,.9,1),sy=4);L((0,5,3),(-math.pi/2.5,0,math.pi),700,3,(.4,.7,1))
lights()
import random
rnd=random.Random(4)
for i in range(34):
    c=rnd.choice([(0,.6,1,1),(1,.05,.25,1),(1,.35,0,1),(.3,.1,1,1)]);o=sph(ROOT,rnd.uniform(.12,.4),(rnd.uniform(-9,9),rnd.uniform(.5,6),rnd.uniform(-16,-8)),mat((0,0,0,1),.5,0,e=c,es=1.4))
def pose(g,loc,rot):g.location=loc;g.rotation_euler=rot
cam=bpy.data.cameras.new('c');CO=bpy.data.objects.new('cam',cam);sc.collection.objects.link(CO);sc.camera=CO
TG=bpy.data.objects.new('tg',None);sc.collection.objects.link(TG)
tc=CO.constraints.new('TRACK_TO');tc.target=TG;tc.track_axis='TRACK_NEGATIVE_Z';tc.up_axis='UP_Y'
cam.dof.use_dof=True;cam.dof.focus_object=TG;cam.dof.aperture_fstop=2.4
def camset(p,t,fov):
    k=1.25;p=[t[i]+(p[i]-t[i])*k for i in range(3)];fov=fov*.8
    CO.location=(p[0],-p[2],p[1]);TG.location=(t[0],-t[2],t[1]);cam.angle=math.radians(fov)
    cam.sensor_fit='VERTICAL';cam.sensor_height=24;cam.lens=24/(2*math.tan(math.radians(fov)/2))
    cam.dof.aperture_fstop=3.2
def shot(n):
    for o in ALL:hide(o,True);pose(o,(0,0,0),(0,0,0));setex(o,0) if o in(P1,P2) else 0
    r=math.pi
    if n==1:
        for o in(P2,T,FL):hide(o,False)
        pose(T,(.15,1,-.2),(-.3,-.3,0));pose(P2,(.35,1.75,.55),(-.3,-.35,.05));pose(FL,(.05,1.5,.2),(-.3,-.3,0));FL.scale=(.9,.9,.9);return[(1.3,2.0,5.2),(.1,1.5,.2),34]
    if n==4:
        hide(P1,False);pose(P1,(0,1.1,0),(.1,r+.7,0));setex(P1,1,True);return[(2.6,1.5,3.2),(0,1.1,-.1),36]
    if n==5:
        hide(P1,False);pose(P1,(0,1.0,0),(.35,r+.4,0));setex(P1,1.4,True);return[(1.2,2.2,3.3),(0,1.0,-.3),28]
    if n==6:
        for o in(T,FL):hide(o,False)
        pose(T,(0,1.1,0),(-.2,.5,0));pose(FL,(0,1.65,.1),(-.2,.5,0));return[(2.6,2.2,4.2),(0,1.3,0),36]
    if n==8:
        for o in(P1,FL):hide(o,False)
        pose(P1,(0,1.1,0),(.6,r+.3,0));setex(P1,.9,True);pose(FL,(0,1.6,.4),(.6,r+.3,0));FL.scale=(.6,.6,.6);return[(1.7,2.1,2.5),(0,1.2,-.2),30]
    if n==13:
        hide(LK,False);pose(LK,(0,1.0,0),(0,.5,0));LK.scale=(1.6,1.6,1.6);return[(1.8,1.7,3.6),(0,1.0,0),30]
    if n==16:
        hide(RK,False);pose(RK,(0,0,0),(0,-.5,0));return[(3.2,1.8,4.2),(0,1.3,0),38]

from PIL import Image,ImageDraw,ImageFont
from bpy_extras.object_utils import world_to_camera_view
MF=AS+'/Montserrat.ttf'
def mf(sz,w=900):
    f=ImageFont.truetype(MF,sz)
    try:f.set_variation_by_axes([w])
    except Exception:pass
    return f
def px(o):
    bpy.context.view_layer.update();p=world_to_camera_view(sc,CO,o.matrix_world.translation);return(p.x*RX,(1-p.y)*RY)
def overlay(n,spec):
    im=Image.open(f'{OUT}/bl_{n}.png').convert('RGBA');d=ImageDraw.Draw(im);k=RX/540
    def txt(xy,t,sz,fill=(255,255,255),sw=6,w=900,anchor='mm'):d.text(xy,t,font=mf(int(sz*k),w),fill=fill,anchor=anchor,stroke_width=int(sw*k),stroke_fill=(8,10,14))
    for it in spec:
        if it[0]=='big':
            _,t,sub=it;txt((RX/2,150*k),t,66);txt((RX/2,150*k+52*k),sub,17,sw=4,w=800)
        elif it[0]=='label':
            _,o,t,sub,dx,dy=it;x,y=px(o);bx,by=min(max(x+dx*k,80*k),RX-80*k),y+dy*k
            d.line([(x,y),(bx,by+14*k)],fill=(255,255,255,230),width=int(2*k));d.ellipse((x-5*k,y-5*k,x+5*k,y+5*k),fill=(255,59,48))
            txt((bx,by),t,17,sw=4);d.line([(bx-len(t)*6.5*k,by+13*k),(bx+len(t)*6.5*k,by+13*k)],fill=(255,59,48),width=int(3*k));txt((bx,by+30*k),sub,12,sw=3,w=800)
    im.convert('RGB').save(f'{OUT}/bl_{n}.png')
def spec(n):
    L1=PHL[P1.name]
    return {1:[('big','КАК?','деньги списались, а номер не виден')],
     4:[('label',L1['spiral'],'NFC-КАТУШКА','тонкая медная антенна',90,-130),('label',L1['chip'],'NFC-ЧИП','',-80,-120)],
     5:[('label',L1['spiral'],'МЕДНАЯ КАТУШКА','5 витков',70,-150)],
     6:[('big','ПОЛЕ','терминал создаёт магнитное поле'),('label',TCOIL,'КАТУШКА ТЕРМИНАЛА','',90,260)],
     8:[('big','ИНДУКЦИЯ','поле порождает ток в катушке телефона')],
     13:[('big','ПОДПИСЬ','криптограмма: не подделать и не повторить')],
     16:[('big','БАНК','проверяет подпись и подтверждает платёж')]}.get(n,[])
t0=time.time()
for n in SH:
    c=shot(n);camset(*c);sc.render.filepath=f'{OUT}/bl_{n}.png';bpy.ops.render.render(write_still=True);(None if os.environ.get('NOTXT') else overlay(n,spec(n)));print('shot',n,round(time.time()-t0),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT+'/nfc_scene.blend',copy=True)
