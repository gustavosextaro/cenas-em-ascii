"""Templo das quatro estacoes: pagode na montanha; a cena nasce em tinta e ganha cor."""
from motor import *
NQ=600;TIPO='P';X,Y=PX,PY;R1,R2,R3=F.R1,F.R2,F.R3;N=512;r=np.random.default_rng(52);Q=5
# primavera, verao, outono, inverno
T=dict(topo=[(.42,.55,.86),(.10,.38,.78),(.36,.26,.48),(.30,.36,.52)],hor=[(1.,.80,.80),(.78,.93,.96),(1.,.66,.34),(.80,.84,.92)],luz=[(1.10,.96,.92),(1.18,1.10,.88),(1.22,.86,.56),(.90,.97,1.12)],som=[(.30,.28,.44),(.14,.27,.38),(.33,.20,.33),(.32,.40,.56)],mato=[(.36,.62,.30),(.16,.56,.22),(.76,.42,.14),(.86,.90,.97)],nev=[(1.,.90,.92),(.86,.96,.98),(1.,.80,.60),(.93,.95,1.)],folha=[(1.,.55,.70),(.22,.66,.24),(.96,.33,.08),(1.,1.,1.)],f2=[(1.,.82,.88),(.50,.84,.32),(1.,.68,.14),(.8,.9,1.)]);T={k:A(v) for k,v in T.items()}
def serra(y0,am,s,k,ru):
    x=X[:1];c=y0-am*(1-np.abs(2*tx(R1,x*k+s,x*0+s*2)-1))**1.7-am*.30*tx(R2,x*k*2.4+s,x*0+31);h=np.abs(tx(R1,X*k*2.4+s,(Y-c)*2.+X*.4)-.5)*2+.6*np.abs(tx(R2,X*k*4+s,(Y-c)*3.4)-.5)*2+.2*tx(R3,X*5,Y*5);h=blur(h,.75);gx,gy=cv2.Sobel(h,cv2.CV_32F,1,0),cv2.Sobel(h,cv2.CV_32F,0,1);return Y>c,np.round(np.clip(.46-ru*gx-.5*ru*gy,0,1)*6)/6,c,-gy
SE=[serra(112,74,10,.50,.80),serra(132,50,170,.75,.80),serra(152,34,390,1.05,.85)]
FX=274.
cy=lambda x:np.interp(x,[150,196,214,236,300,330,360,384],[232,196,166,149,147,158,176,186]);cl=cy(X)+5*(tx(R2,X*3,X*0+8)-.5);h=np.abs(tx(R1,X*2.6,Y*1.2)-.5)*2+.7*np.abs(tx(R2,X*3.4+Y*.4,Y*1.6)-.5)*2+.25*tx(R3,X*5,Y*6);h=blur(h,.7);gx,gy=cv2.Sobel(h,cv2.CV_32F,1,0),cv2.Sobel(h,cv2.CV_32F,0,1);PE=Y>cl;PL=np.round(np.clip(.44-1.35*gx-.85*gy,0,1)*6)/6
# pagode em alta resolucao: 0 nada 1 parede 2 telhado 3 janela 4 beiral 5 mastro
pg=np.zeros((PH*Q,PW*Q),np.uint8);pol=lambda P,v:cv2.fillPoly(pg,[np.int32(np.round(A(P)*Q))],v);yb=151.;pol([(FX-25,yb+1),(FX+25,yb+1),(FX+22,yb-4),(FX-22,yb-4)],4);y=yb-4
for i in range(5):
    w=16.5-2.1*i;hh=11.2-.7*i;pol([(FX-w,y),(FX+w,y),(FX+w,y-hh),(FX-w,y-hh)],1)
    for j in range(-2,3):
        x=FX+j*w*.38;pol([(x-w*.12,y-1.6),(x+w*.12,y-1.6),(x+w*.12,y-hh*.62),(x-w*.12,y-hh*.62)],3)
    ov=w+9.5-.7*i;yt=y-hh;s=np.linspace(-1,1,31);baixo=[(FX+ov*a,yt+1.4-4.2*abs(a)**3.2) for a in s];cima=[(FX+ov*a*(.97 if abs(a)>.98 else 1)*(1 if abs(a)>.75 else 1),yt-.6-4.4*abs(a)**3.2-(6.4*(1-abs(a))**.75)) for a in s[::-1]];pol(baixo+cima,2);pol(baixo+[(a,b-1.) for a,b in baixo[::-1]],4);y=yt-5.4
pol([(FX-1,y+1),(FX+1,y+1),(FX+.5,y-17),(FX-.5,y-17)],5);[pol([(FX-2.8+.3*k,y-3-2.3*k),(FX+2.8-.3*k,y-3-2.3*k),(FX+2.6-.3*k,y-4.1-2.3*k),(FX-2.6+.3*k,y-4.1-2.3*k)],5) for k in range(5)]
CAM=[cv2.resize(A(pg==k),(PW,PH),interpolation=cv2.INTER_AREA) for k in range(6)]
# arvore do primeiro plano
GA=np.zeros((PH*4,PW*4),A);PT=[]
def galho(x,y,a,L,w,n):
    for _ in range(5):a+=r.normal(0,.10)-.012*np.sin(a);x2,y2=x+np.cos(a)*L/5,y+np.sin(a)*L/5;cv2.line(GA,(int(x*4),int(y*4)),(int(x2*4),int(y2*4)),1.,max(1,int(w*4)));x,y=x2,y2;w*=.95
    if n>=3:PT.append((x,y))
    if n==7:return
    for s in(-1,1):galho(x,y,a+s*(.34+.24*r.random())+(.10 if n>1 else 0)*np.sign(np.cos(a)+.01),L*(.76+.12*r.random()),w*.66,n+1)
galho(44,222,-1.30,44,8.,0);galho(60,150,-.50,30,3.6,3);GA=cv2.resize(GA,(PW,PH),interpolation=cv2.INTER_AREA);GN=np.clip(GA-np.roll(GA,1,0),0,1)
PT=A(PT);NF=9500;k=r.integers(0,len(PT),NF);FO=np.concatenate([PT[k]+r.normal(size=(NF,2))*[5.2,3.9],r.random((NF,4))],1).astype(A);FO=FO[np.argsort(-FO[:,1])];CA=r.random((520,5));PA=r.random((300,7))
def pes(t):
    f=(t*4)%4;i=int(f);k=float(sm(.52,1.,f-i));w=np.zeros(4,A);w[i]=1-k;w[(i+1)%4]+=k;return w
def cena(t,tau):
    w=pes(t);c={n:(v*w[:,None]).sum(0) for n,v in T.items()};f=TAU*t;ne=float(w[3]);nv=float(sm(.25,.85,ne));v=Y/150;im=mix(np.broadcast_to(c['topo'],(PH,PW,3)),c['hor'],sm(.0,1.,v)).copy();sx,sy=150.,46+10*np.sin(f);d=np.hypot(X-sx,Y-sy);so=1-.75*ne;im+=(np.exp(-d/34)*.34*so)[...,None]*c['luz'];im=mix(im,np.minimum(c['luz']*1.25,1.35),sm(11.6,10.4,d)*so)
    nu=.6*tx(R1,X*.9+N*t,Y*2.8+40)+.4*tx(R2,X*1.6+N*t,Y*4);n2=.6*tx(R1,X*.9+N*t-5,Y*2.8+31)+.4*tx(R2,X*1.6+N*t-6,Y*4-8);im=mix(im,c['nev']*(.72+.36*np.round(np.clip(.5+4*(nu-n2),0,1)*5)/5)[...,None],sm(.56,.70,nu)*sm(120,60,Y)*.85)
    for i,(m,l,cr,gy_) in enumerate(SE):
        dc=Y-cr;alt=sm(46-10*i,4,dc+16*(R3[:PH,:PW]-.5));co=mix(np.broadcast_to(mix(c['mato'],C(.40,.42,.52),.45-.18*i)*.86,im.shape),C(.46,.43,.50),sm(34,8,dc)*.7);co=mix(co,C(.95,.97,1.05),np.maximum(alt*(.85 if i==0 else .25+.0*i),nv*.86));s=co*(c['som']*.95+c['luz']*(l*.86)[...,None]);s=mix(s,c['hor'],(.50,.34,.20)[i]);im=np.where(m[...,None],s,im)
        fg=np.exp(-((Y-(116,136,158)[i])/(11+2*i))**2)*sm(.30,.70,tx(R1,X*1.1+N*t*(1 if i%2 else -1),Y*2.2+i*90+12*np.sin(f)))*.86;im=mix(im,c['nev']*(.90+.08*so),fg)
    # aves ao longe
    for i in range(7):
        a=(2*t+.2)%1;x=PW+30-(PW+120)*a+9*i;y=58+6*np.sin(a*5)+4*abs(i-3);k=np.sin(f*22+i)
        for j in(-3,-2,-1,0,1,2,3):
            xi,yi=int(x+j),int(y-abs(j)*.6*k)
            if 0<=xi<PW and 0<=yi<PH:im[yi,xi]=mix(im[yi,xi],c['som']*.5,.8*(1-ne))
    # penhasco com mata e cachoeira
    dc=Y-cl;to=sm(9+7*tx(R3,X*4,X*0+20),2,dc);pat=sm(.56,.62,tx(R2,X*2.2,Y*2.6))*sm(70,10,dc)*.8;co=mix(np.broadcast_to(C(.44,.39,.42),im.shape),c['mato'],np.maximum(to,pat));co=mix(co,C(.95,.97,1.05),nv*np.maximum(to,sm(.55,.8,PL)*.75));im=np.where(PE[...,None],co*(c['som']*.95+c['luz']*(PL*.98)[...,None]),im)
    xq=222+3*np.sin(Y*.06)+2.*(tx(R2,Y*0+3,Y*2)-.5);wq=2.6+np.maximum(Y-170,0)*.035;q=sm(wq+.8,wq-.6,np.abs(X-xq))*(Y>168);im=mix(im,c['luz']*(.62+.42*tx(R3,X*9,Y*2.4-N*5*t))[...,None]*C(.86,.96,1.05),q*.93)
    ph=Y-205;sp=np.exp(-((X-xq)/13)**2-((Y-214)/9)**2)*(.6+.6*tx(R1,X*3+N*t,Y*3+N*2*t));im=mix(im,c['nev'],np.clip(sp,0,1)*.8)
    # pagode
    lz=np.clip(.92-.030*(X-FX),.42,1.15)[...,None];esc=.30+.55*float(w[2])+.65*ne
    for m,co in((CAM[1],C(.86,.24,.16)*(c['som']+c['luz']*lz*.80)),(CAM[4],C(.94,.78,.52)*(c['som']+c['luz']*lz*.6)),(CAM[2],mix(C(.17,.27,.31)*(1+.35*((X.astype(int)%2)==0))[...,None],C(.96,.98,1.05),nv*.92)*(c['som']+c['luz']*lz*.88)),(CAM[3],C(1.35,.92,.42)*esc+C(.10,.06,.05)),(CAM[5],C(.96,.70,.26)*(c['som']+c['luz']*lz*.8))):im=im*(1-m[...,None])+co*m[...,None]
    im+=(blur(A(CAM[3]),3)*.55*max(esc-.4,0))[...,None]*C(1.,.6,.25)
    # chao proximo, tronco e copa
    gr=207-9*np.exp(-((X-40)/60)**2)+5*np.sin(X*.02+1)+4*(tx(R3,X*3,X*0+50)-.5);m=Y>gr;im=np.where(m[...,None],mix(c['mato']*.75,C(.93,.95,1.05),nv*.9)*(c['som']*.8+c['luz']*(.25+.5*tx(R2,X*5,Y*7))[...,None]),im)
    for a,b,h,p,k in CA:
        x=a*PW;y=float(np.interp(x,X[0],gr[0]))+1+b*12;H=int((3+7*h)*(1-.45*nv));wv=.25*np.sin(3*f+x*.05)+.12*np.sin(7*f+p*9);co=mix(c['mato']*(.55+.6*k),C(.9,.93,1.),nv*.6)*(c['som']+c['luz']*.6)
        for j in range(H):
            xi,yi=int(x+wv*j*j/6.),int(y-j)
            if 0<=xi<PW and 0<=yi<PH:im[yi,xi]=co
        if p>.90 and nv<.5:
            xi,yi=int(x+wv*H*H/6.),int(y-H)
            if 0<=xi<PW and 0<=yi<PH:im[yi,xi]=c['f2']*(c['som']*.4+c['luz']*.8)
    im=im*(1-GA[...,None])+(C(.26,.17,.17)*(c['som']+c['luz']*(.25+.55*np.clip(tx(R3,X*7,Y*2),0,1))[...,None]))*GA[...,None];im=mix(im,C(.95,.97,1.08)*(c['som']*.4+c['luz']*.72),np.clip(GN*1.3,0,1)*nv)
    ch=float(w[0]*1.+w[1]*1.+w[2]*.86);gx_=1.7*np.sin(2*f+FO[:,1]*.03)+.8*np.sin(5*f+FO[:,0]*.09);xi=np.round(FO[:,0]+gx_).astype(int);yi=np.round(FO[:,1]+.5*np.sin(3*f+FO[:,0]*.07)).astype(int);k=(FO[:,2]<ch*sm(0,.6,ch))&(xi>=0)&(xi<PW-1)&(yi>=0)&(yi<PH-1);l=np.clip(.50+.55*FO[:,3]-.010*(FO[:,1]-90)-.004*(FO[:,0]-60),.22,1.25)[:,None];co=(c['folha']+(c['f2']-c['folha'])*FO[:,4:5]**1.4)*(c['som']*.75+c['luz']*l*.82);co=np.where(FO[:,5:6]<.30,co*.62,co)
    for ox,oy in((0,0),(1,0),(0,1)):im[yi[k]+oy,xi[k]+ox]=co[k]
    # o que cai em cada estacao: petalas, vaga-lumes/sementes, folhas, neve
    for i,(a,b,e,p,k,q,z) in enumerate(PA):
        for j,(vx,vy,n) in enumerate(((1.,150,1+int(2*e)),(.5,-60,1),(1.,190,1+int(2*e)),(.35,240,2+int(3*e)))):
            if w[j]<.05 or i>(150,46,130,300)[j]:continue
            u=(b+t*n*2)%1;x=(a*PW*1.1-30+vx*70*u*(1 if j!=3 else -.5)+9*np.sin(TAU*(2*u+p)));y=(p*.5*PH-10+vy*u) if j!=3 else -4+u*(PH+8);xi,yi=int(x)%PW,int(y);o=float(w[j])*(1. if j==3 else min(1,6*u*(1-u)*1.2))
            if 0<=yi<PH:
                co=(C(1.,.70,.80),C(1.15,1.05,.55),mix(C(1.,.30,.06),C(1.,.72,.16),float(k)),C(1.,1.,1.08))[j]*(c['luz']*.85+.1);im[yi,xi]=mix(im[yi,xi],co,o*(.55+.45*z))
                if j in(0,2) and z>.4 and xi+1<PW:im[yi,xi+1]=mix(im[yi,xi+1],co*.85,o*.8)
    if tau<6:                                              # tinta: traco, aguada e depois cor
        lu=im@C(.3,.55,.15);bl=blur(A(lu),.8);bl=A(bl);e=np.clip(np.hypot(cv2.Sobel(bl,cv2.CV_32F,1,0),cv2.Sobel(bl,cv2.CV_32F,0,1))*1.35-.10,0,1);no=.55*R1[:PH,:PW]+.45*R3[:PH,:PW]
        a1=sm(0,46,float(np.interp(tau,[.25,2.2],[-30,PW+80]))-X-60*(no-.5));fr=float(sm(.25,.6,tau)*sm(2.6,2.1,tau));pc=np.exp(-((float(np.interp(tau,[.25,2.2],[-30,PW+80]))-X-60*(no-.5))/7)**2)*fr
        dg=np.hypot(X-FX,(Y-120)*1.2);a2=sm(0,.20,float(np.interp(tau,[1.7,3.7],[0,1.5]))-dg/300-.55*(no-.3));dt=np.hypot(X-70,Y-105);a3=sm(0,.16,float(np.interp(tau,[3.1,5.4],[0,1.75]))-dt/330-.55*(no-.3))
        cz=(lu**1.15*.86)[...,None]*C(.96,.95,.92);tr=(e*1.05)[...,None]*C(.95,.93,.88);im=mix(mix(tr*a1[...,None]+(pc*(.10+.9*e))[...,None]*C(1.,.97,.9),cz,a2),im,a3)
    return im
