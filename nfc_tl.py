# pure-python timeline: phrases, shots, params, HUD (no bpy)
import json,os,math,random
PH=[
"Ты прикладываешь телефон к терминалу, и деньги списываются.",
"Но номер твоей карты терминал так и не увидел.",
"Как это возможно?",
"Ответ будет в конце, и он тебя удивит.",
"Сначала терминал создаёт невидимое магнитное поле.",
"Внутри телефона спрятана медная катушка.",
"Когда ты подносишь его ближе четырёх сантиметров, поле наводит в ней ток.",
"Это та же индукция, что в беспроводной зарядке.",
"Но это только половина фокуса.",
"Ток будит крошечный чип.",
"Он начинает говорить с терминалом на частоте тринадцать с половиной мегагерц.",
"Но вместо номера карты чип отправляет токен: случайный код.",
"К нему добавляется криптограмма: подпись, которую нельзя подделать и нельзя повторить.",
"Даже если кто-то перехватит эти данные, они бесполезны.",
"А разблокируешь ты всё лицом или отпечатком.",
"Банк проверяет подпись за доли секунды.",
"И вот ответ: терминал не видел твою карту, потому что её там и не было.",
"А ты бы доверил телефону все свои деньги? Пиши в комментариях."]
def est():
    t=0.2;out=[]
    for p in PH:
        n=len(p.split());d=n/2.55+0.3;out.append((t,t+d));t+=d
    return out
def phrase_times():
    f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'timing.json')
    if os.path.exists(f):return [tuple(x) for x in json.load(open(f))]
    return est()
D=dict(pd=.15,pox=0.,poy=0.,pflip=0.,shell=1.,tshell=1.,ring=0.,cur=0.,chip=0.,tok=0.,sig=0.,red=0.,scr=0,pscr=0,ruler=0.,loc=0,bank=0.,pulse=0.)
def C(t,d,az,el,lens):return (t[0],t[1],t[2],d,az,el,lens)
TC=(0,0,.04)
# shot: ph index, part (a,b), params {k:(v0,v1)}, cams [(start,end),...], hud (label, key, fmt) or (label,text)
S=[
dict(ph=0,part=(0,1),st=dict(pd=(.16,.012),ring=(0,.8),scr=(0,0)),cams=[(C(TC,.55,-25,28,45),C(TC,.38,-12,24,45))],hud=("ДИСТАНЦИЯ:","pd","cm0")),
dict(ph=1,part=(0,1),st=dict(pd=(.012,.012),ring=(.8,.8),scr=(1,1),pscr=(1,1)),cams=[(C((0,-.02,.04),.30,-8,52,70),C((0,-.02,.04),.24,6,56,70)),(C((0,0.03,.045),.16,-20,35,85),C((0,.03,.045),.13,-10,30,85))],hud=("НОМЕР КАРТЫ:",None,"передан: 0")),
dict(ph=2,part=(0,1),st=dict(pd=(.03,.03),ring=(.6,.6),scr=(1,1),pscr=(1,1)),cams=[(C((0,.02,.05),.22,25,12,60),C((0,.02,.05),.15,10,8,60))],hud=("ТЕРМИНАЛ ВИДЕЛ:",None,"0 цифр")),
dict(ph=3,part=(0,1),st=dict(pd=(.03,.03),ring=(.6,.6),scr=(1,1),pscr=(1,1)),cams=[(C(TC,.5,-60,30,40),C(TC,.6,-20,40,40))],hud=("ОТВЕТ:",None,"в конце")),
dict(ph=4,part=(0,1),st=dict(pd=(.5,.5),pox=(.2,.2),tshell=(1,.15),ring=(.2,1),pulse=(0,1)),cams=[(C((0,.04,.05),.34,-20,48,50),C((0,.04,.05),.22,0,62,50)),(C((0,.045,.04),.12,-5,70,85),C((0,.045,.04),.09,5,78,85))],hud=("ПОЛЕ:",None,"13,56 МГц")),
dict(ph=5,part=(0,1),st=dict(pd=(.5,.5),pflip=(0,3.1416),shell=(1,.1),poy=(0,0),loc=(1,1)),cams=[(C((.42,.0,.05),.34,-15,40,50),C((.42,0,.04),.22,10,55,50)),(C((.42,.04,.02),.09,5,80,90),C((.42,.04,.02),.07,-5,84,90))],hud=("ВИТКОВ В КАТУШКЕ:",None,"5")),
dict(ph=6,part=(0,.5),st=dict(pd=(.12,.04),ring=(.3,.8),ruler=(1,1),scr=(0,0)),cams=[(C((0,0,.06),.40,-90,6,45),C((0,0,.055),.30,-90,4,45))],hud=("ДИСТАНЦИЯ:","pd","cm0")),
dict(ph=6,part=(.5,1),st=dict(pd=(.04,.012),ring=(.8,1),cur=(0,1),shell=(1,.12),pflip=(3.1416,3.1416),tshell=(1,.2)),cams=[(C((0,.04,.04),.16,-10,60,70),C((0,.04,.04),.11,5,68,70)),(C((0,.04,.03),.07,0,85,90),C((0,.04,.03),.055,0,88,90))],hud=("ТОК В КАТУШКЕ:","cur","ma")),
dict(ph=7,part=(0,1),st=dict(loc=(1,1),pd=(.04,.004),cur=(.5,1),shell=(1,1),pflip=(0,0)),cams=[(C((.42,0,.03),.32,-30,22,50),C((.42,0,.025),.2,-10,18,50)),(C((.42,0,.01),.10,-70,10,70),C((.42,0,.01),.09,-100,8,70))],hud=("БЕСПРОВОДНАЯ ЗАРЯДКА:",None,"тот же принцип")),
dict(ph=8,part=(0,1),st=dict(pd=(.012,.012),cur=(1,1),chip=(0,.5),shell=(.1,.1),pflip=(3.1416,3.1416),tshell=(.2,.2),ring=(1,1)),cams=[(C((0,.02,.03),.22,-30,35,60),C((0,.02,.03),.14,20,40,60))],hud=("ПОЛОВИНА ФОКУСА:",None,"1 из 2")),
dict(ph=9,part=(0,1),st=dict(pd=(.012,.012),cur=(1,1),chip=(.2,1),shell=(.05,.05),pflip=(3.1416,3.1416),tshell=(.2,.2),ring=(1,1)),cams=[(C((.01,.01,.03),.08,-20,70,85),C((.01,.01,.03),.045,15,78,85)),(C((.015,.008,.032),.05,25,60,100),C((.015,.008,.032),.035,-10,70,100))],hud=("ЧИП:","chip","chip")),
dict(ph=10,part=(0,1),st=dict(pd=(.012,.012),cur=(1,1),chip=(1,1),shell=(.1,.1),pflip=(3.1416,3.1416),tshell=(.25,.25),ring=(1,1),pulse=(0,1)),cams=[(C((0,.03,.03),.28,-35,30,50),C((0,.03,.03),.18,-10,38,50)),(C((0,.04,.03),.09,0,60,90),C((0,.04,.03),.07,12,64,90))],hud=("ЧАСТОТА:",None,"13,56 МГц")),
dict(ph=11,part=(0,1),st=dict(pd=(.03,.03),tok=(0,1),scr=(1,1),pscr=(1,1),ring=(.5,.5)),cams=[(C((0,.02,.09),.24,-18,14,50),C((0,.02,.09),.17,8,10,50))],hud=("ТОКЕН:","tok","tok")),
dict(ph=12,part=(0,1),st=dict(pd=(.03,.03),tok=(1,1),sig=(0,1),scr=(1,1),pscr=(1,1),ring=(.5,.5)),cams=[(C((0,.02,.10),.26,15,12,50),C((0,.02,.10),.18,-12,8,50))],hud=("ПОДПИСЬ:",None,"одноразовая")),
dict(ph=13,part=(0,1),st=dict(pd=(.03,.03),tok=(1,1),sig=(1,1),red=(0,1),scr=(1,1),pscr=(1,1),ring=(.4,.4)),cams=[(C((0,.02,.10),.28,-25,10,50),C((0,.02,.10),.2,10,6,50))],hud=("ПЕРЕХВАЧЕНО:",None,"бесполезно")),
dict(ph=14,part=(0,1),st=dict(pd=(.5,.5),pox=(0,0),scr=(2,2),loc=(1,1),pflip=(0,0)),cams=[(C((.42,0,.07),.38,-15,25,45),C((.42,0,.07),.26,8,22,45))],hud=("РАЗБЛОКИРОВКА:",None,"лицо / палец")),
dict(ph=15,part=(0,1),st=dict(pd=(.5,.5),bank=(0,1),scr=(1,1),loc=(0,0)),cams=[(C((2.0,.4,.12),.9,-30,20,40),C((2.0,.4,.11),.5,-10,16,50)),(C((2.0,.4,.15),.18,15,12,85),C((2.0,.4,.15),.14,-5,10,85))],hud=("ПРОВЕРКА ПОДПИСИ:","bank","sec")),
dict(ph=16,part=(0,1),st=dict(pd=(.02,.02),scr=(1,1),pscr=(1,1),ring=(.5,.5)),cams=[(C(TC,.6,-30,25,40),C((0,.03,.045),.24,-5,40,70)),(C((0,0.03,.045),.14,10,32,85),C((0,.03,.045),.11,-6,28,85))],hud=("НОМЕР КАРТЫ В ТЕРМИНАЛЕ:",None,"0")),
dict(ph=17,part=(0,1),st=dict(pd=(.02,.02),scr=(1,1),pscr=(1,1),ring=(.5,.2)),cams=[(C(TC,.35,-10,28,40),C(TC,1.1,-25,26,40))],hud=("ДОВЕРИЛ БЫ?",None,"пиши в комментариях")),
]
def ease(x):x=max(0,min(1,x));return x*x*(3-2*x)
def build():
    pt=phrase_times();shots=[];cut=[]
    for i,s in enumerate(S):
        a,b=s['part'];p0,p1=pt[s['ph']];t0=p0+a*(p1-p0);t1=p0+b*(p1-p0)
        shots.append(dict(s,t0=t0,t1=t1,idx=i))
    # make contiguous: shot k ends where next begins
    for k in range(len(shots)-1):shots[k]['t1']=shots[k+1]['t0']
    def fix(c):
        c=list(c)
        if c[6]>=70:c[6]=55;c[3]=max(c[3]*1.8,.17)
        return tuple(c)
    for sh in shots:sh['_cams']=[(fix(a),fix(b)) for a,b in expand(sh)]
    return shots
def params(s,u):
    p=dict(D)
    for k,(a,b) in s['st'].items():p[k]=a+(b-a)*ease(u)
    return p
def expand(s):
    dur=s['t1']-s['t0'];base=s['cams'];n=max(len(base),int(math.ceil(dur/2.6)));out=[];r=random.Random(s['idx']*13+5)
    for i in range(n):
        a,b=base[i%len(base)]
        if i>=len(base):
            j=i//len(base);sg=1 if (i%2) else -1
            f=lambda c:(c[0],c[1],c[2],c[3]*(1-.12*j*sg if j<3 else .8),c[4]+sg*(14+8*j),max(4,c[5]+sg*5),c[6])
            a,b=f(a),f(b)
        out.append((a,b))
    return out
def camera(s,u):
    cams=s.get('_cams') or s['cams'];n=len(cams);k=min(n-1,int(u*n));lu=u*n-k;a,b=cams[k]
    e=ease(lu);return [a[i]+(b[i]-a[i])*e for i in range(7)],k
def hud(s,u,frame=0):
    p=params(s,u);lab,key,fmt=s['hud']
    if fmt=='cm0':return lab,f"{p['pd']*100:.0f} см".replace('.',',')
    if fmt=='ma':return lab,f"{p['cur']*14:.0f} мА"
    if fmt=='sec':return lab,f"{p['bank']*0.31:.2f} с".replace('.',',')
    if fmt=='chip':return lab,'СПИТ' if p['chip']<.25 else ('ПРОСЫПАЕТСЯ' if p['chip']<.9 else 'РАБОТАЕТ')
    if fmt=='tok':
        r=random.Random(frame//2+7);return lab,('A7F3 9C21' if p['tok']>.97 and frame%7>1 else ' '.join(''.join(r.choice('0123456789ABCDEF') for _ in range(4)) for _ in range(2)))
    return lab,fmt
def words_at(t):
    pt=phrase_times()
    for i,(a,b) in enumerate(pt):
        if a<=t<b+0.02 or (i==len(pt)-1 and t>=a):
            ws=PH[i].split();n=len(ws);k=min(n-1,int((t-a)/(b-a)*n));return ws,k
    return None,0
