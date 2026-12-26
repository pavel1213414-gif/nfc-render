from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math
F='/usr/share/fonts/opentype/inter/Inter-%s.otf'
MONO='/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
CY=(72,214,235)
def font(p,s): return ImageFont.truetype(p,int(s))
def avatar(d,im,cx,cy,r):
    # original badge: dark disc, cyan ring, NFC waves
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(16,22,30),outline=CY,width=max(2,int(r*.07)))
    for i,k in enumerate((.28,.5,.72)):
        d.arc((cx-r*k-r*.18,cy-r*k,cx+r*k-r*.18,cy+r*k),-48,48,fill=(255,255,255) if i<2 else CY,width=max(2,int(r*.09)))
    d.ellipse((cx-r*.5,cy-r*.07,cx-r*.36,cy+r*.07),fill=CY)
def hud(base,handle,topic,label,value,words=None,act=None,size=(1080,1920),lift=0):
    im=base.convert('RGB').resize(size,Image.LANCZOS).convert('RGBA')
    W,H=size;k=W/720
    # top and bottom soft shade for legibility
    sh=Image.new('RGBA',size,(0,0,0,0));sd=ImageDraw.Draw(sh)
    for y in range(int(210*k)):sd.line((0,y,W,y),fill=(0,0,0,int(120*(1-y/(210*k)))))
    for y in range(int(420*k)):sd.line((0,H-1-y,W,H-1-y),fill=(0,0,0,int(150*(1-y/(420*k)))))
    im=Image.alpha_composite(im,sh);d=ImageDraw.Draw(im)
    avatar(d,im,int(80*k),int(80*k),int(34*k))
    d.text((int(127*k),int(68*k)),handle,font=font(F%'SemiBold',22*k),fill=(255,255,255),anchor='lm')
    d.text((int(127*k),int(96*k)),topic,font=font(MONO,15*k),fill=(190,196,204),anchor='lm')
    lf=font(MONO,17*k);vf=font(F%'SemiBold',22*k);gap=int(10*k)
    lw=d.textlength(label+' ',font=lf);vw=d.textlength(value,font=vf);x=W-int(48*k)-vw-lw
    d.text((x,int(80*k)),label+' ',font=lf,fill=(255,255,255),anchor='lm')
    d.text((x+lw,int(80*k)),value,font=vf,fill=CY,anchor='lm')
    if words:
        lo=max(0,min(act-1,len(words)-3));words=words[lo:lo+3];act=act-lo
        wf=font(F%'SemiBold',40*k);sp=d.textlength('  ',font=wf)
        ws=[d.textlength(w,font=wf) for w in words];tot=sum(ws)+sp*(len(words)-1)
        x=(W-tot)/2;y=int(H*0.775)
        for i,w in enumerate(words):
            on=(i==act)
            col=(255,255,255) if on else (176,182,190)
            d.text((x,y),w,font=wf,fill=(0,0,0,150),anchor='lm',stroke_width=int(3*k),stroke_fill=(0,0,0,110))
            d.text((x,y),w,font=wf,fill=col,anchor='lm')
            if on:
                pad=int(14*k);a,b,c,e=x-pad,y-int(34*k),x+ws[i]+pad,y+int(34*k)
                for sx in range(int(a),int(c),int(9*k)):
                    d.line((sx,b,sx+int(5*k),b),fill=CY,width=max(1,int(1.6*k)));d.line((sx,e,sx+int(5*k),e),fill=CY,width=max(1,int(1.6*k)))
                for sy in range(int(b),int(e),int(9*k)):
                    d.line((a,sy,a,sy+int(5*k)),fill=CY,width=max(1,int(1.6*k)));d.line((c,sy,c,sy+int(5*k)),fill=CY,width=max(1,int(1.6*k)))
                q=int(4*k)
                for px,py in((a,b),(c,b),(a,e),(c,e)):d.rectangle((px-q,py-q,px+q,py+q),fill=CY)
            x+=ws[i]+sp
    return im.convert('RGB')
