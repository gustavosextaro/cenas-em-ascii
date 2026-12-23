"""Guardião do bambuzal: cena original em caracteres, 100% calculada em Python (numpy + OpenCV).
  python guardiao.py quadro 40 saida.png        um quadro
  python guardiao.py video saida.mp4 [largura]  laço completo (3840 = 4K)"""
import sys,os,subprocess,numpy as np,cv2
from multiprocessing import Pool
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
FPS,SEG=30,12;NQ=FPS*SEG;TAU=2*np.pi
COL,LIN=384,108;SX,SY=3,6;BW,BH=COL*SX,LIN*SY           # cada letra enxerga 3x6 amostras da cena
PRATA=np.float32([.86,.90,1.]);AZUL=np.float32([.10,.34,1.]);OURO=np.float32([1.,.70,.26]);VERDE=np.float32([.42,.62,.60])
rng=np.random.default_rng(7);A=np.float32
def nor(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-6)
def sm(a,b,x):x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def interp(p,n):
    p=A(p);t=np.linspace(0,len(p)-1,n);i=np.clip(t.astype(int),0,len(p)-2);f=(t-i)[:,None]
    P=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]);a,b,c,d=P[i],P[i+1],P[i+2],P[i+3]
    return A(.5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3))
def ruido(h,w,oit,sem,per=4):                              # ruído que emenda nas bordas
    r=np.random.default_rng(sem);o=np.zeros((h,w),A);a=1.
    for k in range(oit):
        n=per*2**k;g=r.random((n,n)).astype(A);g=np.pad(g,2,mode='wrap');s=(int(w*(n+4)/n),int(h*(n+4)/n))
        G=cv2.resize(g,s,interpolation=cv2.INTER_CUBIC);y,x=(s[1]-h)//2,(s[0]-w)//2;o+=a*G[y:y+h,x:x+w];a*=.52
    return (o-o.min())/(o.max()-o.min())
def tubo(c,rx,rz,n,m,lado=(1,0,0),disp=None,arco=(0,TAU)):
    c=interp(c,n);k=np.linspace(0,1,n);rx=np.interp(k,np.linspace(0,1,len(rx)),rx);rz=np.interp(k,np.linspace(0,1,len(rz)),rz)
    t=nor(np.gradient(c,axis=0));s=A(lado)-t*(t@A(lado))[:,None];s=nor(s);f=np.cross(s,t)
    th=np.linspace(*arco,m);d=1+(disp(k[:,None],th[None]) if disp else 0)*np.ones((n,m))
    return A(c[:,None]+(rx[:,None]*np.cos(th)*d)[...,None]*s[:,None]+(rz[:,None]*np.sin(th)*d)[...,None]*f[:,None])
def bola(c,r,n=24,m=40,disp=None):
    u=np.linspace(-np.pi/2,np.pi/2,n)[:,None];v=np.linspace(0,TAU,m)[None];d=1+(disp(u,v) if disp else 0)
    return A(np.stack([c[0]+r[0]*np.cos(u)*np.cos(v)*d,c[1]+r[1]*np.sin(u)*d*np.ones_like(v),c[2]+r[2]*np.cos(u)*np.sin(v)*d],-1))
def lamina(k,n):f=(k*n)%1;return f                         # dente de serra das placas
# ---------------- figura (virada para +z) ----------------
def giro(a):c,s=np.cos(a),np.sin(a);return A([[c,0,s],[0,1,0],[-s,0,c]])
YAW,POS=giro(-.42),A([.52,.0,0])
def corpo(q):
    f=TAU*q/NQ;re=.007*np.sin(3*f);S=[]                    # superfícies: (grade, brilho, cor, especular)
    def add(g,l,c=PRATA,e=.3):
        l=np.broadcast_to(A(l),g.shape[:2]);c=np.broadcast_to(A(c),g.shape);S.append((g,l,c,e))
    u=np.array([0,re,0],A)
    for s in (-1,1):
        pr=lambda k,t,s=s:(.03+.10*k)*np.abs(np.sin(7*t+1.2*np.sin(3*k+s)))+.03*k*np.sin(3*t+5*k-6*f+s)
        g=tubo([(s*.09,1.0,0),(s*.15,.74,.03),(s*.23+.02,.42,.08-s*.05),(s*.31+.01,.05,-s*.10)],[.12,.16,.19,.22],[.13,.17,.19,.21],64,150,disp=pr)
        k,t=np.meshgrid(np.linspace(0,1,64),np.linspace(0,TAU,150),indexing='ij');add(g,.30+.22*np.abs(np.sin(7*t+1.2*np.sin(3*k+s))),e=.05)
        add(bola((s*.31,.03,.09-s*.10),(.06,.045,.13)),.35)
    # couraça de lâminas, com amarração azul
    g=tubo([u*0+(0,.94,0),u+(0,1.12,0),u+(0,1.30,.01),u+(0,1.47,0)],[.165,.165,.205,.19],[.125,.13,.155,.12],90,120,disp=lambda k,t:.055*lamina(k,8))
    k,t=np.meshgrid(np.linspace(0,1,90),np.linspace(0,TAU,120),indexing='ij');nó=(np.abs(np.sin(t*18))>.72)&(lamina(k,8)<.45)
    add(g,np.where(nó,.75,.35+.45*lamina(k,8)),np.where(nó[...,None],AZUL,PRATA),.6)
    add(tubo([(0,.93,0),(0,1.01,0)],[.185,.185],[.145,.145],10,90,disp=lambda k,t:.03*np.sin(k*np.pi*4)),.55,AZUL,.2)
    def placa(P,n,cor=PRATA):                              # P(k,v)->pontos; placas sobrepostas
        k,v=np.meshgrid(np.linspace(0,1,56),np.linspace(-1,1,40),indexing='ij');g=A(P(k,v,.016*lamina(k,n)));l=lamina(k,n)
        nó=(np.abs(np.sin(v*11))>.75)&(l<.5);brd=(np.abs(v)>.93)|(k>.97)
        add(g,np.where(brd,.95,np.where(nó,.7,.38+.5*l)),np.where(brd[...,None],OURO,np.where(nó[...,None],AZUL,cor)),.7)
    for i in range(7):
        a0=TAU*i/7+np.pi/2;sw=.10*np.sin(2*f+i*1.3)*.4
        def P(k,v,d,a0=a0,sw=sw):a=a0+v*.40;r=.185+.15*k+d+sw*k*.5;return np.stack([r*1.08*np.cos(a),.98-.36*k,r*.86*np.sin(a)],-1)
        placa(P,5)
    for s in (-1,1):
        def P(k,v,d,s=s):
            a=v*.95;return np.stack([s*(.215+.12*np.sqrt(k)+.05*np.cos(a)+d+.02*np.sin(2*f+s)*k),1.52+re-.34*k-.02*v*v,.155*np.sin(a)*(1+.15*k)],-1)
        placa(P,6)
    # braços: um segura a espada baixa, o outro repousa na bainha
    M1=A((-.385,.935+re,.25));M2=A((.27,1.02+re,.17));fold=lambda k,t:.07*np.sin(k*34+2*np.sin(t))
    for O,E,M in(((-.22,1.42+re,0),(-.43,1.17+re,.04),M1),((.22,1.42+re,0),(.46,1.18+re,-.03),M2)):
        add(tubo([O,tuple((A(O)+E)/2),E,tuple((A(E)*.45+M*.55))],[.085,.085,.08,.085],[.085,.09,.085,.09],50,60,(0,0,1),fold),.72,e=.05)
        a=A(E)*.55+M*.45;add(tubo([a,(a+M)/2,M],[.052,.047,.036],[.052,.047,.036],36,40,(0,0,1),lambda k,t:.10*lamina(k,5)),.75,e=.8)
        add(bola(M,(.045,.05,.045),disp=lambda a,b:.10*np.abs(np.sin(a*5))),.6)
    D=nor(A((-.60,-.70,.30)));B=nor(np.cross(D,A((.25,.1,1.))));H=M1
    add(tubo([H-D*.20,H,H+D*.10],[.018]*3,[.018]*3,40,20,(0,0,1),lambda k,t:.25*np.sign(np.sin(k*40+t))),.7,AZUL,.3)
    k,t=np.meshgrid(np.linspace(0,1,8),np.linspace(0,TAU,40),indexing='ij');n2=np.cross(D,B)
    add(A(H+D*.11+(k*.052*np.cos(t))[...,None]*B+(k*.052*np.sin(t))[...,None]*n2),.9,OURO,.8)
    k,v=np.meshgrid(np.linspace(0,1,120),np.linspace(-1,1,10),indexing='ij');w=.019*(1-sm(.93,1,k))
    g=A(H+D*(.12+.86*k)[...,None]+B*(v*w+.075*k*k)[...,None]);br=np.exp(-((k-((q/NQ*3)%1)*1.6+.3)/.07)**2);add(g,.85+.15*(v>0)+1.3*br,A((.95,.98,1)),1.2)
    e=M2;add(tubo([e+A((-.03,.02,.10)),e,e+A((.13,-.12,-.33)),e+A((.24,-.30,-.68))],[.024]*4,[.03]*4,60,20),.5,AZUL*.7+PRATA*.2,.9)
    # cabeça: máscara, elmo canelado, protetor de nuca e crista de três lâminas
    hy=1.665+re;gy=giro(.18*np.sin(f)+.05*np.sin(2*f));C=A((0,hy,.012));n0=len(S)
    msk=lambda a,b:.05*np.sin(a*16)*(a<-.1)*(np.sin(b)>.2)+.10*np.exp(-((b-np.pi/2)/.22)**2)*np.exp(-((a+.05)/.3)**2)
    a,b=np.meshgrid(np.linspace(-np.pi/2,np.pi/2,60),np.linspace(0,TAU,90),indexing='ij');olho=np.exp(-((np.abs(b-np.pi/2)-.42)/.21)**2-((a-.22-.25*(np.abs(b-np.pi/2)-.42))/.10)**2)
    add(bola((0,-.01,.0),(.088,.125,.105),60,90,msk),.62+4.5*olho,PRATA+(AZUL*1.3-PRATA)*np.clip(olho*2,0,1)[...,None],.5)
    k,t=np.meshgrid(np.linspace(0,1,40),np.linspace(0,TAU,120),indexing='ij')
    r=np.cos(k*np.pi/2)**.8;d=1+.035*np.abs(np.sin(t*9));add(A(np.stack([.135*r*np.cos(t)*d,.045+.135*np.sin(k*np.pi/2),-.01+.152*r*np.sin(t)*d],-1)),.45+.4*np.abs(np.sin(t*9)),PRATA,.8)
    k,t=np.meshgrid(np.linspace(0,1,60),np.linspace(.93*np.pi,2.07*np.pi,110),indexing='ij');r=.140+.125*k**1.2+.014*lamina(k,5);nó=(np.abs(np.sin(t*22))>.75)&(lamina(k,5)<.5)
    add(A(np.stack([r*np.cos(t),.05-.17*k+0*t,-.01+r*np.sin(t)*1.02],-1)),np.where(nó,.75,.35+.5*lamina(k,5)),np.where(nó[...,None],AZUL,PRATA),.6)
    k,t=np.meshgrid(np.linspace(0,1,10),np.linspace(.12*np.pi,.88*np.pi,60),indexing='ij');add(A(np.stack([(.137+.05*k)*np.cos(t),.050-.018*k+0*t,-.01+(.155+.06*k)*np.sin(t)],-1)),.7+.3*k,np.where((k>.8)[...,None],OURO,PRATA),.7)
    for an,cp in((-.62,.30),(.95,.17)):
        k,v=np.meshgrid(np.linspace(0,1,40),np.linspace(-1,1,8),indexing='ij');w=.026*np.sin(np.pi*np.clip(k*.86+.14,0,1))**.7
        add(A(np.stack([np.sin(an)*(.02+cp*k)+v*w*np.cos(an)+np.sin(an)*.10*k*k,.085+np.cos(an)*cp*k-v*w*np.sin(an),.145-.05*k*k+0*k],-1)),.9,OURO,.8)
    for i in range(n0,len(S)):g,l,c,e=S[i];S[i]=(A((g*1.17)@gy.T+C),l,c,e)
    add(tubo([(0,1.47+re,-.01),(0,1.56+re,0)],[.17,.12],[.15,.12],16,90,disp=lambda k,t:.08*np.sin(9*t+4*k)),.75,AZUL,.05)
    return [(A(g@YAW.T+POS),l,c,e) for g,l,c,e in S]
# ---------------- capa: tecido de verdade (partículas + restrições), vento periódico ----------------
CU,CV=44,60
def capa():
    v=np.linspace(0,1,CV)[:,None];u=np.linspace(-1,1,CU)[None];an=u*1.15
    larg=.27+.62*v;P=A(np.stack([larg*np.sin(an)/np.sin(1.15),1.50-1.42*v+0*u,-.155*np.cos(an)*(1-.2*v)-.03-.25*v],-1));P=A(P@YAW.T+POS)
    rest=np.stack([(larg*u),1.42*v+0*u],-1);top=P[0].copy()
    def L(a,b):return np.linalg.norm(rest[a]-rest[b],axis=-1).astype(A)
    pares=[]
    for dv,du in((0,1),(1,0),(1,1),(1,-1),(0,2),(2,0)):
        sv,su=np.mgrid[0:CV-dv,max(0,-du):CU-max(0,du)];per=(su//max(1,abs(du))+0*sv)%2 if dv==0 else (sv//dv)%2
        for p in(0,1):
            m=per==p;a=(sv[m],su[m]);b=(sv[m]+dv,su[m]+du);pares.append((a,b,L(a,b)[:,None],.5 if max(abs(dv),abs(du))<2 else .10))
    Q=P.copy();h=1/FPS/5;EX=60;out=np.zeros((NQ+EX,CV,CU,3),A);uu,vv=np.meshgrid(np.linspace(0,1,CU),np.linspace(0,1,CV))
    eixo=[(A((0,1.2,0)),A((.23,.36,.18))),(A((0,.6,0)),A((.40,.50,.30)))];inv=YAW
    for q in range(-NQ//2,NQ+EX):
        for s in range(5):
            f=TAU*(q+s/5)/NQ;n=nor(np.cross(np.gradient(P,axis=0),np.gradient(P,axis=1)))
            raj=1+.35*np.sin(f*2)+.25*np.sin(f*5+1)
            W=np.stack([-4.3*raj+1.5*np.sin(9*f-7*vv+3*uu),0.5+1.4*np.sin(8*f-8*vv+5*uu+1),-.3+2.4*np.sin(7*f-6*vv-6*uu)],-1)
            vel=(P-Q)/h;rel=W-vel*.55;F=n*(n*rel).sum(-1,keepdims=True)*3.4+rel*.55;F[...,1]-=7.2
            N=P+(P-Q)*.988+A(F)*h*h;Q=P;P=A(N);P[0]=top
            for it in range(7):
                for a,b,l,k in pares:
                    d=P[b]-P[a];dl=np.sqrt((d*d).sum(-1,keepdims=True))+1e-9;c=d*((dl-l)/dl)*k;P[a]+=c;P[b]-=c
                P[0]=top
            loc=(P-POS)@inv
            for c,r in eixo:
                e=(loc-c)/r;m=np.linalg.norm(e,axis=-1,keepdims=True);loc=np.where(m<1,c+e/np.maximum(m,1e-3)*r,loc)
            P=A(loc@inv.T+POS);P[0]=top;P[...,1]=np.maximum(P[...,1],.06)
        if q>=0:out[q]=P
    # emenda o laço: distribui a pequena diferença entre fim e começo
    k=sm(0,1,np.arange(EX)/EX)[:,None,None,None];out[:EX]=out[NQ:]*(1-k)+out[:EX]*k
    return out[:NQ]
# ---------------- cenário ----------------
BAM=[(x,z,.026+.012*rng.random(),rng.random(),lean) for x,z,lean in((-2.25,-.6,.10),(-1.95,-1.9,.02),(-1.35,-3.4,.05),(2.35,-1.6,-.08),(2.2,-.3,-.06),(-2.75,-2.6,.16),(3.0,-3.0,-.03))]
def bambu(q):
    f=TAU*q/NQ;S=[];LP=[]
    for i,(x,z,r,fa,le) in enumerate(BAM):
        y=np.linspace(-.3,4.2,14);b=(.05*np.sin(2*f+fa*6)+.02*np.sin(5*f+fa*9)-.05)*(y/3)**2;c=np.stack([x+le*y+b*2.2,y,0*y+z],-1)
        nn=11;g=tubo(c,[r,r*.8],[r,r*.8],200,18,disp=lambda k,t:.16*np.exp(-(((k*nn)%1-.5)/.05)**2));k=np.linspace(0,1,200)[:,None]
        l=.36*(1-.75*np.exp(-(((k*nn)%1-.56)/.035)**2))*np.ones((1,18));S.append((g,l*(.35+.65*sm(-4,0,z)),np.broadcast_to(VERDE,g.shape),.5))
        c2=interp(c,200);r2=np.random.default_rng(100+i)
        for _ in range(26):
            j=int(60+138*r2.random());a=r2.random()*TAU;L=.22+.26*r2.random();fs=r2.random()*TAU;o=c2[j]+A((np.cos(a)*.25*r2.random(),.05,np.sin(a)*.2))
            for m in range(3):
                an=a+(m-1)*.55;s=np.linspace(0,1,18)[:,None];wv=np.linspace(-1,1,5)[None]
                tr=.10*np.sin(4*f+fs+m)+.05*np.sin(9*f+fs*2);dx,dz=np.cos(an)*.8-.42,np.sin(an)*.5;w=.020*np.sin(np.pi*np.clip(s*.9+.08,0,1))
                g=np.stack([o[0]+L*s*(dx+tr*s)+0*wv,o[1]-L*s*(.25+.55*s+tr*.6)+wv*w,o[2]+L*s*dz+wv*w*.5],-1);LP.append((A(g),(.22+.45*r2.random())*(.30+.70*sm(-4,0,z))))
    G=np.stack([a for a,_ in LP]);l=A([b for _,b in LP]);return S,(G,l)
NC=7000;cx=A(rng.uniform(-3.6,3.6,NC));cz=A(rng.uniform(-3.2,2.6,NC));ch=A(.10+.20*rng.random(NC)**1.5);cf=A(rng.random(NC)*TAU);cb=A(rng.random(NC))
def terreno(x,z):return .10*np.sin(x*1.3+1)*np.cos(z*.9)+.05*np.sin(x*3.1+z*2.3)-.02-.05*np.maximum(z,0)+.03*np.exp(-((x-.52)**2+z*z)/.5)
def capim(q):
    f=TAU*q/NQ;s=np.linspace(0,1,14)[None];v=(.45+.25*np.sin(3*f+cx*1.6+cz)+.16*np.sin(7*f+cx*3.7+cf*.3))[:,None]
    x=cx[:,None]-ch[:,None]*v*s*s*1.5;y=terreno(cx,cz)[:,None]+ch[:,None]*s*(1-.25*v*s);z=cz[:,None]+0*s
    l=(.06+1.05*s**1.6*(.15+.85*cb[:,None]**2))*(.25+.75*sm(-.25,.7,np.sin(cx*2.1+cz*1.3)+np.sin(cx*.9-cz*2.4)*.7))[:,None]*np.exp(-((cx-.2)/1.5)**2-((cz-.2)/1.5)**2*.5)[:,None]*(.35+.65*sm(-3.2,.4,cz))[:,None]
    return A(np.stack([x,y,z],-1)),A(l)
MW=560;yy,xx=np.mgrid[-1:1:MW*1j,-1:1:MW*1j].astype(A);rr=np.hypot(xx,yy)
def lua():
    m=.62+.55*(ruido(MW,MW,6,3,3)-.5);mar=ruido(MW,MW,4,11,2);m*=1-.55*sm(.50,.66,mar);r=np.random.default_rng(5);h=np.zeros_like(m)
    for _ in range(170):
        a,b=r.uniform(-.95,.95,2);R=.012+.085*r.random()**4;d=np.hypot(xx-a,yy-b)/R;h+=np.where(d<1,-(1-d*d),np.exp(-((d-1.12)/.16)**2)*.7)*R*9
    gx=cv2.GaussianBlur(h,(0,0),1.2);m+=np.clip((np.roll(gx,-3,1)-np.roll(gx,3,1)+np.roll(gx,3,0)-np.roll(gx,-3,0))*1.1,-.35,.4)
    esf=np.sqrt(np.clip(1-rr*rr,0,1));lz=np.clip(-.30*xx-.25*yy+.92*esf,0,1);return A(np.clip(m,0,1.2)*lz*(rr<1))
EST=A(np.stack([rng.integers(0,BW,230),rng.integers(0,int(BH*.75),230),rng.random(230)**2*.7+.15,rng.integers(1,5,230),rng.random(230)*TAU],-1))
NP=46;pp=A(rng.random((NP,6)))
# ---------------- câmera e projeção por pontos ----------------
FOCO=4.55
def cam(q):f=TAU*q/NQ;return A((.07*np.sin(f),1.10+.012*np.sin(2*f),6.4))
def proj(P,c):
    d=c[2]-P[...,2];e=FOCO*BH/2/np.maximum(d,.2);return BW/2+(P[...,0]-c[0])*e,BH/2-(P[...,1]-c[1])*e,d
L1=nor(A((-.80,.50,.40)));L2=nor(A((.62,.42,-.66)));SR=420
def denso(g,x,y,pas=.62):
    a=np.hypot(np.diff(x,axis=0),np.diff(y,axis=0)).sum(0).max();b=np.hypot(np.diff(x,axis=1),np.diff(y,axis=1)).sum(1).max();return max(2,int(b/pas)+2),max(2,int(a/pas)+2)
def up(a,s):
    h,w=a.shape[:2];X,Y=np.meshgrid(np.linspace(0,w-1,s[0],dtype=A),np.linspace(0,h-1,s[1],dtype=A));return cv2.remap(a,X,Y,cv2.INTER_LINEAR)
_c={}
def fixo():
    if not _c:
        _c['lua']=lua();n=ruido(256,1024,5,21,3);_c['nev']=n
    return _c
def cena(q,CP):
    k=fixo();c=cam(q);f=TAU*q/NQ;img=np.zeros((BH,BW,3),A)
    for x,y,b,h,p in EST:img[int(y),int(x)]=PRATA*b*(.55+.45*np.sin(h*f+p))*2.2
    # lua com nuvens finas passando
    R=int(BH*.42);mx,my=int(BW*.66-c[0]*30),int(BH*.40);L=cv2.resize(k['lua'],(2*R,2*R),interpolation=cv2.INTER_AREA)
    y0=max(0,my-R);sub=L[y0-(my-R):];img[y0:y0+sub.shape[0],mx-R:mx+R]=np.where((sub>0)[...,None],(sub[...,None]**1.6)*.27*A((.55,.72,1)),img[y0:y0+sub.shape[0],mx-R:mx+R])
    yy2,xx2=np.mgrid[0:BH,0:BW].astype(A);d=np.hypot(xx2-mx,yy2-my)/R;img+=(np.exp(-np.maximum(d-1,0)*9)*.05*(d>1))[...,None]*A((.45,.62,1))
    nv=np.roll(k['nev'],int(1024*q/NQ),1);nv=cv2.resize(np.hstack([nv,nv]),(BW*2,BH))[:,:BW];fa=np.exp(-((yy2/BH-.47)/.13)**2)*sm(.42,.70,nv);img*=(1-.80*fa)[...,None];img+=(fa*np.exp(-d*.9)*.10)[...,None]*A((.6,.75,1))
    Sf=[(CP,None,None,.10)]+corpo(q);Sb,(LG,Ll)=bambu(q)
    # mapa de sombra da luz principal
    ax=nor(np.cross(A((0,1,0)),L1));ay=np.cross(L1,ax);O=POS+A((-.3,.9,0));sh=np.full(SR*SR,-9,A);D=[]
    def ls(P):r=P-O;return ((r@ax)/1.7*SR/2+SR/2).astype(int).clip(0,SR-1),((r@ay)/1.7*SR/2+SR/2).astype(int).clip(0,SR-1),r@L1
    for n,(g,l,cor,e) in enumerate(Sf+Sb):
        N=nor(np.cross(np.gradient(g,axis=0),np.gradient(g,axis=1)));x,y,_=proj(g,c);s=denso(g,x,y)
        if l is None:
            u=np.linspace(0,1,CU)[None];v=np.linspace(0,1,CV)[:,None];borda=(v>.955)|(u<.025)|(u>.975);l=np.where(borda,.95,.62+0*u*v);cor=np.where(borda[...,None],OURO*.9,AZUL)*np.ones((CV,CU,1))
        D.append((up(g,s).reshape(-1,3),nor(up(A(N),s)).reshape(-1,3),up(A(l),s).ravel(),up(A(cor),s).reshape(-1,3),e,n<len(Sf)))
    for P,*_,fig in D:
        if fig:i,j,z=ls(P);o=np.argsort(z);sh[(j*SR+i)[o]]=z[o]
    sh=sh.reshape(SR,SR);X=[];Y=[];Z=[];C=[]
    for P,N,l,cor,e,fig in D:
        V=nor(c-P);N=np.where((N*V).sum(-1,keepdims=True)<0,-N,N);df=np.clip(N@L1,0,1);som=1.
        if fig:
            i,j,z=ls(P+N*.012);som=0
            for a,b in((0,0),(2,1),(-1,2),(1,-2),(-2,-1)):som=som+(sh[(j+a).clip(0,SR-1),(i+b).clip(0,SR-1)]<z+.022)/5
        rim=np.clip(N@L2,0,1)*np.clip(1.25-(N*V).sum(-1),0,1)**1.3;H=nor(L1+V);sp=np.clip((N*H).sum(-1),0,1)**28*e
        lum=l*(1.65*df**1.5*som+.075+.05*N[:,1].clip(0))+rim*(.95 if fig else .35)*(.4+.6*l)
        cc=cor*lum[:,None]+(sp*som)[:,None]*A((.9,.95,1))+np.maximum(l-1,0)[:,None]*cor
        x,y,z=proj(P,c);X.append(x);Y.append(y);Z.append(z);C.append(cc)
    # folhas e capim: tiras finas
    G=LG;x,y,z=proj(G,c);r=4
    t=np.linspace(0,17,18*r);i=np.clip(t.astype(int),0,16);w=A(t-i)[None,:,None]
    f2=lambda a:a[:,i]*(1-w)+a[:,i+1]*w
    b=(np.broadcast_to(Ll[:,None,None],x.shape)*(.55+.45*np.linspace(1,.2,18)[None,:,None]));X.append(f2(x).ravel());Y.append(f2(y).ravel());Z.append(f2(z).ravel());C.append(f2(b).ravel()[:,None]*VERDE)
    g,l=capim(q);x,y,z=proj(g,c);t=np.linspace(0,13,13*6);i=np.clip(t.astype(int),0,12);w=A(t-i)[None];f1=lambda a:a[:,i]*(1-w)+a[:,i+1]*w
    cg=f1(l).ravel()[:,None]*A((.62,.76,.86));X.append(f1(x).ravel());Y.append(f1(y).ravel());Z.append(f1(z).ravel());C.append(cg)
    # chão escuro tapa o que está atrás
    gx,gz=np.meshgrid(np.linspace(-4,4,1500),np.linspace(-3.4,2.2,260));P=A(np.stack([gx,terreno(gx,gz),gz],-1));x,y,z=proj(P,c)
    for dy in(0,1,2):X.append(x.ravel());Y.append(y.ravel()+dy);Z.append(z.ravel()+.02);C.append(np.full((x.size,3),.012,A))
    # folhas soltas e vaga-lumes
    s=(pp[:,0]+(1+(pp[:,1]*2).astype(int))*q/NQ)%1;P=np.stack([3.6-7.4*s,2.6*pp[:,2]+.35*np.sin(TAU*(s*2+pp[:,3])),-1.5+3.2*pp[:,4]],-1);an=TAU*(3*s+pp[:,5]);t=np.linspace(-1,1,13)
    for w in(-1,0,1):
        g=P[:,None]+.034*np.stack([t[None]*np.cos(an)[:,None],t[None]*np.sin(an)[:,None]+w*.22*(1-t[None]**2),0*t[None]*an[:,None]],-1);x,y,z=proj(A(g),c);X.append(x.ravel());Y.append(y.ravel());Z.append(z.ravel());C.append(np.full((x.size,3),1,A)*(AZUL*.55+PRATA*.35))
    X=np.concatenate(X);Y=np.concatenate(Y);Z=np.concatenate(Z);C=np.concatenate(C);xi=np.round(X).astype(np.int32);yi=np.round(Y).astype(np.int32)
    m=(xi>=0)&(xi<BW)&(yi>=0)&(yi<BH);ix=(yi[m]*BW+xi[m]);o=np.argsort(-Z[m],kind='stable');F=img.reshape(-1,3);F[ix[o]]=C[m][o];return img
# ---------------- letras: escolhe o caractere cujo DESENHO mais parece com aquele pedaço da cena ----------------
CH=[chr(i) for i in range(32,127)]
def fonte():
    for n in('consolab.ttf','consola.ttf','Menlo.ttc','DejaVuSansMono-Bold.ttf'):
        try:ImageFont.truetype(n,20);return n
        except OSError:pass
def atlas(w,h):
    f=ImageFont.truetype(fonte(),int(h*.98));o=[]
    for c in CH:
        i=Image.new('L',(w,h));ImageDraw.Draw(i).text((w/2,h*.50),c,255,font=f,anchor='mm');o.append(np.asarray(i,A)/255)
    return np.stack(o)
HASH=np.random.default_rng(3).random((LIN*COL,len(CH))).astype(A)
def letras(img,at):
    L=img.max(-1);s=L.reshape(LIN,SY,COL,SX).transpose(0,2,1,3).reshape(LIN*COL,-1);cor=cv2.resize(img,(COL,LIN),interpolation=cv2.INTER_AREA)
    G=np.stack([cv2.resize(a,(SX,SY),interpolation=cv2.INTER_AREA).ravel() for a in at]);mx=G.mean(1).max()
    t=np.clip(s,0,1)**.78*mx*1.45;pm=t.mean(1,keepdims=True);t=np.clip(pm+(t-pm)*1.25,0,1);e=.10*(HASH-.5)+(G*G).sum(1)-2*t@G.T+1.6*(G.mean(1)[None]-pm)**2*18
    ix=e.argmin(1);ix[pm[:,0]<.03]=0;v=cor.max(-1,keepdims=True);cor=cor/np.maximum(v,1e-4)*np.clip(v*1.15,0,1)**.42;return ix.reshape(LIN,COL),A(np.clip(cor,0,1))
def quadro(q,CP,larg,at):
    img=cena(q,CP);ix,cor=letras(img,at);h,w=at.shape[1:];M=at[ix].transpose(0,2,1,3).reshape(LIN*h,COL*w)
    C=cv2.resize(cor,(COL*w,LIN*h),interpolation=cv2.INTER_NEAREST);b=cv2.GaussianBlur(cv2.resize(img,(COL,LIN*2),interpolation=cv2.INTER_AREA),(0,0),3);b=cv2.resize(b,(COL*w,LIN*h))
    return (np.clip(C*M[...,None]*1.08+b*.10,0,1)*255).astype(np.uint8)
def dims(l):w=round(l/COL);return w,2*w
def _capa():
    import inspect,hashlib
    p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'capa_'+hashlib.md5((inspect.getsource(capa)+str(POS)).encode()).hexdigest()[:8]+'.npy')
    if not os.path.exists(p):np.save(p,capa())
    return np.load(p,mmap_mode='r')
def _um(a):q,l,s=a;w,h=dims(l);cv2.imwrite(s,quadro(q,A(_capa()[q]),l,atlas(w,h))[...,::-1])
def _trecho(a):
    n,i,j,l=a;w,h=dims(l);at=atlas(w,h);CP=_capa();s=f'_t{n:02d}.mp4'
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{COL*w}x{LIN*h}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','20','-threads','2','-pix_fmt','yuv420p',s],stdin=subprocess.PIPE)
    for q in range(i,j):p.stdin.write(quadro(q,A(CP[q]),l,at).tobytes())
    p.stdin.close();p.wait();return s
if __name__=='__main__':
    if sys.argv[1]=='quadro':
        _capa();T=[(int(q),1920,f'{sys.argv[3]}{q}.png') for q in sys.argv[2].split(',')]
        with Pool(min(6,len(T))) as p:p.map(_um,T)
    else:
        _capa();l=int(sys.argv[3]) if len(sys.argv)>3 else 3840;K=10;b=np.linspace(0,NQ,K+1).astype(int)
        with Pool(K) as p:t=p.map(_trecho,[(n,b[n],b[n+1],l) for n in range(K)])
        open('_l.txt','w').write(''.join(f"file '{x}'\n" for x in t));subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i','_l.txt','-c','copy','-movflags','+faststart',sys.argv[2]],check=True)
        for x in t+['_l.txt']:os.remove(x)
