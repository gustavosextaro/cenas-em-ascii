"""Ronin: silhueta sob a lua vermelha; um golpe de espada abre a cena."""
from motor import *
NQ=360;TIPO='P';X,Y=PX,PY;R1,R2,R3=F.R1,F.R2,F.R3;r=np.random.default_rng(17);Q=6;MX,MY,MR=206.,88.,64.
PE=r.random((120,7));CA=r.random((1500,5));PX_,PY_=204.,171.
colina=lambda x:173+.0009*(x-205)**2-5*np.exp(-((x-205)/46)**2)+2.2*np.sin(x*.045)+1.2*np.sin(x*.11+1)
SR=[]
for y0,am,s,k in((150,26,25,.7),(160,20,140,1.),(169,13,300,1.4)):c=y0-am*tx(R1,X[:1]*k+s,X[:1]*0+s)-am*.4*tx(R2,X[:1]*k*2.4+s,X[:1]*0+7);SR.append(c)
def pol(m,P,v=1.):cv2.fillPoly(m,[np.int32(np.round(A(P)*Q))],v)
def pagode(m,x,y,s):
    for i in range(5):
        w=(9-1.25*i)*s;yy=y-i*6.6*s;pol(m,[(x-w*.55,yy),(x+w*.55,yy),(x+w*.55,yy-5*s),(x-w*.55,yy-5*s)]);pol(m,[(x-w*1.25,yy-3.6*s),(x-w*.9,yy-4.6*s),(x-w*.45,yy-7*s),(x+w*.45,yy-7*s),(x+w*.9,yy-4.6*s),(x+w*1.25,yy-3.6*s),(x+w*.8,yy-3.9*s),(x-w*.8,yy-3.9*s)])
    pol(m,[(x-.5*s,y-33*s),(x+.5*s,y-33*s),(x,y-45*s)])
PG=np.zeros((PH*Q,PW*Q),A);pagode(PG,92,150,1.15);pagode(PG,318,156,.85);PG=cv2.resize(PG,(PW,PH),interpolation=cv2.INTER_AREA)
def pano(P0,d0,L,w0,w1,ph,f,amp,n=26):                     # tira de tecido ao vento
    s=np.linspace(0,1,n);an=d0+amp*(.25+s)*np.sin(5.2*s-3*f+ph)*.55+.18*np.sin(9*s-5*f+ph*2)*s;c=np.cumsum(np.stack([np.cos(an),np.sin(an)],-1)*L/n,0)+P0;nn=np.stack([-np.sin(an),np.cos(an)],-1);w=(w0+(w1-w0)*s)[:,None]/2;return np.vstack([c-nn*w,(c+nn*w)[::-1]])
def guerreiro(f):
    m=np.zeros((PH*Q,PW*Q),A);v=np.zeros_like(m);x,y=PX_,PY_;b=.35*np.sin(2*f);p=lambda L:[(x+a,y+c+(b if c<-24 else 0)) for a,c in L]
    ve=.75+.25*np.sin(f)
    pol(m,pano((x-3,y-47+b),np.pi-.28*ve-.02,46,13,30,0.,f,.55))            # capa
    pol(m,pano((x-4,y-34+b),np.pi-.75,30,14,18,1.2,f,.40))
    pol(m,p([(-7,-31),(7,-31),(11,-14),(14,0),(4,0),(1,-13),(-3,-12),(-7,0),(-17,0),(-12,-15)]))   # hakama
    pol(m,p([(-10,-49),(-4,-52),(5,-52),(10,-48),(9,-38),(7,-29),(-7,-29),(-8,-38)]))              # tronco
    pol(m,p([(7,-49),(11,-47),(14,-39),(11,-31),(8,-30),(9,-38)]));pol(m,p([(-9,-49),(-13,-45),(-14,-36),(-6,-31),(-4,-34),(-9,-38)]))
    pol(m,p([(-2.4,-57),(3.2,-57),(3,-51),(-2.4,-51)]));pol(m,p([(-14.5,-55.5),(-8,-59),(0,-65),(1.4,-65),(9,-59),(15.5,-55),(8,-54.3),(-7,-54.6)]))   # chapeu
    pol(m,p([(13,-32.5),(12,-34.6),(-31,-19.5),(-33,-17),(-30,-17.3)]));pol(m,p([(12,-35),(13.3,-31),(14.7,-31.6),(13.4,-35.4)]));pol(m,p([(13.6,-34.6),(14.3,-32.6),(25,-37),(24.4,-38.6)]))  # espada
    pol(m,p([(-19,-1),(-7,-1),(-6,1.5),(-19,1.5)]));pol(m,p([(4,-1),(17,-1),(18,1.5),(4,1.5)]))
    pol(v,pano((x-2,y-51+b),np.pi-.35*ve,34,3.4,2.2,.6,f,.75));pol(v,pano((x-2,y-51+b),np.pi-.62*ve,27,3,1.8,2.1,f,.8));pol(v,p([(-7.4,-33.5),(7.4,-33.5),(7.2,-30.5),(-7.2,-30.5)]))
    q=lambda a:cv2.resize(a,(PW,PH),interpolation=cv2.INTER_AREA);return q(m),q(v)
def cena(t,tau):
    f=TAU*t;N=512;v=Y/170;im=mix(np.broadcast_to(C(.055,.008,.030),(PH,PW,3)),C(.34,.035,.045),sm(0,.6,v));im=mix(im,C(.95,.30,.10),sm(.45,1.05,v)*.85);d=np.hypot(X-MX,Y-MY)
    cr=tx(R1,X*2.2+30,Y*2.2+60)*.6+tx(R2,X*3+9,Y*3)*.4;lu=C(1.,.40,.20)*(.80+.55*np.round(cr*6)[...,None]/6)*np.clip(1.10-.30*((Y-MY)/MR)-.20*(d/MR)**3,.3,1.4)[...,None];im+=(np.exp(-np.maximum(d-MR,0)/26)*.42+np.exp(-np.maximum(d-MR,0)/90)*.14)[...,None]*C(1.,.28,.12);im=mix(im,lu,sm(MR+.8,MR-.8,d))
    nu=.6*tx(R1,X*.8+N*t,Y*3.6+20)+.4*tx(R2,X*1.3+N*t,Y*5);nl=np.clip(.45+3.5*(nu-np.roll(nu,3,0)),0,1);fx=sm(.52,.68,nu)*(.30+.70*np.exp(-((Y-118)/34)**2));im=mix(im,mix(np.broadcast_to(C(.16,.02,.05),im.shape),C(1.,.42,.22),np.round(nl*5)/5),fx*.80)
    for i,c in enumerate(SR):
        co=(C(.42,.085,.07),C(.24,.040,.050),C(.12,.018,.034))[i]
        if i==1:im=mix(im,C(.20,.030,.045),PG)
        im=np.where((Y>c)[...,None],co*(1+.25*sm(6,0,Y-c))[...,None],im);im=mix(im,C(.85,.24,.12),np.exp(-((Y-c-16+3*i)/9)**2)*(.50-.10*i)*(.6+.8*tx(R1,X*1.2+N*t*(1 if i%2 else -1),Y*3+i*60)))
    for i in range(11):                                    # bando de corvos
        a=(t+.13)%1;x=-60+(PW+140)*a-13*(i%6)-5*(i//6);y=46-9*np.sin(a*3+i*.2)+5*(i%3)+7*(i//6);k=np.sin(f*14+i*1.7)
        for j in range(-4,5):
            xi,yi=int(x+j),int(y-abs(j)*.6*k+(abs(j)>2)*k)
            if 0<=xi<PW and 0<=yi<PH:im[yi,xi]=C(.05,.005,.02)
    m,ve=guerreiro(f);luz=np.clip(m-np.roll(np.roll(m,1,0),1,1)*1.,0,1)+np.clip(m-np.roll(m,-1,1),0,1)*.8;im=mix(im,C(.018,.006,.018),m);im=im+(luz*.55)[...,None]*C(1.,.42,.20);im=mix(im,C(.95,.10,.08),ve)
    c=colina(X);im=np.where((Y>c)[...,None],C(.055,.010,.022)+(np.exp(-(Y-c)/3.)*.10)[...,None]*C(1.,.3,.15),im);g=np.zeros((PH*2,PW*2,3),A);ma=np.zeros((PH*2,PW*2),A)
    o=np.argsort(CA[:,1])
    for i in o:                                            # capim em camadas, ondas de vento
        a,b,h,p,k=CA[i];x=a*(PW+20)-10;y=colina(x)+1+b*44;H=(6+9*h)*(1+.9*b);w=-(.50+.42*np.sin(3*f+x*.030+b*2)+.16*np.sin(8*f+p*TAU))*H*.75;s=np.linspace(0,1,6);P=np.stack([x+w*s**1.8,y-H*s*(1-.10*s)],-1);li=(.05+.85*max(0,1-b*1.6)*k**2)*np.exp(-((x-205)/120)**2)+.03;co=C(.05,.010,.022)*(1.2-b)+C(1.,.34,.16)*li;Pi=np.int32(np.round(P*2*8));cv2.polylines(g,[Pi],False,tuple(map(float,co)),1,cv2.LINE_8,3);cv2.polylines(ma,[Pi],False,1.,1,cv2.LINE_8,3)
    ma=cv2.resize(ma,(PW,PH),interpolation=cv2.INTER_AREA);g=cv2.resize(g,(PW,PH),interpolation=cv2.INTER_AREA);im=im*(1-ma[...,None])+g
    for a,b,e,p,k,q,z in PE:                               # petalas
        u=(a+t*(2+int(2*e)))%1;x=PW+12-u*(PW+24);y=b*PH*1.05-14+26*u+7*np.sin(TAU*(p+2*u))+3*np.sin(TAU*(3*u+q));xi,yi=int(x),int(y);l=.5+.5*np.sin(TAU*(4*u+q))
        for ox,oy in(((0,0),(1,0),(0,1)) if z>.6 else ((0,0),) if z<.3 else ((0,0),(1,0))):
            if 0<=xi+ox<PW and 0<=yi+oy<PH:im[yi+oy,xi+ox]=mix(im[yi+oy,xi+ox],C(1.,.50,.48)*(.55+.55*l),.92)
    if tau<6:                                              # o golpe: um risco de luz corta o preto e as metades se abrem
        nx,ny=np.sin(-.42),-np.cos(-.42);dd=(X-192)*nx+(Y-108)*ny;al=(X-192)*np.cos(-.42)+(Y-108)*np.sin(-.42);ri=float(sm(.45,.68,tau))*520-260;ab=170*float(sm(1.25,2.7,tau))**1.5;bw=(im@C(.45,.40,.15))[...,None]*C(1.,.93,.90)*1.05;onda=float((tau-2.0)*95);cl=sm(0,26,onda-np.hypot(X-MX,Y-MY)+10*(R3[:PH,:PW]-.5))
        im=mix(bw,im,cl);des=float(np.interp(tau,[1.25,2.7],[10,0]));sf=np.where(dd>0,des,-des);im=cv2.remap(im,A(X+sf),A(Y),1,borderMode=cv2.BORDER_REPLICATE)*(np.abs(dd)<ab)[...,None];fio=np.exp(-(np.abs(np.abs(dd)-ab)/(.7+.5*(ab>0)))**1.5)*(al<ri)*np.clip(1-((al)/250)**4,0,1);im+=(fio*float(sm(2.9,2.2,tau))*1.5*(tau>.45))[...,None]*C(1.,.95,.92);im+=(np.exp(-np.hypot(al-ri,dd)/5)*1.5*(.45<tau<.70))[...,None]
    vg=1-.38*(((X/PW-.5)*2)**2*.5+((Y/PH-.5)*2)**2*.6)**1.5;return im*vg[...,None]
