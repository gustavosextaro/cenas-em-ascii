"""Ilha flutuante: cerejeira, portal, lanterna e cachoeira girando diante da lua."""
from motor import *
NQ=480;TIPO='T';BRILHO=.35;r=np.random.default_rng(21);NV=ruido(512,512,6,71,3);NR=ruido(512,512,6,72,6)
def amostra(g,n,m):
    g=A(g);N=np.cross(np.gradient(g,axis=0),np.gradient(g,axis=1));N=nor(cv2.GaussianBlur(A(N),(0,0),.8));return cv2.resize(g,(m,n)).reshape(-1,3),nor(cv2.resize(A(N),(m,n))).reshape(-1,3)
borda=lambda th:1.62*(1+.10*np.sin(3*th+1)+.07*np.sin(5*th+2)+.035*np.sin(11*th))
topo=lambda x,z:.10*np.sin(x*2.1+.5)*np.cos(z*1.9)+.20*np.exp(-((x+.25)**2+(z+.1)**2)/.35)-.10*(np.hypot(x,z)/1.6)**4
B=[]                                                       # (pontos, normal, cor, luz, nascimento, emissao, tamanho)
def poe(p,n,c,l=1.,b=0.,em=0.,tam=1):m=len(p);f=lambda a:np.broadcast_to(A(a),(m,)).copy();B.append((A(p),A(n),np.broadcast_to(A(c),(m,3)).copy(),f(l),f(b),f(em),tam))
k,th=np.meshgrid(np.linspace(0,1,150),np.linspace(0,TAU,420),indexing='ij')
x,z=k*borda(th)*np.cos(th),k*borda(th)*np.sin(th);p,n=amostra(np.stack([x,topo(x,z),z],-1),430,1500);v=campo(NR,p[:,None,0]*150,p[:,None,2]*150)[:,0];cam_=np.exp(-((p[:,0]-.55-.35*np.sin(p[:,2]*2.2))/.10)**2)*(p[:,2]>.1)
mv=lambda a,b,k:A(a+(b-a)*k)
poe(p,n*np.sign(n[:,1:2]),mv(cor(v,[.3,.5,.7],[(.08,.24,.17),(.17,.40,.21),(.40,.52,.27)]),C(.82,.70,.52),cam_[:,None]>.45),.55+.6*v,1.0+.55*np.hypot(p[:,0],p[:,2]))
q=campo(NR,th*512/TAU,k*150);q2=campo(NR,th*1024/TAU+77,k*300);R_=borda(th)*(1-k)**.62*(1+.42*(q-.5)*np.minimum(1,k*5)+.16*(q2-.5)*np.minimum(1,k*5));y=topo(borda(th)*np.cos(th),borda(th)*np.sin(th))-1.75*k**.85*(1+.30*(campo(NR,th*512/TAU,k*0+200)-.5));p,n=amostra(np.stack([R_*np.cos(th),y,R_*np.sin(th)],-1),620,1500)
kk=np.clip(-p[:,1]/1.75,0,1);fa=.5+.5*np.sin(p[:,1]*26+6*campo(NR,p[:,None,0]*60,p[:,None,2]*60)[:,0]);poe(p,n,mv(cor(kk,[0,.12,.5,1],[(.30,.44,.20),(.56,.40,.30),(.40,.32,.40),(.26,.26,.46)]),C(.72,.56,.46),(fa>.8)[:,None]*.5),.55+.45*fa,.45+1.1*(1-kk))
def galho(p,d,L,R1,nv,b):
    c=[p]
    for i in range(3):d=nor(d+r.normal(0,.16,3)+np.array([0,.10-.05*nv,0]));c.append(c[-1]+d*L/3)
    m=max(24,int(L*260));w=max(14,int(R1*TAU*260));g=tubo(c,[R1,R1*.86,R1*.72,R1*.62],[R1,R1*.86,R1*.72,R1*.62],max(8,m//3),18,(1,.01,.02),lambda k,h:.14*np.sin(h*5+k*9));q_,n_=amostra(g,m,w);poe(q_,n_,(.46,.27,.24),.75+.35*np.sin(np.arange(len(q_))*TAU/w*5),b)
    if nv>=5:PT.append((c[-1],b+.3));return
    if nv>=3:PT.append((c[2],b+.45))
    nf=3 if nv in(0,2) else 2;a0=r.random()*TAU
    for j in range(nf):
        a=a0+TAU*j/nf+r.normal(0,.3);e=nor(np.cross(d,[.3,.9,.2]));f=np.cross(d,e);ab=(.62,.75,.70,.65,.6)[nv];galho(c[-1],nor(d+(e*np.cos(a)+f*np.sin(a))*ab),L*(.80+.1*r.random()),R1*.60,nv+1,b+.30)
PT=[];galho(np.array([-.25,.18,-.10]),np.array([.12,1.,.05]),.52,.115,0,1.9)
for c,b in PT:
    m=430;d=nor(r.normal(size=(m,3)));ra=(.13+.09*r.random())*(.55+.45*r.random((m,1))**.4);p=c+d*ra*[1.25,.8,1.25];n=nor(d+.8*nor(c-np.array([-.1,1.2,0]))+[0,.3,0]);tom=r.random((m,1))*.7+.3*r.random();poe(p,n,mv(C(1.,.34,.56),C(1.,.84,.90),A(tom)),.62+.5*r.random(m),min(b+.35,4.0)+.6*r.random(m),.10,3)
def bloco(cs,R1,c,b,l=1.):q_,n_=amostra(tubo(cs,[R1]*2,[R1]*2,30,20,(1,.01,.02)),max(20,int(np.linalg.norm(A(cs[-1])-A(cs[0]))*260)),max(16,int(R1*1700)));poe(q_,n_,c,l,b)
tx0,tz0=.62,.72;y0=topo(tx0,tz0)
for s in(-1,1):bloco([(tx0+s*.21,y0-.03,tz0),(tx0+s*.19,y0+.56,tz0)],.024,(.95,.16,.10),2.6)
bloco([(tx0-.33,y0+.57,tz0),(tx0+.33,y0+.57,tz0)],.028,(.95,.16,.10),2.9);bloco([(tx0-.35,y0+.62,tz0),(tx0+.35,y0+.62,tz0)],.018,(.12,.10,.14),2.95);bloco([(tx0-.24,y0+.46,tz0),(tx0+.24,y0+.46,tz0)],.016,(.95,.16,.10),2.8)
LAN=[(.98,.30),(.18,1.02),(-1.05,.45)]
for lx,lz in LAN:
    ly=topo(lx,lz);bloco([(lx,ly-.02,lz),(lx,ly+.13,lz)],.020,(.55,.55,.60),2.6);p,n=amostra(bola((lx,ly+.17,lz),(.042,.038,.042),14,20),30,46);poe(p,n,(1.,.72,.30),1.,3.3,1.3);p,n=amostra(tubo([(lx,ly+.20,lz),(lx,ly+.25,lz)],[.075,.012],[.075,.012],10,18,(1,.01,.02)),24,80);poe(p,n,(.50,.50,.56),1.,2.8)
for i in range(7):                                         # pedras soltas ao redor
    a=TAU*i/7+.4;d=2.15+.45*r.random();s=.09+.13*r.random();c=(d*np.cos(a),-.55-1.0*r.random(),d*np.sin(a));fs=r.random(4)*6;p,n=amostra(bola(c,(s,s*.85,s),30,40,lambda u,v,f=fs:.16*np.sin(u*3+f[0])*np.sin(v*2+f[1])+.08*np.sin(u*7+f[2])*np.sin(v*5+f[3])),70,110);poe(p,n,mv(C(.50,.42,.44),C(.28,.50,.26),(n[:,1]>.55)[:,None]*1.),.9,.5+.12*i)
P_,N_,C_,L_,B_,E_=(np.concatenate([b[i] for b in B if b[6]==1]) for i in range(6));Q=[np.concatenate([b[i] for b in B if b[6]>1]) for i in range(6)]
ar=np.sqrt(r.random(2600))*1.0;an=r.random(2600)*TAU;gx,gz=ar*borda(an)*.98*np.cos(an),ar*borda(an)*.98*np.sin(an);CP=np.stack([gx,topo(gx,gz),gz],-1);CA=r.random((2600,3))
PT_=r.random((230,6));ES=r.random((420,4))
def cena(t,tau):
    f=TAU*t;nv=float(sm(.2,3.,tau));fu=mix(C(.020,.022,.075),C(.13,.055,.17),sm(0,1,GY/BH))*nv
    for a,b,e,p in ES:fu[int(b*BH),int(a*BW)]+=(.15+.9*e**3)*(.6+.4*np.sin(TAU*p+(1+int(3*p))*f))*nv
    mx,my,mr=BW*.60,BH*.36,150.;d=np.hypot(GX-mx,GY-my);lu=(.70+.34*campo(NV,(GX-mx)*.9+100,(GY-my)*.9+60));fu=fu+(np.exp(-np.maximum(d-mr,0)/90)*.26*nv)[...,None]*C(.95,.70,.85);fu=np.where((d<mr)[...,None],(lu*np.clip(1.05-.35*(d/mr)**4,0,1)*float(sm(.6,3.2,tau)))[...,None]*C(1.,.86,.80)*.80,fu)
    nu=campo(NV,GX*.55+512*t+30*campo(NR,GX*.4,GY*.8),GY*1.7);nb=sm(.46,.76,nu)*(np.exp(-((GY/BH-.93)/.16)**2)+.35*np.exp(-((GY/BH-.42)/.10)**2));fu=mix(fu,C(.42,.26,.46)*nv,nb*.62)
    a=f;yb=.05*np.sin(2*f);cy,sy=np.cos(-a),np.sin(-a);cam=(7.0*np.sin(a),1.55-yb,7.0*np.cos(a));alvo=(0,.30-yb,0);L=rot(a)@A([-.55,.70,.55]);L2=rot(a)@A([.45,.35,-.75])
    T=Tela(cam,alvo,3.25,tau,fu,L1=L,L2=L2,cL2=(1.,.70,.85),amb=.20,esp=1.5,vento=(0,-.5,0),fogo=(.9,.55,.75))
    T.nuvem(P_,N_,C_,L_,.05,E_,B_);p=Q[0]+.014*np.stack([np.sin(3*f+Q[0][:,1]*5),np.cos(4*f+Q[0][:,0]*5),np.sin(2*f+Q[0][:,2]*4)],-1);T.nuvem(p,Q[1],Q[2],Q[3],0.,Q[5],Q[4],tam=3)
    s=np.linspace(0,1,6)[None];h=(.05+.075*CA[:,0])[:,None]*float(sm(1.8,3.4,tau));v=.35*np.sin(3*f+CP[:,0]*3)+.12*np.sin(7*f+CA[:,1]*6);T.fio(CP[:,None]+np.stack([v[:,None]*h*s**2,h*s,0*s*h],-1),cor(CA[:,2],[0,.92,.93,1],[(.16,.40,.20),(.40,.60,.30),(1.,.8,.9),(1.,.95,.7)])[:,None],.35+.65*s,1.7 if tau<6 else 0)
    w=np.linspace(-1,1,60)[:,None];th0=2.35+.10*w;s=np.linspace(0,1,60)[None];ro=borda(th0)*(1.0+.10*s**.5);y=-.05-2.6*s**1.5;l=(.22+1.0*(.5+.5*np.sin(s**.7*34-16*f+9*np.sin(w*31)))**3)*(.55+.45*np.sin(w*47)**2);T.fio(np.stack([ro*np.cos(th0),y+0*w,ro*np.sin(th0)],-1),(.62,.86,1.),l*(1-s)**.7,2.6+1.3*s,passo=.9,tam=2)
    i=PT_;a_=(i[:,1]+t*(1+np.floor(2*i[:,2])))%1;p=np.stack([-.2+(i[:,0]-.5)*1.9+.9*a_+.12*np.sin(TAU*(2*a_+i[:,3])),1.75-3.1*a_+.5*(i[:,5]-.5),(i[:,4]-.5)*1.9+.12*np.cos(TAU*(2*a_+i[:,5]))],-1);T.ponto(p,(1.,.62,.76),1.*np.minimum(1,8*a_*(1-a_)),4. if tau<6 else 0,soma=False,tam=3)
    for lx,lz in LAN:
        x,y,d=T.proj(A([lx,topo(lx,lz)+.17,lz]));HL.append((x,y))
    im=T.fim()
    while HL:x,y=HL.pop();im=im+(halo(x,y,26)*.30*float(sm(3.4,4.4,tau)))[...,None]*C(1.,.62,.25)
    return im
HL=[]
