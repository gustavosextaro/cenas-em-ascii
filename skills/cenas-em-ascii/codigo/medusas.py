"""Medusas: um cardume de aguas-vivas pulsa e brilha no fundo do mar."""
from motor import *
NQ=360;TIPO='T';BRILHO=.45;r=np.random.default_rng(8);NV=ruido(512,512,5,61,4);PL=r.random((520,6))
MD=[(-.15,.62,.4,.80,4,0.,(.30,.80,1.),(1.,.45,.85)),(-2.15,-.05,-.6,.56,5,1.7,(.75,.45,1.),(.40,.9,1.)),(2.05,.95,-.5,.60,5,3.1,(1.,.42,.66),(1.,.80,.40)),(1.45,-.70,.7,.36,6,4.4,(.35,1.,.78),(.9,1.,.5)),(-1.30,1.42,-1.6,.36,6,2.4,(.45,.62,1.),(1.,.5,.9)),(3.05,-.60,-1.8,.38,6,5.2,(.55,.5,1.),(.5,.95,1.))]
def cena(t,tau):
    f=TAU*t;am=float(sm(.8,4.8,tau));an=np.arctan2(GX-BW*.42,GY+260);ra=campo(NV,an*420+512*t*1,GY*.05+40)*campo(NV,an*760-512*t,GY*.04+90);v=GY/BH
    fu=(C(.004,.018,.050)+(1-v)[...,None]**2*C(.010,.085,.15)+(np.clip(ra-.20,0,1)*2.0*(1-v)**1.6)[...,None]*C(.10,.42,.60))*am
    T=Tela((.30*np.sin(f),.05,6.6),(0,.05,0),3.2,tau,fu,longe=(6.2,10.5),esp=.5,vento=(0,-.35,0),fogo=(.12,.30,.42))
    U,Vv=np.meshgrid(np.linspace(.02,1,56),np.linspace(0,TAU,130),indexing='ij')
    for i,(x,y,z,R_,k,p,c1,c2) in enumerate(MD):
        b0=(.9,1.7,2.3,2.9,2.6,3.2)[i];w=k*f+p;pu=(.5+.5*np.sin(w))**1.6;pos=A([x+.14*np.sin(f+p),y+.16*np.sin(f*2+p)+.05*np.sin(w-1.),z]);M=rot(.16*np.sin(f+p*2),'z')@rot(.14*np.cos(f+p)+.10,'x');tr=lambda P:A(P)@M.T+pos;cl=1+.55*np.exp(-max(tau-b0-1.0,0)/.5)*(tau<6)
        def sino(e,c=1.):a=U*1.78*c;q=R_*e*np.sin(a)*(1-.20*pu*U**2)*(1+.035*np.sin(16*Vv)*U**8);return np.stack([q*np.cos(Vv),R_*e*(.80+.14*pu)*np.cos(a)+.02*np.sin(16*Vv)*U**8,q*np.sin(Vv)],-1)
        rib=np.abs(np.cos(8*Vv))**14;T.sup(tr(sino(1.)),cor(U,[0,.6,1],[c1,c1,c2]),(1.05+.55*rib*U)*cl,em=.16*rib*sm(.15,.5,U)+.55*U**14+.05*(np.sin(U*60+Vv*3)>.9),b=b0+.8*U,soma=True,pot=1.7)
        T.sup(tr(sino(.80,.80)-A([0,.03,0])),c2,.55*cl,em=.07,b=b0+.4,soma=True,pot=2.2)
        th=np.linspace(0,TAU,60)                           # quatro aneis luminosos no topo
        for j in range(4):
            a=TAU*j/4+.4
            for e in(.8,.9,1.):P=np.stack([R_*(.27*np.cos(a)+.17*e*np.cos(th)),R_*(.50+.05*np.cos(th-a)),R_*(.27*np.sin(a)+.17*e*np.sin(th))],-1);T.fio(tr(P),c2,1.05*cl,b0+.6,soma=True,tam=2)
        s=np.linspace(0,1,46)                              # bracos com babados
        for j in range(6):
            a=TAU*j/6+p;e=np.linspace(-1,1,9)[:,None];L=2.0*R_;am_=.16*R_*sen(np.pi*np.clip(s*1.05,0,1))**.7*(1+.35*np.sin(s*46-2*w+j));cx=R_*(.13*np.cos(a)*(1+1.1*s)+.16*np.sin(4*s-w+j)*s);cz=R_*(.13*np.sin(a)*(1+1.1*s)+.16*np.cos(4*s-w+j*2)*s);tw=5*s+a+j
            P=np.stack([cx+e*am_*np.cos(tw),(R_*.30-L*s*(1-.06*pu))+0*e,cz+e*am_*np.sin(tw)],-1);T.fio(tr(P),c2*np.ones(3) if 0 else C(*c2)*.55+C(*c1)*.45,(.80*(1-s)**.6*(.45+.55*np.abs(e)))*cl,b0+.7+.9*s,soma=True)
        m=44;a=np.linspace(0,TAU,m,endpoint=False)[:,None];s=np.linspace(0,1,50)[None];ra_=R_*.97*(1-.20*pu);L=R_*(2.7+.7*np.sin(a*5+p));on=R_*.20*s*np.sin(5.5*s-w+np.sin(a)*1.4);P=np.stack([ra_*np.cos(a)*(1-.22*s)+on,-R_*.12-L*s,ra_*np.sin(a)*(1-.22*s)+on*.6],-1)
        lz=.62*(1-s)**.8+1.2*np.exp(-(((s*3-t*k+a*.5)%1-.5)/.05)**2)*(1-s);T.fio(tr(P),c1,lz*cl,b0+.8+1.2*s,soma=True)
        px,py,pd=T.proj(pos);T.img+=(halo(px,py,150*R_)*.13*float(sm(b0,b0+1.4,tau))*(.8+.4*pu))[...,None]*C(*c1)
    a=(PL[:,1]+t*np.floor(1+PL[:,2]*2))%1;P=np.stack([(PL[:,0]-.5)*8+.2*np.sin(f+PL[:,3]*6),-2.2+4.4*a,(PL[:,4]-.5)*5],-1);T.tau=99;T.ponto(P,(.45,.85,1.),sen(np.pi*a)*(.15+.75*PL[:,5]**3)*(.6+.4*np.sin(5*f+PL[:,3]*TAU))*float(sm(.05,1.2,tau)),tam=2)
    return T.fim()
