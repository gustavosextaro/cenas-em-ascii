"""O Farol: paisagem original em caracteres, 100% calculada (numpy + OpenCV). Laço de 20 s:
entardecer -> noite -> tempestade -> amanhecer.
  python farol.py quadro 0,150,320 pref_      |  python farol.py video saida.mp4 [3840]"""
import sys,os,subprocess,numpy as np,cv2
from multiprocessing import Pool
from guardiao import ruido,sm,fonte
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1);A=np.float32;TAU=2*np.pi
FPS,SEG=30,20;NQ=FPS*SEG;PW,PH=384,216;HZ=112;N=512
Y,X=np.mgrid[0:PH,0:PW].astype(A)
R1,R2,R3=ruido(N,N,6,1,4),ruido(N,N,5,2,8),ruido(N,N,4,3,16)
def tx(n,u,v):return cv2.remap(n,A(np.mod(u,N)),A(np.mod(v,N)),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
def C(*a):return A(a)
def mix(a,b,k):return a+(b-a)*(k[...,None] if isinstance(k,np.ndarray) and k.ndim==2 else k)
# cada hora é uma linha de cores; a cena só conhece a mistura entre elas
T=dict(topo=[(.16,.13,.36),(.015,.03,.11),(.07,.09,.13),(.28,.40,.68)],meio=[(.86,.33,.36),(.04,.09,.25),(.13,.17,.22),(.86,.62,.72)],hor=[(1.,.66,.30),(.10,.20,.42),(.24,.30,.35),(1.,.84,.66)],
 nluz=[(1.,.52,.36),(.22,.32,.58),(.30,.36,.42),(1.,.86,.84)],nsom=[(.36,.17,.38),(.035,.06,.16),(.055,.07,.10),(.56,.46,.66)],mar=[(.13,.13,.30),(.01,.04,.12),(.04,.085,.11),(.10,.28,.42)],crista=[(.95,.52,.40),(.16,.32,.55),(.42,.52,.56),(.74,.80,.86)],
 luz=[(1.25,.76,.52),(.20,.30,.56),(.34,.41,.48),(1.12,.92,.86)],som=[(.30,.20,.36),(.045,.07,.17),(.10,.125,.16),(.32,.34,.50)])
T={k:A(v) for k,v in T.items()}
def pesos(t):
    f=(t*4)%4;i=int(f);k=float(sm(.52,1.0,f-i));w=np.zeros(4,A);w[i]=1-k;w[(i+1)%4]+=k;return w
g=np.random.default_rng(4)
EST=[(int(a*PW),int(b*92),c,int(d*4)+2,e*TAU) for a,b,c,d,e in g.random((170,5))]
CHU=g.random((900,4));ESP=g.random((260,6));GAI=[(0,0),(-9,4),(-15,-3),(-24,2),(11,6)]
# ---------------- terra firme: calculada uma vez ----------------
ry=np.interp(Y[:,0],[96,112,130,150,172,190],[268,252,246,238,232,226])+7*(tx(R3,Y[:,:1]*9,Y[:,:1]*0+40)[:,0]-.5)+5*np.sign(np.sin(Y[:,0]*.42))*.6
yt=np.interp(X[0],[230,256,300,340,384],[112,103,97,94,99])+4*(tx(R2,X[:1]*3,X[:1]*0+9)[0]-.5)
PE=177+4*(tx(R3,X[:1]*4,X[:1]*0+77)[0]-.5)
ROC=(X>ry[:,None])&(Y>yt[None])&(Y<PE[None])
h=1.0*tx(R1,X*2.2+Y*.8,Y*3.4)+.55*np.abs(tx(R2,X*2.6,Y*1.1+X*.3)-.5)*2+.25*tx(R3,X*4,Y*7);h=cv2.GaussianBlur(h,(0,0),.7)
gx,gy=cv2.Sobel(h,cv2.CV_32F,1,0),cv2.Sobel(h,cv2.CV_32F,0,1)
RL=np.clip(.36-1.25*gx-.95*gy,0,1)*(.45+.55*sm(PE.max(),100,Y));RL*=1-.6*np.exp(-np.maximum(X-ry[:,None],0)/3.)*0;RL=A(np.round(RL*7)/7)
GRA=ROC&(Y<yt[None]+7+7*tx(R3,X*5,Y*0+33));RA=np.where(GRA[...,None],C(.33,.52,.24)*(.7+.6*tx(R3,X*9,Y*5))[...,None],mix(C(.50,.42,.42),C(.62,.53,.46),tx(R1,X,Y*6)))
FX,FB,FT=306.,98.,33.                                       # farol: eixo, base, topo da torre
k=np.clip((Y-FT)/(FB-FT),0,1);lw=4.6+3.9*k**1.3;TOR=(np.abs(X+.5-FX)<lw)&(Y>=FT)&(Y<FB);u=np.clip((X+.5-FX)/lw,-1,1)
FAI=(np.floor((Y-FT)/13)%2==1);TA=np.where(FAI[...,None],C(.10,.50,.52),C(.96,.93,.88));TL=np.clip(np.sqrt(1-u*u*.98)*.45+.55*(-u)*.9+.12,0,1)
FJ=[(FX-1,44),(FX+1,61),(FX-1,78)]
CA=(X>336)&(X<366)&(Y>=82)&(Y<98);TE=(Y>=73)&(Y<83)&(np.abs(X-351)<18-(83-Y)*.95);CH=(X>358)&(X<362)&(Y>=69)&(Y<79)
CJ=((X>340)&(X<345)|(X>355)&(X<360))&(Y>=86)&(Y<92)
LX,LY=FX,25.5                                              # lanterna
def raio(sem,x0):
    r=np.random.default_rng(sem);p=[(x0,18.)];m=np.zeros((PH,PW),np.uint8)
    while p[-1][1]<HZ-2:p.append((p[-1][0]+r.normal(0,5),p[-1][1]+r.uniform(3,8)))
    P=np.int32(p);cv2.polylines(m,[P],False,255,1)
    for j in r.integers(2,len(P)-4,4):
        q=[tuple(map(float,P[j]))];s=r.choice([-1,1])
        for _ in range(r.integers(3,7)):q.append((q[-1][0]+s*r.uniform(2,7),q[-1][1]+r.uniform(2,6)))
        cv2.polylines(m,[np.int32(q)],False,120,1)
    return m.astype(A)/255
RAI=[(.548,raio(8,96.)),(.622,raio(21,176.))]
def blur(a,s):return cv2.GaussianBlur(a,(0,0),s)
def cena(q):
    t=q/NQ;w=pesos(t);c={n:(v*w[:,None]).sum(0) for n,v in T.items()};W=TAU*t;ent,noi,tem,ama=map(float,w);esc=noi+tem
    # ---- céu, astro, estrelas ----
    v=Y/HZ;ceu=mix(np.broadcast_to(c['topo'],(PH,PW,3)),c['meio'],sm(.05,.72,v));ceu=mix(ceu,c['hor'],sm(.55,1.0,v))
    f4=(t*4)%4;sx=118.;sy=74+38*sm(.0,.95,f4) if f4<2 else 118-46*sm(2.55,3.6,f4);d=np.hypot(X-sx,Y-sy);so=ent+ama
    ceu=ceu+np.exp(-d/26)[...,None]*c['hor']*(.50*ent+.20*ama)+np.exp(-d/75)[...,None]*c['meio']*(.30*ent+.08*ama);ceu=np.where((d<9.5)[...,None],mix(ceu,C(1.25,1.02,.70),min(1,so*1.3)),ceu)
    if noi>.02:
        for x,y,b,n,p in EST:ceu[y,x]+=noi*b*(.55+.45*np.sin(n*3*W+p))*C(.8,.88,1)
        mx,my=112-26*(t-.25)*4,34+8*abs(t-.27)*4;dl=np.hypot(X-mx,Y-my);ceu+=noi*np.exp(-np.maximum(dl-8,0)/15)[...,None]*C(.16,.24,.42);lu=(dl<8.4);ceu=np.where(lu[...,None],mix(ceu,C(.92,.95,1.)*(.80+.25*tx(R2,X*7,Y*7))[...,None],noi),ceu)
    # ---- nuvens: teto em perspectiva + cúmulos, iluminados pela diferença de densidade ----
    lado=-1. if so>.5 else -.4
    pr=150./(np.maximum(HZ-Y,0)+16);U,V=(X-150)*pr*.42,pr*46;ds=.62*tx(R1,U+N*t,V)+.38*tx(R2,U*1.7+2*N*t,V*1.6);d2=.62*tx(R1,U+N*t+lado*7,V+6)+.38*tx(R2,U*1.7+2*N*t+lado*8,V*1.6+7)
    lim=.58-.24*tem+.05*noi;cob=sm(lim,lim+.10,ds)*sm(HZ+1,HZ-12,Y);il=np.clip(.45+4.2*(ds-d2)+.35*np.exp(-d/60)*so,0,1);il=np.round(il*5)/5
    ceu=mix(ceu,mix(np.broadcast_to(c['nsom'],ceu.shape),c['nluz'],il),cob*(.92))
    cu=tx(R1,X*1.05+N*t+200,Y*2.3+50)*.75+tx(R3,X*2+N*t,Y*3)*.25;base=1-np.abs(Y-86)/30.;cc=cu+.42*base-.20*(1-tem);c2=sm(.70,.75,cc);c3=np.clip((cc-np.roll(np.roll(cc,3,0),int(-3*lado),1))*5+.42,0,1);c3=np.round(c3*5)/5
    ceu=mix(ceu,mix(np.broadcast_to(c['nsom'],ceu.shape),c['nluz'],c3)*1.02,c2*sm(HZ,HZ-7,Y))
    cl=0.
    for t0,m in RAI:
        a=(t-t0)*SEG
        if 0<=a<1.3:
            i=np.exp(-a/.34)*min(1,a*12+.35);cl+=i;ceu+=(cob*.45*i*np.exp(-np.abs(X-m.max(0).argmax())/90))[...,None]*C(.65,.72,1);ceu+=(blur(m,2.2)*2.2+m*1.5)[...,None]*C(.75,.82,1)*i
    img=ceu
    # ---- mar: ondas em perspectiva, reflexo do céu e trilha de luz ----
    dy=np.maximum(Y-HZ,.5);z=900./dy;xx=(X-190)*z/115.;am=1+1.5*tem
    o=.6*tx(R1,xx*3.1+N*t*2,z*5.2-N*t*3)+.4*tx(R2,xx*5+N*t*2,z*9-N*t*5);o2=tx(R1,xx*3.1+N*t*2,z*5.2-N*t*3+9);cr=np.clip((o-o2)*3*am+.32,0,1)
    ry_=np.clip(2*HZ-Y-4+(o-.5)*26*sm(0,60,dy),0,HZ-2);rx=X+(o-.5)*30*sm(0,40,dy);ref=cv2.remap(img,A(rx),A(ry_),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    fr=.62*np.exp(-dy/52)+.10;mar=mix(np.broadcast_to(c['mar'],img.shape),ref,fr);mar=mix(mar,c['crista'],np.round(cr**2.2*6)/6*.60*(.35+.65*sm(0,40,dy)))
    ax=sx if so>.5 else 112-26*(t-.25)*4;tr=np.exp(-((X-ax)/(5+dy*.40))**2);gl=(tx(R3,xx*6+N*t*3,z*15-N*t*6)>.60-.16*tr)*tr
    mar=mar+(gl*(so*1.0+noi*.70)*(.35+.65*np.exp(-dy/70)))[...,None]*(C(1.1,.78,.50)*so+C(.62,.78,1.)*noi)
    esp=sm(.70,.76,o+.16*tem)*sm(6,30,dy);mar=mix(mar,c['luz']*C(.9,.95,1)*.95,esp*(.30+.55*tem));s=Y>=HZ;img=np.where(s[...,None],mar,img)
    nev=np.exp(-np.abs(Y-HZ)/5.)*(.35+.35*tem);img=mix(img,c['hor']*.92,nev*(1-ROC*1.))
    # ---- barco com lanterna, no balanço das ondas ----
    bx=-20+280*t*1.0;by=131+1.6*am*np.sin(W*9)+.6*np.sin(W*14);in_=1.3*np.sin(W*9+1)*am*.06;xb,yb=(X-bx)+(Y-by)*in_,(Y-by)-(X-bx)*in_
    ca=(yb>=0)&(yb<4.5)&(np.abs(xb+.4)<9.5-yb*1.0);cab=(yb>=-5)&(yb<0)&(xb>-6)&(xb<0);ma=(np.abs(xb-2)<.6)&(yb>-13)&(yb<0)
    img=np.where(ca[...,None],np.where((yb<1.2)[...,None],C(.95,.90,.80),C(.72,.16,.14))*(c['luz']*.75+.05),img);img=np.where(cab[...,None],C(.92,.86,.74)*(c['luz']*.7+.04),img);img=np.where(ma[...,None],C(.25,.18,.15)*(c['luz']+.1),img)
    lz=.35+.65*esc;img+=(np.exp(-np.hypot(xb-2,yb+13)/3.2)*1.2*lz)[...,None]*C(1.2,.72,.28);img+=(np.exp(-((X-bx-2)/3.5)**2)*np.exp(-np.maximum(Y-by-5,0)/12)*(Y>by+4)*(o>.5)*.75*lz)[...,None]*C(1.,.6,.25)
    # ---- falésia, casa e torre ----
    sol=c['luz']+cl*C(.55,.62,.85);r=RA*(c['som']*1.05+sol*(RL*1.25)[...,None]);img=np.where(ROC[...,None],r,img)
    dc=np.hypot(X-FX,(Y-96)*1.8);img+=(ROC*np.exp(-dc/26)*.42*esc)[...,None]*RA*C(1.6,1.05,.55)
    ac=.30+.95*esc+.2*ent;lam=C(1.35,.86,.36)*ac
    img=np.where(CA[...,None],mix(C(.86,.80,.72),C(.70,.62,.56),(X>351)*1.)*(c['som']+sol*np.where(X<352,.85,.35)[...,None]),img);img=np.where(TE[...,None],C(.62,.22,.18)*(c['som']+sol*np.where((X<351)[...,None],.9,.45))*(.85+.15*(Y%3>0))[...,None],img);img=np.where(CH[...,None],C(.5,.36,.32)*(c['som']+sol*.6),img);img=np.where(CJ[...,None],lam,img)
    img=np.where(TOR[...,None],TA*(c['som']*1.1+sol*TL[...,None]),img)
    for a,b in FJ:m=(np.abs(X-a)<1.6)&(np.abs(Y-b)<2.6);img=np.where(m[...,None],lam,img)
    m=(np.abs(X+.5-FX)<2.6)&(Y>=90)&(Y<98);img=np.where(m[...,None],C(.34,.18,.12)*(c['som']+sol*.8),img)
    m=(np.abs(X+.5-FX)<8)&(Y>=31)&(Y<34);img=np.where(m[...,None],C(.20,.22,.26)*(c['som']+sol),img);m=(np.abs(X+.5-FX)<8)&(Y>=27)&(Y<31)&((X%3==0)|(Y==27));img=np.where(m[...,None],C(.20,.22,.26)*(c['som']+sol),img)
    vd=(np.abs(X+.5-FX)<4.2)&(Y>=20)&(Y<31);img=np.where(vd[...,None],np.where((X%4==1)[...,None],C(.15,.16,.2),C(1.3,.95,.5)*(.30+.85*esc+.25*so)),img);m=(Y>=13)&(Y<20)&(np.abs(X+.5-FX)<(Y-12)*.85);img=np.where(m[...,None],C(.72,.20,.16)*(c['som']+sol*np.clip(.95-.07*(X-FX+4),.2,1.1)[...,None]),img)
    # fumaça da chaminé
    for i in range(14):
        a=(i/14+t*6)%1;px,py=360-26*a*(1+.8*tem)-4*np.sin(a*7+W*3),68-26*a*(1-.5*tem);img=mix(img,c['nluz']*.8,np.exp(-((X-px)**2+(Y-py)**2)/(2+26*a)**1.25)*.42*(1-a)*min(1,a*8))
    # ---- espuma batendo na pedra ----
    bt=.5+.5*np.sin(W*10+X*.03);fo=np.exp(-((Y-PE[None]-1)/(2.0+3.5*bt*am*.6))**2)*(X>ry[170]-14)*(tx(R3,X*7+N*t*4,Y*7)>.40);img=mix(img,c['luz']*.9+.06,np.clip(fo*.9,0,1))
    for a,b,e,p,vx,k in ESP:
        n=10;fa=(t*n+p*.25)%1;x=ry[172]+4+a*44*(1 if b>.35 else .3);yy=PE[int(min(x,PW-1))]-(14+22*b)*am*.62*4*fa*(1-fa);x+=(-10+16*vx)*fa
        xi,yi=int(x),int(yy)
        if 0<=xi<PW and 0<=yi<PH:img[yi,xi]=mix(img[yi,xi],c['luz']*.95+.08,.85*(1-fa))
    # ---- feixe do farol: gira em 3D, aparece mais no escuro e na chuva ----
    for s in(0,np.pi):
        an=W*4+s+.6;co,se=np.cos(an),np.sin(an);dx=X-LX;al=dx*np.sign(co);hw=1.6+np.abs(dx)*(.045+.05*max(se,0))/(abs(co)+.12);yy=LY+np.abs(dx)*.05*se/(abs(co)+.2)
        b=np.exp(-((Y-yy)/hw)**2)*(al>0)*np.exp(-np.abs(dx)/(330*abs(co)+6))*(.75+.5*tx(R1,X*1.5-N*t*2,Y*3))*(2.2/(1.2+hw*.16));img+=(b*(1-TOR*.9)*(.05*so+.42*noi+.55*tem))[...,None]*C(1.,.88,.58)
        if se>0:br=se**14;img+=((np.exp(-np.hypot(dx,Y-LY)/16)*1.1+np.exp(-np.abs(Y-LY)/1.1)*np.exp(-np.abs(dx)/50)*.7)*br*(.12*so+esc))[...,None]*C(1.,.86,.55)
    img+=(np.exp(-np.hypot(X-LX,Y-LY)/7)*(.15+.65*esc))[...,None]*C(1.,.75,.38)
    # ---- chuva, gaivotas, pedras e capim do primeiro plano ----
    if tem>.03:
        for a,b,e,p in CHU[:int(900*min(1,tem*1.2))]:
            n=int(16+e*12);fa=(b+t*n)%1;L=4+int(6*p);x0,y0=a*(PW+70)-fa*46,fa*(PH+20)-10
            for j in range(L):
                xi,yi=int(x0-j*-.2),int(y0-j)
                if 0<=xi<PW and 0<=yi<PH:img[yi,xi]+=(.05+.13*p)*tem*C(.75,.88,1)*(1+cl)
    if so>.05:
        for i,(ox,oy) in enumerate(GAI):
            x=(420-520*((t*2+.1)%1))+ox;y=52+oy+5*np.sin(W*4+i);k=np.sin(W*34+i*1.9)
            for j in range(-3,4):
                xi,yi=int(x+j),int(y-abs(j)*.55*k)
                if 0<=xi<PW and 0<=yi<HZ:img[yi,xi]=mix(img[yi,xi],C(.10,.09,.16),so)
    pg=192+9*np.sin(X*.035+.8)+7*(tx(R2,X*2.5,X*0+60)-.5)*2-15*np.exp(-((X-26)/30)**2);PG=Y>pg;e=np.clip(.25-1.6*np.roll(gx,40,1)-1.2*np.roll(gy,40,1),0,1);e=np.round(e*5)/5
    img=np.where(PG[...,None],C(.20,.17,.20)*(c['som']*.9+sol*(e*.85)[...,None]),img)
    for i in range(330):
        a,b,e1,p=CHU[i];x0=a*PW;y0=pg[0,int(x0)]+2+b*16;H=5+int(9*e1);ve=(.35+.5*tem+.22*np.sin(W*6+x0*.05)+.10*np.sin(W*15+p*9))
        for j in range(H):
            k=j/H;xi,yi=int(x0-ve*H*.8*k*k),int(y0-j)
            if 0<=xi<PW and 0<=yi<PH:img[yi,xi]=C(.24,.40,.20)*(.45+.6*p)*(c['som']+sol*(.15+.75*k*k))
    img=img*(1+.10*cl);vg=1-.32*(((X/PW-.5)*2)**2*.5+((Y/PH-.5)*2)**2*.6)**1.5;return np.clip(img*vg[...,None],0,1.6)
ANG=np.mod(np.arctan2(Y-LY,X-LX)-np.pi*.95,TAU);DLA=np.hypot(X-LX,Y-LY);GRAO=np.random.default_rng(6).random((PH,PW)).astype(A);cena0=cena
def cena(q):                                               # abertura: o feixe gira e pinta a paisagem
    if q<10000:return cena0(q)
    if q>=20000:i=q-20000;ta=6*(1-(i+1)/50);q=i
    else:ta=(q-10000)/30;q=NQ-180+q-10000
    im=cena0(q);v=float(np.clip((ta-1.15)/3.7,0,1));v=v*v*(3-2*v);fr=v*(TAU+.75)-.12;d=fr-ANG;m=sm(-.05,.42,d-.34*GRAO-3.2*GRAO*np.clip(1-ANG/.42,0,1)**1.5);acesa=float(np.interp(ta,[.35,.5,.75,.95,1.2],[0,.8,.25,.9,1])) if ta>.35 else 0.
    fx=np.exp(-(d/.055)**2)+.38*np.exp(-np.maximum(d,0)/.22)*(d>0);k=float(sm(5.0,4.4,ta))*(ta>1.1);lu=im@C(.3,.55,.15);im=im*m[...,None]+(fx*k*(.32+.8*lu)*np.exp(-DLA/420))[...,None]*C(1.,.86,.52)
    im=im+((np.exp(-DLA/4)*1.3+np.exp(-DLA/20)*.40)*acesa*float(sm(6.,4.6,ta)))[...,None]*C(1.,.78,.40);return A(np.clip(im,0,1.7))
# ---------------- pontos de cor -> letras ----------------
B4=A([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47;BAY=np.tile(B4,(PH//4,PW//4))[...,None]
RAM=[".'`,",":;~-","+=<>","ivcx","zsoe","anuj","XZK5","0Q8G","B#&@"];HSH=np.random.default_rng(9).integers(0,4,(PH//2,PW))
def atl(p):
    f=ImageFont.truetype(fonte(),int(p*1.98));o=[]
    for l in RAM:
        for ch in l:i=Image.new('L',(p,2*p));ImageDraw.Draw(i).text((p/2,p),ch,255,font=f,anchor='mm');o.append(np.asarray(i,A)/255)
    return np.stack(o)
def quadro(q,p,at):
    im=cena(q);S=np.clip(im,0,1)**.92;S=np.clip(np.round((S+BAY/22)*22)/22,0,1);l=(S@C(.3,.55,.15));l2=(l[0::2]+l[1::2])/2;i=np.clip((l2**.65*len(RAM)).astype(int),0,len(RAM)-1)*4+HSH
    M=at[i].transpose(0,2,1,3).reshape(PH*p,PW*p);G=cv2.resize(S,(PW*p,PH*p),interpolation=cv2.INTER_NEAREST)
    br=np.maximum(im-.74,0);bl=blur(im,1.2)*.0+blur(br,2.2)*.55+blur(br,7)*.55;bl=cv2.resize(bl,(PW*p,PH*p),interpolation=cv2.INTER_LINEAR)
    return (np.clip(G*(.52+.72*M[...,None])+bl,0,1)*255).astype(np.uint8)
def _um(a):q,p,s=a;cv2.imwrite(s,quadro(q,p,atl(p))[...,::-1])
def _tr(a):
    n,i,j,p=a;at=atl(p);s=f'_f{n:02d}.mp4';P=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{PW*p}x{PH*p}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','21','-threads','2','-pix_fmt','yuv420p',s],stdin=subprocess.PIPE)
    for q in range(i,j):P.stdin.write(quadro(q,p,at).tobytes())
    P.stdin.close();P.wait();return s
if __name__=='__main__':
    if sys.argv[1]=='quadro':
        with Pool(6) as p:p.map(_um,[(int(q),5,f'{sys.argv[3]}{q}.png') for q in sys.argv[2].split(',')])
    else:
        l=int(sys.argv[3]) if len(sys.argv)>3 else 3840;K=11;b=np.linspace(0,NQ,K+1).astype(int)
        with Pool(K) as p:t=p.map(_tr,[(n,b[n],b[n+1],l//PW) for n in range(K)])
        open('_lf.txt','w').write(''.join(f"file '{x}'\n" for x in t));subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i','_lf.txt','-c','copy','-movflags','+faststart',sys.argv[2]],check=True)
        for x in t+['_lf.txt']:os.remove(x)
