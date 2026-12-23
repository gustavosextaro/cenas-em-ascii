"""Beco de Neon: cena original em caracteres. Corredor em perspectiva, reflexo calculado no chão molhado. Laço de 20 s."""
import sys,os,subprocess,numpy as np,cv2
from multiprocessing import Pool
import farol as F
from guardiao import sm
A=np.float32;TAU=2*np.pi;PW,PH,NQ,N=F.PW,F.PH,F.NQ,F.N;C=F.C;tx=F.tx;mix=F.mix
HZ=112.;FC=172.;H=1.65;LAR=2.9;FIM=30.;Y,X=np.mgrid[0:PH,0:PW].astype(A);DX=(X+.5-PW/2-14)/FC;DY=(HZ-Y-.5)/FC
g=np.random.default_rng(17)
ROSA,CIAN,AMB,VERD,VIOL,VERM=C(1.,.16,.52),C(.10,.85,1.),C(1.,.62,.16),C(.25,1.,.50),C(.60,.28,1.),C(1.,.22,.14)
# placas: lado, z, largura, y0, y1, cor, tipo
PL=[(1,4.6,.62,2.05,3.95,ROSA,0),(-1,6.4,.70,2.75,4.60,CIAN,1),(1,7.6,.85,1.95,2.60,AMB,2),(-1,9.6,.75,2.2,3.0,VIOL,2),(1,10.8,.70,2.9,5.2,VERD,1),(-1,13.0,.80,2.6,5.0,ROSA,0),(1,14.8,.85,2.3,3.1,CIAN,2),(-1,18.,.9,2.5,4.6,AMB,1),(1,20.,1.,2.6,5.4,VERM,0)]
def simb(s):                                               # símbolos inventados, sem língua nenhuma
    r=np.random.default_rng(s);m=np.zeros((7,7),A);m[r.integers(0,2),:]=1;m[:,3]=1
    for _ in range(3):
        a,b=r.integers(1,7),r.integers(0,3);m[a,b:7-b]=1
    if r.random()<.6:m[3:,0]=m[3:,6]=1
    return m
SI=[np.vstack([np.pad(simb(40*i+j),1) for j in range(4)]) for i in range(len(PL))];SH=[np.hstack([np.pad(simb(900+40*i+j),1) for j in range(4)]) for i in range(len(PL))]
# tempo de abertura: 10000+i entra (6 s); 20000+i sai (50 quadros); fora disso, laço normal
def abre(q,NQ):
    if q>=20000:return q-20000,6*(1-(q-19999)/50)
    if q>=10000:return NQ-180+q-10000,(q-10000)/30
    return q,99.
EN=dict(tau=99.)
LIGA=[2.15,2.75,3.05,3.55,3.3,4.25,3.8,4.55,4.75]          # segundo em que cada letreiro acorda
def acende(t0,d=.55):                                      # uma piscada só e firma
    a=(EN['tau']-t0)/d
    return 0. if a<=0 else 1. if a>=1 or EN['tau']>=6 else float(np.interp(a,[0,.12,.30,.48,.70,1],[0,.75,.70,.15,1.12,1]))
def forca(i,t):return acende(LIGA[i])*forca0(i,t)
def forca0(i,t):
    if i==5:a=(t*20)%10;return .25 if 3<a<3.35 or 3.7<a<3.95 else 1.
    return .94+.06*np.sin(TAU*t*(7+i)+i)
LZ=[(s*(LAR-w*.5),(a+b)/2,z,c,1.15*(b-a)*w+.5) for s,z,w,a,b,c,_ in PL]+[(-1.9,1.75,4.9,C(1.,.62,.28),4.2),(1.6,2.6,3.0,C(1.,.30,.62),2.4),(-1.8,3.2,8.5,C(.35,.6,1.),3.)]
def luzes(P,t):
    o=np.zeros(P[0].shape+(3,),A)
    for i,(x,y,z,c,k) in enumerate(LZ):
        d=(P[0]-x)**2+(P[1]-y)**2+(P[2]-z)**2;o+=(k*(forca(i,t) if i<len(PL) else acende((1.35,2.3,2.9)[i-len(PL)]))/(.35+d*.85))[...,None]*c
    return o
def raio(oy,dx,dy,t):
    W=TAU*t;zw=LAR/np.maximum(np.abs(dx),1e-3);lado=np.sign(dx);z=np.minimum(zw,FIM);y=oy+dy*z;px=dx*z
    # paredes: prédios de larguras e alturas diferentes
    par=zw<FIM;sg=np.floor(z/2.7);ha=lambda k:F.HSH[(np.abs(sg*7+lado*31+k*13).astype(int))%100,(np.abs(sg*17+lado*5+k*29).astype(int))%300]/3.
    alt=5.0+4.2*ha(1);u=(z/2.7)%1;tij=(np.abs(((y*7)%1)-.5)>.40)|(np.abs(((z*3.2+np.floor(y*7)*.5)%1)-.5)>.45);base=mix(C(.30,.24,.27),C(.20,.27,.31),ha(2))*(.62+.55*tx(F.R1,z*46,y*60))[...,None]*np.where(tij,.62,1.)[...,None]
    ceu=mix(np.broadcast_to(C(.24,.10,.34),px.shape+(3,)),C(.025,.03,.09),sm(.05,.5,dy));nu=tx(F.R1,dx*260+N*t,dy*420);ceu=ceu+(sm(.48,.75,nu)*.09)[...,None]*C(1.,.45,.75)
    amb=.10+.90*float(sm(1.,5.2,EN['tau']));L=luzes((px,y,z),t);col=base*(L*1.15+C(.09,.08,.16)*amb)
    # vitrines, portas de aço e janelas
    th=y<2.0;vi=th&(y>.55)&(u>.14)&(u<.86);tp=ha(3);aco=vi&(tp<.5);col=np.where(aco[...,None],(C(.34,.38,.42)*(.55+.45*(np.abs(((y*9)%1)-.5)*2))[...,None])*(L*.9+C(.04,.04,.07)),col)
    lj=vi&(tp>=.5);pr=np.mod(np.sin(np.floor(z*6.5)*12.9+np.floor(y*4.6)*78.2)*43758.5,1);it=np.where((((z*6.5)%1)<.74)&(((y*4.6)%1)<.68+.2*pr),.35+.9*pr,.30+.18*(((y*4.6)%1)>.92));col=np.where(lj[...,None],(mix(C(1.,.66,.30),C(.45,.90,1.),ha(4))*.55+mix(C(.9,.2,.4),C(.3,.9,.6),pr)*.40)*(it)[...,None]*acende(3.2),col);col=np.where((lj&((np.abs(u-.5)<.02)|(np.abs(y-1.3)<.03)))[...,None],C(.05,.05,.07),col)
    ja=(y>2.7)&(y<alt-.4)&(((y-2.7)%1.25)>.35)&(((y-2.7)%1.25)<1.0)&(((u*3)%1)>.25)&(((u*3)%1)<.78);n=np.floor((y-2.7)/1.25)*5+np.floor(u*3)*3+sg*11+lado*2;on=np.mod(np.sin(n*12.9898)*43758.55,1)
    col=np.where(ja[...,None],np.where(((on>.56)&(EN['tau']>1.6+4.0*((on*31)%1)))[...,None],mix(C(1.,.70,.36),C(.55,.80,1.),(on*7)%1)*(.40+.35*on)[...,None],C(.03,.04,.07)+L*.06),col)
    can=(np.abs(u-.05)<.022)&(y<alt);col=np.where(can[...,None],C(.40,.36,.36)*(L*.9+.03),col);ar=(y>2.25)&(y<2.62)&(u>.30)&(u<.56)&(ha(5)>.6);col=np.where(ar[...,None],C(.55,.56,.58)*(.5+.5*(np.abs(((y*16)%1)-.5)*2))[...,None]*(L*.8+.05),col)
    D=np.where(par&(y<alt),zw,99.);col=np.where((D<99)[...,None],col,ceu)
    # viaduto no fundo, com um trem que passa
    zv=24.;xv,yv=dx*zv,oy+dy*zv;v=(yv>4.3)&(yv<5.0)&(zv<D);col=np.where(v[...,None],C(.10,.09,.14)+.05*(np.abs((xv%1.5)-.75)>.6)[...,None],col);D=np.where(v,zv,D)
    pt=xv-(-34+68*((t*2+.15)%1));tr=(yv>5.0)&(yv<6.3)&(np.abs(pt)<9)&(zv<D);jt=(yv>5.45)&(yv<6.0)&(((pt)%1.1)>.22);col=np.where(tr[...,None],np.where(jt[...,None],C(1.,.88,.60),C(.22,.30,.38)),col);D=np.where(tr,zv,D)
    ceu*=1;col=np.where((D>=99)[...,None],col*amb,col);fog=1-np.exp(-np.minimum(D,40)/21.);fc=C(.27,.12,.38)+C(.05,.03,.02)*np.sin(W);fc=fc*amb;esc_=1.;col=mix(col,np.broadcast_to(fc,col.shape),np.where(D<99,fog*.85,sm(.35,.0,dy)*.6))
    def pinta(z0,m,c):
        nonlocal col,D
        m=m&(z0<D+1e-3);c=c*esc_;k=np.exp(-z0/24.) ;c=c if isinstance(c,np.ndarray) and c.ndim==3 else np.broadcast_to(c,col.shape);col=np.where(m[...,None],c*k+fc*(1-k),col);D=np.where(m,z0,D)
    # quem está na frente é pintado por último
    ob=[(p[1],'p',i) for i,p in enumerate(PL)]+[(5.3,'b',0),(zc(t),'g',0)]+[(3.4+2.6*i,'v',i) for i in range(5)]+[(5.15,'l',i) for i in range(3)]
    for z0,tpn,i in sorted(ob,key=lambda a:-a[0]):
        if z0<.45:continue
        x,yy=dx*z0,oy+dy*z0
        esc_={'p':1.,'b':.05+.95*acende(1.35),'l':.05+.95*acende(1.7+.22*i),'v':1.,'g':.25+.75*amb}[tpn]
        if tpn=='p':
            s,_,w,a,b,c,tp_=PL[i];f=forca(i,t);x1=x*s;U_=(x1-(LAR-w))/w if s>0 else 1-(x1-(LAR-w))/w;V_=(b-yy)/(b-a);m=(U_>0)&(U_<1)&(V_>0)&(V_<1);bd=.045/w
            M=SI[i] if tp_<2 else SH[i];uu=np.clip(((U_-.10)/.80)*M.shape[1],0,M.shape[1]-1).astype(int);vv=np.clip(((V_-.05)/.90)*M.shape[0],0,M.shape[0]-1).astype(int);tn=M[vv,uu]>.5
            br=(U_<bd*1.6)|(U_>1-bd*1.6)|(V_<.05/(b-a))|(V_>1-.05/(b-a))
            if tp_==1:cc=np.where(tn[...,None],C(.04,.03,.06),c*(.80*f)+.12)
            else:cc=np.where(tn[...,None],(c*.75+.38)*f*1.15,np.where(br[...,None],c*f*1.05,c*.10*f))
            pinta(z0,m,cc)
        elif tpn=='b':                                      # barraca de comida
            q=x+LAR
            pinta(z0,(q>0)&(q<1.35)&(yy>.95)&(yy<2.25),C(1.25,.78,.34)*(.95-.35*np.abs(q-.6)[...,None])*np.where((yy>1.62)&(((q*8)%1)<.55)&(((yy*4.2)%1)<.62)&(np.abs(q-.62)>.26),.45,1.)[...,None]);bo=.02*np.sin(W*6);cx=.62+.05*np.sin(W*3);q2=q-cx;to=(np.abs(q2)<.25-.10*np.clip((yy-1.30-bo)/.18,0,1)**2)&(yy>.95)&(yy<1.48+bo);pinta(z0,to,C(.16,.24,.42));pinta(z0,to&(np.abs(q2)<.12)&(yy<1.36+bo),C(.92,.90,.84));pinta(z0,q2**2/.0145+(yy-1.62-bo)**2/.020<1,C(.72,.42,.27));pinta(z0,(np.abs(q2)<.125)&(yy>1.665+bo)&(yy<1.735+bo),C(1.,.98,.94));pinta(z0,(q2**2/.0145+(yy-1.62-bo)**2/.024<1)&(yy>1.73+bo),C(.10,.06,.06));br_=.5+.5*np.sin(W*12);pinta(z0,(np.abs(q2-.24)<.035)&(yy>1.10+.10*br_)&(yy<1.36),C(.72,.42,.27))
            pinta(z0,(q>0)&(q<1.45)&(yy>.0)&(yy<1.0),C(.42,.17,.09)*(.75+.35*(((q*6)%1)>.12))[...,None]);pinta(z0,(q>0)&(q<1.52)&(yy>.98)&(yy<1.07),C(.85,.52,.26))
            for j in range(3):pinta(z0,((q-.95-.16*j)**2/.004+(yy-1.10)**2/.002<1),C(.95,.92,.86))
            fa=.05*np.sin(q*9+W*3);pn=(q>0)&(q<1.42)&(yy>1.84+fa*.4)&(yy<2.27)&(((q*3.55)%1)>.05);pinta(z0,pn,np.where(((((q*3.55)%1-.52)**2/.05+(yy-2.10)**2/.005)<1)[...,None],C(1.,.92,.80),C(.10,.22,.60)));te=(q>0)&(q<1.75-(yy-2.25)*1.6)&(yy>2.25)&(yy<2.62);pinta(z0,te,np.where((((q*4)%1)<.5)[...,None],C(.92,.24,.16),C(.95,.86,.74))*.85)
        elif tpn=='l':                                      # lanternas de papel
            xl=-LAR+.35+.50*i+.035*np.sin(W*4+i*1.4);yl=2.95-.05*abs(i-1);r=((x-xl)/.135)**2+((yy-yl)/.185)**2;pinta(z0,(np.abs(x-xl)<.012)&(yy>yl)&(yy<yl+.45),C(.1,.08,.08));pinta(z0,r<1,(C(1.25,.42,.16)*(1.15-.55*r)[...,None])*np.where(((yy*22)%1)<.25,.72,1.)[...,None])
        elif tpn=='v':                                      # fios de luz atravessando o beco
            yf=4.25+.18*i-.42*(1-(x/LAR)**2)+.02*np.sin(W*3+i);pinta(z0,(np.abs(yy-yf)<.45*z0/FC)&(np.abs(x)<LAR),C(.05,.05,.07));k=np.abs(((x*1.9+i*.3)%1)-.5)/1.9;pinta(z0,(k**2+(yy-yf+.07)**2<max(.045,.7*z0/FC)**2)&(np.abs(x)<LAR),C(1.3,.95,.55)*np.where(EN['tau']>2.5+.35*i+.10*(x+LAR),1.,.06)[...,None])
        else:                                               # pessoa de guarda-chuva
            xg=.75+.30*np.sin(W);q=x-xg;ps=W*17;bo=.022*np.abs(np.sin(ps));yb=yy-bo;Lg=luzes((np.array([[xg]],A),np.array([[1.2]],A),np.array([[z0]],A)),t)[0,0]
            for s in(-1,1):a=.13*np.sin(ps)*s;pinta(z0,(np.abs(q-s*.07)<.055)&(yb>max(0,a*.6))&(yb<.75),C(.10,.10,.15)+Lg*.05)
            co=(np.abs(q)<.17+.07*(1.35-yb))&(yb>.55)&(yb<1.40);pinta(z0,co,(C(.16,.22,.34)+Lg*.13)*(1.0-.8*np.abs(q)*2)[...,None]+.02);pinta(z0,q**2+(yb-1.55)**2<.014,C(.62,.42,.33)*.6+Lg*.08)
            gx,gy=q-.05,yb-1.62;R=.62;cu=(gx**2/R**2+gy**2/.20<1)&(gy>.05*np.cos(gx*20));ge=np.abs(((gx/R)*3.5)%1-.5)>.44;pinta(z0,(np.abs(gx)<.012)&(yb>1.1)&(yb<1.7),C(.7,.7,.7));pinta(z0,cu,(C(1.,.80,.18)*(.55+.55*np.clip(gy/.45,0,1))[...,None]*np.where(ge,.68,1.)[...,None]+Lg*.12))
    return col,D
def zc(t):return 8.6+4.0*np.cos(TAU*t)
CH=g.random((620,4))
def cena(q):
    q,EN['tau']=abre(q,NQ);ta=EN['tau'];t=q/NQ;W=TAU*t;img,D=raio(H,DX,DY,t);zf=np.where(DY<0,H/np.maximum(-DY,1e-4),999.);ch=(zf<D)&(DY<0);ys=int(HZ)
    # chão: o mesmo raio, espelhado, entortado pelas ondinhas da chuva
    dx,dy=DX[ys:],-DY[ys:];z=zf[ys:];x=dx*z;pw=sm(.40,.60,tx(F.R1,x*34+90,z*17+30));anel=0.;br=0.
    for k in range(3):
        s=3.1+k*1.3;ux,uz=x*s+k*.37,z*s*.8;ix,iz=np.floor(ux),np.floor(uz);h=np.mod(np.sin(ix*127.1+iz*311.7+k*74.7)*43758.545,1);fa=(t*(18+k*5)+h)%1;d=np.hypot(ux-ix-.5,uz-iz-.5);r=np.exp(-((d-.46*fa)/.055)**2)*(1-fa)*(d<.5)*sm(13,3,z);anel=anel+r*np.sin(h*6+k);br=br+r
    o=tx(F.R2,x*52,z*30+N*t*2)-.5;rr=A(0);
    for j,(a,b) in enumerate(((0,.30),(.10,.26),(-.09,.24),(.22,.20))):
        c,_=raio(-H,dx+o*.030*(1-.6*pw)+anel*.022,dy*(1+a*(1.3-pw))+np.abs(o)*.05*(1-pw)+anel*.03,t);rr=rr+c*b
    lj_=((np.abs(((x*1.1)%1)-.5)>.465)|(np.abs(((z*1.1+np.floor(x*1.1)*.5)%1)-.5)>.455))&(z<16);asf=C(.30,.29,.36)*(.60+.7*tx(F.R3,x*70,z*70)*np.where(lj_,.2,1.))[...,None]*(luzes((x,0*x,z),t)*.95+.02+.08*float(sm(1.,5.2,ta)));mf=np.abs(np.abs(x)-2.35)<.07;asf=np.where(mf[...,None],asf*1.9,asf);fr=np.clip(.26+.40*pw+.30*np.exp(-dy*6),0,.92)*np.where(lj_,.55,1.);k=np.exp(-z/22)[...,None];fl=asf*(1-fr[...,None]*.7)+rr*fr[...,None]*.95;fl=fl+(br*.20)[...,None]*(rr+.12);fl=fl*k+C(.27,.12,.38)*(1-k)*.8*(.10+.90*float(sm(1.,5.2,ta)))
    img[ys:]=np.where(ch[ys:][...,None],fl,img[ys:])
    # vapor da barraca e do bueiro
    def vap(x0,y0,z0,n,cor,f,R):
        for i in range(n):
            a=(i/n+t*5)%1;xx=x0+.16*np.sin(a*6+i*2.4)+.22*a;yy=y0+1.5*a;sx,sy=PW/2+14+xx/z0*FC,HZ-(yy-H)/z0*FC;s=FC/z0*(R+.32*a);img[:]=mix(img,cor,np.exp(-((X-sx)**2+(Y-sy)**2)/(s*s))*f*(1-a)*min(1,a*7)*(D>z0-.3))
    vap(-LAR+1.05,1.15,5.2,12,C(1.,.78,.55)*(.05+.95*acende(1.35)),.20,.10);vap(1.05,.02,7.2,10,C(.62,.34,.72)*(.08+.92*float(sm(2,5,ta))),.16,.16)
    if ta<6:                                               # uma onda de letras percorre o beco e desenha os contornos
        pz=np.where(ch,zf,np.minimum(D,34));fz=.8+34*float(np.clip((ta-.25)/1.7,0,1))**1.7;on_=np.exp(-((pz-fz)/(.25+.07*fz))**2)*float(sm(2.3,1.7,ta));lu=img@C(.3,.55,.15);bx=np.abs(cv2.Laplacian(A(np.log(pz)),cv2.CV_32F))+0
        yw=np.where(DY<0,0,0)+(H+DY*pz);gr=((np.abs(((yw*1.6)%1)-.5)>.42)|(np.abs(((pz*1.2)%1)-.5)>.43)).astype(A);img=img*(pz<fz)[...,None]+(on_*(.12+.75*gr+np.clip(bx*3,0,.6)))[...,None]*C(.35,.75,1.)
        img=img+(((pz<fz)*gr*.16*float(sm(3.4,1.6,ta))))[...,None]*C(.30,.40,1.)
    for a,b,e,p in CH:
        n=int(17+e*13);fa=(b+t*n)%1;Lc=5+int(10*p*p);x0,y0=a*(PW+30)-fa*14,fa*(PH+24)-12
        for j in range(Lc):
            xi,yi=int(x0+j*.10),int(y0-j)
            if 0<=xi<PW and 0<=yi<PH:img[yi,xi]=img[yi,xi]*1.12+(.03+.13*p*p)*C(.75,.80,1.)*min(1,ta*1.4+.0)
    vg=1-.30*(((X/PW-.5)*2)**2*.5+((Y/PH-.5)*2)**2*.5)**1.6;return np.clip(A(img)*1.38*vg[...,None],0,1.7)
F.cena=cena
def _q(a):F._um(a)
def _v(a):return F._tr(a)
if __name__=='__main__':
    if sys.argv[1]=='quadro':
        with Pool(6) as p:p.map(_q,[(int(q),5,f'{sys.argv[3]}{q}.png') for q in sys.argv[2].split(',')])
    else:
        K=11;b=np.linspace(0,NQ,K+1).astype(int)
        with Pool(K) as p:t=p.map(_v,[(n,b[n],b[n+1],10) for n in range(K)])
        open('_lb.txt','w').write(''.join(f"file '{x}'\n" for x in t));subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i','_lb.txt','-c','copy','-movflags','+faststart',sys.argv[2]],check=True)
        for x in t+['_lb.txt']:os.remove(x)
