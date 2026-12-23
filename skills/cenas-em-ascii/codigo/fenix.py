"""Fenix: renasce das cinzas, bate as asas e as penas viram brasa."""
from motor import *
NQ=300;TIPO='T';BRILHO=.42;r=np.random.default_rng(5);NV=ruido(512,512,6,41,3)
FX_=[0,.28,.62,1];FC=[(1.,.92,.62),(1.,.62,.13),(1.,.27,.05),(.66,.04,.12)];NF=40;J=11;n=24;S_=np.linspace(0,1,n).astype(A);W_=np.linspace(-1,1,J).astype(A)
BR=r.random((620,6)).astype(A)
def penas(base,an,L,larg,on,z,mult=1.,dc=0.,b=0.):         # base (m,3), an (m,), L (m,)
    a=an[:,None]+on;d=np.stack([np.cos(a),np.sin(a)],-1);c=np.cumsum(d,1)*(L/n)[:,None,None];pe=np.stack([-d[...,1],d[...,0]],-1);w=(larg[:,None]*sen(np.pi*np.clip(S_*.93+.07,0,1))**.65)
    P=np.zeros((len(an),J,n,3),A);P[...,:2]=c[:,None]+pe[:,None]*(w[:,None]*W_[None,:,None])[...,None];P[...,2]=z-.05*(W_[None,:,None]**2)+.012*(np.arange(len(an))%2)[:,None,None];P+=base[:,None,None]
    l=(.32+.85*(1-np.abs(W_))[:,None]**1.3+.22*np.sin(S_[None]*34+np.abs(W_)[:,None]*7))*mult;return P,cor(np.clip(S_+dc,0,1),FX_,FC),l
def cena(t,tau):
    f=TAU*t;ph=3*f;ab=float(sm(1.7,4.5,tau));bob=.10*np.sin(ph+2.4);u=campo(NV,GX*.8,GY*.8+512*2*t+20*campo(NV,GX*.5+90,GY*.4+512*t))
    fu=(np.exp(-(((GX-BW/2)/520)**2+((GY-BH*.55)/330)**2))*sm(.40,.80,u)*.22*float(sm(1.,4.5,tau)))[...,None]*C(1.,.20,.05)
    T=Tela((.55*np.sin(f),.10,6.9),(0,-.12,0),3.3,tau,fu,L1=(-.3,.6,.8),cL2=(1.,.45,.15),amb=.35,esp=.8,vento=(0,-1.1,0),fogo=(1.,.60,.18))
    for s in(-1,1):
        a=[(.38+.50*np.sin(ph)),(.12+.56*np.sin(ph-.55)),(-.12+.62*np.sin(ph-1.1))];a=[ab*x-(1-ab)*(1.35-.05*k) for k,x in enumerate(a)];p=[np.array([.13,.20+bob,0.])]
        for x,L in zip(a,(.58,.68,.66)):p.append(p[-1]+L*np.array([np.cos(x),np.sin(x),0]))
        p=np.array(p);p[:,2]=[0,.10,.05,-.12];osso=interp(p,200);m=A([s,1,1])
        for k,(fl,z,mu,dc) in enumerate(((1.,-.05,.85,.10),(.62,.03,1.,.0),(.33,.10,1.12,-.12))):
            nf=NF if k<2 else 30;b=np.linspace(.02,1,nf).astype(A);base=osso[(b*199).astype(int)];an=-1.50+(a[2]+1.50)*b**1.6;L=fl*(.72+.50*sen(np.pi*b*.80)+.12*b);on=-.30*S_[None]*(1-b[:,None])+.22*np.sin(ph-1.7-1.6*S_[None])*S_[None]
            P,c,l=penas(base,an,L,.052*(1+.35*(k==1)+.2*(k==2))*np.ones(nf,A),on,z,mu,dc);na=1.9+1.5*b[:,None,None]+.75*S_[None,None]
            l=l*(1+.16*np.sin(ph*2+b*17))[:,None,None];T.fio((P*m).reshape(-1,n,3),np.broadcast_to(c,P.shape).reshape(-1,n,3),l.reshape(-1,n),np.broadcast_to(na,l.shape).reshape(-1,n),passo=1.)
        # linguas de fogo que se soltam da borda da asa
        b=np.linspace(.05,1,60);o=osso[(b*199).astype(int)];q=np.linspace(0,1,14);P=o[:,None]+np.stack([.10*np.sin(7*q[None]-4*ph+b[:,None]*30)*q[None],(.12+.16*np.abs(np.sin(b*23+ph)))[:,None]*q[None],0*q[None]*b[:,None]+.12],-1);T.fio(P*m,cor(q,[0,1],[(1.,.8,.35),(1.,.2,.03)]),(1.0*(1-q))[None],2.2+1.6*b[:,None],soma=True)
    # cauda: plumas longas com olho na ponta
    m=13;b=np.linspace(-1,1,m).astype(A);an=-np.pi/2+b*.62;L=1.72-.62*np.abs(b)**1.3;on=.34*np.sin(4.2*S_[None]-ph+b[:,None]*2.2)*S_[None]-b[:,None]*.35*S_[None];base=np.stack([b*.09,np.full(m,-.34+bob),np.full(m,-.05)],-1)
    P,c,l=penas(base,an,L,.055*np.ones(m,A),on,-.02,.95,.02);T.fio(P.reshape(-1,n,3),np.broadcast_to(c,P.shape).reshape(-1,n,3),np.broadcast_to(l,P.shape[:3]).reshape(-1,n),np.broadcast_to(2.1+1.9*S_,P.shape[:3]).reshape(-1,n),passo=1.)
    pt=P[:,J//2,-3];th=np.linspace(0,TAU,40)
    for R_,c_,l_ in((.085,(1.,.62,.13),1.),(.060,(1.,.25,.05),.9),(.035,(.25,.85,1.),1.5),(.015,(.8,1.,1.),1.6)):
        for e in(1.,.85):T.fio(pt[:,None]+np.stack([R_*e*np.cos(th),1.35*R_*e*np.sin(th),0*th+.06],-1)[None],c_,l_,4.1)
    # corpo, pescoco, cabeca de perfil
    g=.05*np.sin(ph*1.+1);esc=lambda k,h:.05*np.abs(np.sin(k*42))*np.abs(np.sin(h*7+3*np.floor(k*13)))
    B=[(0,-.50+bob,-.03),(0,-.18+bob,.05),(0,.16+bob,.10),(g*.4,.44+bob,.10),(g+.02,.66+bob,.13),(g+.05,.80+bob,.16)];k=np.linspace(0,1,110)[:,None];h=np.linspace(0,TAU,70)[None]
    T.sup(tubo(B,[.05,.17,.215,.13,.085,.08],[.05,.15,.19,.12,.085,.08],110,70,disp=esc),cor(1-k*np.ones_like(h),[0,.5,1],[(1.,.9,.6),(1.,.6,.14),(1.,.3,.06)]),.30+.75*np.abs(np.sin(k*42))*(.6+.4*np.abs(np.sin(h*7+3*np.floor(k*13)))),em=.10,b=1.5+.5*k,dz=.06)
    cb=A([g+.07,.86+bob,.17]);T.sup(bola(cb,(.105,.090,.09),24,34),(1.,.78,.32),1.,em=.32,b=1.95,dz=.08);T.sup(tubo([cb+A([.08,.0,.02]),cb+A([.17,-.01,.03]),cb+A([.235,-.075,.03])],[.050,.034,.004],[.045,.03,.004],22,20),(1.,.95,.75),1.,em=.5,b=2.1,dz=.09)
    e=cb+A([.035,.022,.10]);T.sup(bola(e,(.022,.019,.012),10,14),(.55,.95,1.),1.,em=1.5+2*np.exp(-max(tau-4.7,0)/.4)*(tau<6),b=4.6 if tau<6 else 0,dz=.2)
    q=np.linspace(0,1,24)
    for i in range(7):
        a=2.55-.26*i;w=.10*np.sin(5*q-ph*1.+i*.5)*q;L=.42-.03*abs(i-2);P=cb+np.stack([np.cos(a-.5*q)*L*q+w*.6,.05+np.sin(a-.5*q)*L*q+w*.4,0*q],-1)
        for o in(0,.012):T.fio(P+A([o,o,0]),cor(q,[0,1],[(1.,.85,.4),(1.,.25,.05)]),1.15,2.3+.5*q)
        T.sup(bola(P[-1],(.022,.028,.01),8,12),(1.,.7,.25),1.,em=.7,b=3.)
    # brasas
    a=(BR[:,1]+np.floor(1+BR[:,2]*2)*2*t)%1;x=(BR[:,0]-.5)*6.4+.35*np.sin(TAU*(a+BR[:,3])*1.);y=-1.9+3.9*a**.85;T.ponto(np.stack([x,y,(BR[:,4]-.5)*2.2],-1),(1.,.45,.10),(1.2*sen(np.pi*a)**.7*(.3+.9*BR[:,5]))*float(sm(.4,3.5,tau)),tam=2)
    if tau<6:                                              # monte de cinzas e coluna que sobe girando
        i=np.arange(5200)%65536;x=DIR[i,0]*.95;h=(1-np.abs(x))*.24*ALE[i];T.tau=99;fr=float(sm(.1,.8,tau)*sm(4.4,2.4,tau));T.ponto(np.stack([x,-1.78+h,DIR[i,2]*.4],-1),(1.,.34,.08),(.15+.95*ALE[i]**3*(.6+.4*np.sin(tau*5+ALE[i[::-1]]*TAU)))*fr,tam=2)
        i=np.arange(1500);s=np.clip((tau-.7-1.3*ALE[i])/.95,0,1);an=ALE[i+2000]*TAU+s*9;ra=(.55*(1-s)+.10)*(.4+.6*ALE[i+4000]);T.ponto(np.stack([ra*np.cos(an),-1.7+1.75*s**1.2,ra*np.sin(an)],-1),(1.,.62,.18),1.3*sen(np.pi*s)**.6,tam=2)
    return T.fim()
