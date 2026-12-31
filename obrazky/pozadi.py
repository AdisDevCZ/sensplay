"""Pozadí za auto, spočítaná bez cizích obrázků: python3 pozadi.py <kam>. Každé má podobu pro úvod (748 x 856) a pro dlaždici (748 x 576).
hor: výška obzoru, cx: střed auta, s: velikost auta, stejné jako ve wallpaper() ve vyrob.py"""
import os,sys,numpy as np
from PIL import Image,ImageDraw,ImageFilter
c=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],float)
MISTA={'':(748,856,225+236*1.06,-22+374*1.06,1.06),'-dlazdice':(748,576,132+236*.83,160+374*.83,.83)}
mix=lambda a,b,t:a*(1-t)+b*t
def sit(W,H): y,x=np.mgrid[0:H*2,0:W*2]/2.;return x,y
def studio(W,H,hor,cx,s):
    x,y=sit(W,H);L=hor+18*s                                    # stěna přechází do podlahy obloukem, světlo svítí shora za auto
    im=np.zeros((H*2,W*2,3))+c('#0b0c0e')
    im=im+(np.exp(-((x-cx)/(430*s))**2-((y-(hor-95*s))/(190*s))**2))[...,None]*(c('#474d55')-c('#0b0c0e'))
    f=np.clip((y-L)/(34*s),0,1)[...,None];f=f*f*(3-2*f);pod=c('#070809')+np.exp(-((x-cx)/(420*s))**2-((y-(L+75*s))/(95*s))**2)[...,None]*(c('#2c3036')-c('#070809'))
    return mix(im,pod,f)
def les(W,H,hor,cx,s):
    x,y=sit(W,H);t=np.clip(y/hor,0,1)[...,None]
    im=mix(c('#0a0c0e'),c('#4a535b'),t**1.9)
    for k,(col,vys,krok,mlha) in enumerate((('#3a434a',150,20,.0),('#282f35',185,31,.0),('#15191d',150,44,.0))):  # řady smrků, vpředu větší a tmavší
        r=np.random.RandomState(40+k);m=Image.new('L',(W*2,H*2));d=ImageDraw.Draw(m);X=-30.;base=hor+6*s
        while X<W+30:
            h=vys*s*(.6+.6*r.rand()**1.5)*(1.0 if k else 1.15);w=h*(.17+.05*r.rand());h+=14*s*np.sin(X/90.+k*2);b=base-(2-k)*16*s
            n=7+k*2;L=[(X,b-h)];R=[]
            for i in range(1,n+1):
                yy=b-h+h*i/n;ww=w*(i/n)**.85;q=.55+.2*r.rand();L+=[(X+ww,yy),(X+ww*q,yy-h/n*.18)];R+=[(X-ww*(.9+.2*r.rand()),yy),(X-ww*q,yy-h/n*.18)]
            P=L+R[::-1];d.polygon([(a*2,e*2) for a,e in L+[(X,b)]],fill=255);d.polygon([(a*2,e*2) for a,e in [(X,b-h)]+R+[(X,b)]],fill=255);X+=krok*s*(.7+.7*r.rand())
        d.rectangle((0,(base-(2-k)*16*s)*2,W*2,H*2),fill=255);a=np.asarray(m.filter(ImageFilter.GaussianBlur((2-k)*.8+.4)))[...,None]/255.
        dolu=np.clip((y-(base-vys*s))/(vys*s),0,1)[...,None]**2;im=mix(im,mix(c(col),c('#3b444b'),dolu*(.55-.12*k)),a)
    g=np.clip((y-hor)/(H-hor),0,1)[...,None]**.6;a=np.clip((y-hor)/26,0,1)[...,None]
    return mix(im,mix(c('#1b1f23'),c('#060708'),g),a)
def zare(W,H,hor,cx,s):
    x,y=sit(W,H);t=np.clip(y/hor,0,1)[...,None];im=mix(c('#07090d'),c('#1b2a35'),t**2)
    r=np.random.RandomState(5)
    for i in range(int(150*W*H/640000)):
        a,b=r.rand()*W*2,r.rand()*hor*1.45;k=20+75*r.rand()**2;im[int(b):int(b)+2,int(a):int(a)+2]+=k
    for y0,amp,h,col,sil,f in((hor-150*s,30*s,150*s,'#2f8f7c',.62,0.),(hor-105*s,24*s,120*s,'#3f7fa0',.45,1.9)):
        dno=y0+amp*np.sin(x/(150*s)+f)+amp*.45*np.sin(x/(61*s)+f*2+1);u=(dno-y)/h
        p=np.where(u>0,np.exp(-u*2.6)*np.clip(u*9,0,1),0);paps=.72+.28*np.sin(x/(9*s)+3*np.sin(x/(47*s)+f));kon=np.exp(-((x-cx-(60-120*f/1.9)*s)/(330*s))**2)
        im+=(p*paps*kon*sil)[...,None]*c(col)
    for k,(col,v) in enumerate((('#16212a',64),('#0e151b',34))):
        line=hor-v*s-(16*np.sin(x/(120.)+k*2)+8*np.sin(x/47.+k)+3*np.sin(x/19.+k*3))*s;im=mix(im,c(col),np.clip((y-line)*1.2,0,1)[...,None])
    g=np.clip((y-hor)/(H-hor),0,1)[...,None]**.6;a=np.clip((y-hor)/26,0,1)[...,None]
    return mix(im,mix(c('#10181d'),c('#050607'),g),a)
def hotove(f,W,H,*p):
    im=f(W,H,*p).reshape(H,2,W,2,3).mean((1,3));n=np.random.RandomState(1).rand(H,W)[...,None]-.5       # jeden stupeň šumu proti pruhům
    return Image.fromarray(np.clip(np.round(im+n),0,255).astype('uint8'))
if __name__=='__main__':
    os.makedirs(sys.argv[1],exist_ok=True)
    for n,f in(('studio',studio),('les',les),('zare',zare)):
        for k,m in MISTA.items(): p=f'{sys.argv[1]}/{n}{k}.png';hotove(f,*m).save(p,optimize=True);print(p,os.path.getsize(p))
