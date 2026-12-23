"""Trem na aurora: maria-fumaca cruza o viaduto sobre o lago gelado, sob a aurora boreal."""
from motor import *
NQ=480;TIPO='P';X,Y=PX,PY;R1,R2,R3=F.R1,F.R2,F.R3;HZ=170;DK=126;r=np.random.default_rng(14)
ES=[(int(a*PW),int(b*120),c,d) for a,b,c,d in r.random((230,4))];NE=r.random((420,5))
def serra(y0,am,s,k):                                      # crista + relevo com neve
    x=X[:1];c=y0-am*(1-np.abs(2*tx(R1,x*k+s,x*0+s*3)-1))**1.6-am*.35*tx(R2,x*k*2+s,x*0+9)+3*tx(R3,x*3+s,x*0+s);h=tx(R1,X*k*2.2+s,(Y-c)*2.6+X*.6)+.6*np.abs(tx(R2,X*k*3+s,(Y-c)*3)-.5)*2;gx,gy=cv2.Sobel(blur(h,.8),cv2.CV_32F,1,0),cv2.Sobel(blur(h,.8),cv2.CV_32F,0,1);l=np.clip(.45-1.7*gx-.8*gy,0,1);return Y>c,np.round(l*6)/6,c
SE=[serra(118,62,40,.55),serra(142,44,190,.8),serra(158,26,333,1.2)]
dx=np.abs(np.mod(X-12,42)-21);VI=(Y>DK)&(Y<HZ+2)&~((dx<15.5)&(Y>DK+22-np.sqrt(np.maximum(15.5**2-dx**2,0))));VL=np.clip(.62+.30*((np.mod(X-12,42)-21)/21)*np.sign(dx-0)+.0,.2,1)*(.72+.28*((Y.astype(int)%4>0)&((X+2*(Y//4%2)*2).astype(int)%7>0)));DEK=(Y>=DK-3)&(Y<=DK)
def pinho(m,x,y,h,cs):                                     # copa em andares; neve pousa irregular no topo de cada galho
    na=max(4,int(h/9));g=np.random.default_rng(int(x*7+h*13)+5000)
    for i in range(int(h)):
        k=i/h;fa=(k*na)%1;w=(.03+.30*k)*h*(.50+.50*fa);yy=int(y-h+i)
        if not 0<=yy<PH:continue
        for xi in range(int(x-w),int(x+w)+1):
            if not 0<=xi<PW:continue
            q=(xi-x)/max(w,1);n=g.random();c=cs*(1.15-.35*q+.5*(n-.5))
            if fa<.26-.34*q-.20*abs(q)+.42*(n-.5) and k>.03:c=C(.36,.46,.62)*(.60-.25*q)*(.8+.4*n)
            m[yy,xi]=c
MA=np.zeros((PH,PW,3),A)-1
for x,h in sorted([(a*60-8,18+b*20) for a,b in r.random((12,2))]+[(PW-52+a*62,18+b*22) for a,b in r.random((12,2))],key=lambda z:z[1]):pinho(MA,x,HZ+4+h*.18,h,C(.035,.085,.11))
MF=np.zeros((PH,PW,3),A)-1
for x,h in sorted([(a*95-20,48+b*50) for a,b in r.random((9,2))]+[(PW-70+a*95,44+b*54) for a,b in r.random((9,2))],key=lambda z:z[1]):pinho(MF,x,PH+6,h,C(.012,.030,.045))
def aurora(t):
    N=512;im=np.zeros((PH,PW,3),A);f=TAU*t;x=X[:1]
    for j,(y0,am,H,c1,c2,k) in enumerate(((92,20,46,(.10,1.,.52),(.42,.16,.95),1),(70,16,38,(.10,.85,.80),(.75,.18,.80),-1),(108,12,26,(.25,1.,.40),(.10,.45,.95),1))):
        yb=y0+am*np.sin(x*.016+j*2+f*k)+am*.8*(tx(R1,x*.9+N*t*k,x*0+j*90)-.5)*2;I=sm(.28,.75,tx(R2,x*1.1-N*t*k,x*0+j*70+40));ra=.45+.75*tx(R3,x*3.2+14*np.sin(f+x*.03),x*0+Y*.12+j*33);d=yb-Y;v=np.where(d>0,np.exp(-d/(H*(.6+.8*I))),np.exp(d/2.6));q=sm(0,H*1.3,d);im+=(v*I*ra*(1.,.8,.55)[j])[...,None]*(C(*c1)*(1-q[...,None])+C(*c2)*q[...,None])
    return im
V0,V1=.62,1.;DIST=604.
def trem(im,t,luz):
    if not V0<=t<=V1:return im
    xh=(t-V0)/(V1-V0)*DIST-4;q=t*NQ
    def cx(a,b,y0,y1,c):
        m=(X>=a)&(X<b)&(Y>=y0)&(Y<y1);im[m]=c
    y=DK-3
    for i in range(4):
        a=xh-62-i*36
        cx(a,a+33,y-15,y-3,C(.30,.055,.07));cx(a,a+33,y-15,y-13,C(.62,.70,.80)*.7);cx(a+1,a+32,y-5,y-4,C(.80,.55,.22))
        for k in range(5):cx(a+3+k*6,a+7+k*6,y-11,y-7,C(1.45,1.0,.42)*(.92+.08*np.sin(q*.2+i*3+k)))
        cx(a-3,a,y-6,y-4,C(.05,.05,.07))
        for k in(5,10,23,28):m=np.hypot(X-a-k,Y-y+1.5)<2.;im[m]=C(.07,.07,.09)
    a=xh-24;cx(a-14,a-1,y-9,y-3,C(.09,.10,.13));cx(a-13,a-2,y-11,y-9,C(.03,.03,.04));cx(a,a+8,y-17,y-3,C(.10,.12,.16));cx(a-1,a+9,y-18,y-16,C(.45,.10,.08));cx(a+2,a+6,y-14,y-10,C(1.5,.85,.30))
    m=(X>=a+8)&(X<a+24)&(np.abs(Y-y+9)<4.6);im[m]=(C(.20,.24,.30)*(1.25-.17*np.abs(Y-y+11))[...,None])[m];cx(a+18,a+21,y-20,y-13,C(.10,.11,.14));cx(a+17,a+22,y-21,y-19,C(.35,.28,.16));cx(a+12,a+14,y-16,y-13,C(.55,.42,.18));cx(a+8,a+25,y-5,y-3,C(.45,.10,.08))
    for k in(4,11,17,22):m=np.hypot(X-a-k,Y-y+2)<2.7;im[m]=C(.08,.08,.10);im[np.hypot(X-a-k-1.4*np.cos(q*.7),Y-y+2-1.4*np.sin(q*.7))<.8]=C(.6,.5,.3)
    dxh=X-(a+25);im+=(np.exp(-np.hypot(dxh,Y-y+10)/4)*1.3)[...,None]*C(1.2,.95,.60);im+=((dxh>0)*np.exp(-((Y-y+10-dxh*.05)/(2+np.maximum(dxh,0)*.14))**2)*np.exp(-np.maximum(dxh,0)/85)*.60)[...,None]*C(1.,.84,.52)
    return im
def cena(t,tau):
    f=TAU*t;au=aurora(t);v=Y/HZ;a1=float(sm(1.6,4.6,tau));im=mix(np.broadcast_to(C(.012,.018,.075),(PH,PW,3)),C(.05,.13,.24),sm(.1,1.,v)).copy()
    for x,y,b,p in ES:im[y,x]+=(.12+.85*b**3)*(.6+.4*np.sin(TAU*p+(1+int(p*4))*f))
    im+=au*1.05*a1;lz=au[:120].mean((0,1))*5.5*a1+C(.05,.08,.14)
    for i,(m,l,c) in enumerate(SE):
        cb=(C(.34,.42,.58),C(.26,.34,.50),C(.20,.28,.42))[i];s=mix(np.broadcast_to(cb*.22,im.shape),C(.80,.90,1.)*(lz*.85+.12),l*(.75+.25*sm(40,0,Y-c)));im=np.where(m[...,None],s,im);im=mix(im,lz*.42+C(.02,.04,.07),np.exp(-np.maximum(HZ-Y,0)/(9.+5*i))*m*(.55-.1*i))
    m=MA[...,0]>=0;im=np.where(m[...,None],MA*(.7+lz*1.1),im);st=C(.40,.42,.50)*(lz*.9+.16);im=np.where(VI[...,None],st*VL[...,None],im);im=np.where(DEK[...,None],C(.80,.88,1.)*(lz*.95+.16),im)
    im=trem(im,t,1.);xh=(t-V0)/(V1-V0)*DIST-10
    # fumaca: cada sopro nasce onde a chamine estava
    for i in range(64):
        te=V0+(V1-V0)*(i+.5)/64*.68;a=((t-te)%1)*NQ/30
        if a<4.6:
            x=(te-V0)/(V1-V0)*DIST-10+a*5+3*np.sin(i*2.3+a);y=DK-25-15*a**.75-2*np.sin(i*1.7+a*2);s=2.4+4.4*a**.8;k=float(sm(4.6,3.2,a))*.85*np.exp(-a/2.)*min(1,a*7);d2=((X-x)**2+(Y-y)**2)/(s*s);b=np.exp(-d2**1.3);sh=np.clip(.65-.35*(Y-y)/s,.3,1.1);c=(lz*1.05+.34)*sh[...,None]+C(1.,.5,.18)*(.55*np.exp(-a/.35));im=im+(c-im)*(b*k)[...,None]
    # janelas iluminam a neblina
    if V0<=t<=V1:im+=(np.exp(-((Y-DK+10)/16)**2)*sm(xh-190,xh-150,X)*sm(xh+20,xh-10,X)*.10)[...,None]*C(1.,.62,.25)
    # lago gelado: reflexo ondulado
    dy=Y-HZ;o=tx(R1,X*2.+0*t,dy*9+0)-.5;rf=cv2.remap(im,A(X+o*7*sm(0,30,dy)+.6*np.sin(dy*.9+3*f)),A(np.clip(HZ-1-dy*1.35+o*5,0,HZ-1)),1,borderMode=cv2.BORDER_REPLICATE);ge=np.clip(1-np.abs(tx(R1,X*1.4+80,dy*5)-.5)*22,0,1)*.22;la=rf*(.66*np.exp(-dy/70))[...,None]+C(.015,.035,.06)+(ge*sm(2,20,dy))[...,None]*(lz+.08);im=np.where((Y>HZ)[...,None],la,im);im=np.where(((Y>=HZ-1)&(Y<=HZ+1)&(m|(X<70)|(X>PW-70)))[...,None],C(.75,.85,1.)*(lz*.8+.1),im)
    m=MF[...,0]>=0;im=np.where(m[...,None],MF*(1.+lz*2.2),im)
    for a,b,e,p,k in NE:
        y=((b+t*(2+int(3*e)))%1)*(PH+6)-3;x=(a*PW+8*np.sin(TAU*p+f*2)+10*np.sin(y*.03+p*9))%PW;xi,yi=int(x),int(y)
        if 0<=yi<PH:im[yi,xi]=im[yi,xi]*.4+(C(.75,.85,1.)*(.25+.6*k))
    if tau<6:                                              # o farol da locomotiva revela a noite
        rv=sm(xh+70,xh-60,X+14*(R3[:PH,:PW]-.5)*2)*float(sm(0,.5,tau)) if t>=V0 else sm(6*0+1,0,X*0);rv=np.maximum(rv,float(sm(3.2,5.,tau)));im=im*rv[...,None]
        if t>=V0:d=np.hypot(X-xh,Y-DK+13);im+=(np.exp(-d/20)*.35*float(sm(0,.5,tau)*sm(5.6,4.6,tau)))[...,None]*C(1.,.8,.45)
        im*=float(sm(0,.6,tau))
    vg=1-.30*(((X/PW-.5)*2)**2*.5+((Y/PH-.5)*2)**2*.6)**1.5;return im*vg[...,None]
