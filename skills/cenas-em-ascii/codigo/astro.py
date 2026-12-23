"""Relogio astronomico: engrenagens de bronze, aneis e um pequeno sol no centro."""
from motor import *
NQ=360;TIPO='T';BRILHO=.42;r=np.random.default_rng(31);MOD=.0225;OU=C(1.,.70,.28);BZ=C(.80,.42,.20);PR=C(.72,.82,.95);VE=C(.20,.62,.58);PLA=r.random((260,5))
def gera(n,ar,c,abre_):                                    # face com dentes e raios + parede lateral
    R=n*MOD;p=lambda th:R+.030*np.clip(np.cos(n*th)*2.2,-1,1);D=175.;q=int(np.pi*(R+.03)**2*D*D*1.7);ra=np.sqrt(r.random(q))*(R+.03);th=r.random(q)*TAU;m=ra<p(th);cubo=.16*R+.05;furo=(ra>cubo)&(ra<R*.78)&(np.abs(((th*ar/TAU)%1)-.5)*TAU/ar*ra<np.pi/ar*ra-abre_*R*.10);m&=~furo;m&=ra>.045;ra,th=ra[m],th[m]
    l=.55+.18*(np.abs(ra-R*.88)<.016)+.30*(np.abs(ra-R*.94)<.007)+.35*(np.abs(ra-R*.80)<.010)-.28*(np.abs(ra-R*.85)<.010)+.25*(np.abs(ra-cubo*.8)<.012)+.10*np.cos(n*th)*(ra>R*.95)
    P=np.stack([ra*np.cos(th),ra*np.sin(th),.05+0*ra],-1);N=np.zeros_like(P);N[:,2]=1;k=np.linspace(0,TAU,int(TAU*R*D*1.6));g=np.stack([(p(k)*np.cos(k))[:,None]*np.ones(18),(p(k)*np.sin(k))[:,None]*np.ones(18),np.ones(len(k))[:,None]*np.linspace(-.05,.05,18)],-1).reshape(-1,3);nn=nor(g*[1,1,0]);return A(np.vstack([P,g])),A(np.vstack([N,nn])),A(np.concatenate([l,np.full(len(g),.55)])),c
# (pai, dentes, angulo no pai, z, raios, cor)
RD=[(-1,48,0,-.95,8,BZ),(0,24,2.80,-.95,4,OU),(0,36,.55,-.95,6,OU),(1,40,2.45,-.95,5,VE),(2,24,-.55,-.95,4,PR),(4,48,.35,-.95,8,BZ),(1,16,-2.0,-.95,4,PR),(6,48,-2.75,-.95,8,OU),(2,16,1.85,-.95,2,VE),(4,32,-1.9,-.95,4,VE)]
EN=[]
for i,(pa,n,al,z,ar,c) in enumerate(RD):
    if pa<0:ce=np.array([.0,.0]);w,fi=.5,0.
    else:
        q=EN[pa];ce=q['c']+(q['n']+n)*MOD*1.0*np.array([np.cos(al),np.sin(al)]);w=-q['w']*q['n']/n;fi=al+np.pi-(np.pi-q['n']*(al-q['f']))/n
    EN.append(dict(c=ce,n=n,w=w,f=fi,z=z,ge=gera(n,ar,c,1.)))
ES=[(a,b,c_,d) for a,b,c_,d in r.random((200,4))]
def anel(R,la,e,M):                                        # fita circular graduada
    th=np.linspace(0,TAU,260);h=np.array([-1,-1,1,1,-1])*la/2;o=np.array([-1,1,1,-1,-1])*e/2;h=np.interp(np.linspace(0,4,33),range(5),h);o=np.interp(np.linspace(0,4,33),range(5),o);return A(np.stack([(R+o)*np.cos(th)[:,None],(R+o)*np.sin(th)[:,None],h*np.ones((260,1))],-1)@M.T),th
def cena(t,tau):
    f=TAU*t;am=float(sm(.3,3.5,tau));d=np.hypot(GX-BW/2,GY-BH/2);fu=(C(.012,.028,.050)+np.exp(-d/330)[...,None]*C(.10,.055,.020))*am
    for a,b,c_,e in ES:fu[int(b*BH),int(a*BW)]+=(.1+.6*c_**3)*(.6+.4*np.sin(TAU*e+(1+int(3*e))*f))*am
    T=Tela((.75*np.sin(f),.42+.22*np.cos(f),6.3),(0,0,0),3.3,tau,fu,L1=(-.4+.35*np.sin(f),.62,.70),amb=.16,cL2=(.3,.6,.9),esp=.0,fogo=(.5,.35,.12),dur=.3);sol=A([0,0,.75])
    for i,e in enumerate(EN):
        P,N,l,c=e['ge'];b=.5+.30*i
        if tau<b:continue
        k=1-(1-float(sm(b,b+.85,tau)))**1.;a=e['f']+TAU*e['w']*t+(1-k)*2.6*np.sign(e['w']);M=rot(a,'z');W=P@M.T+A([e['c'][0],e['c'][1],e['z']+(1-k)*3.2]);Nw=N@M.T
        an=np.arctan2(P[:,1],P[:,0])+a;br=.62+.55*np.abs(np.cos(an-.9-.5*np.sin(f)))**7*(N[:,2]>.5);dd=sol-W;q=np.linalg.norm(dd,axis=1);lz=np.clip((Nw*dd).sum(1)/q,0,1)*float(sm(4.1,4.8,tau))/(1+q*q*1.1);tau_=T.tau;T.tau=99;T.nuvem(W,Nw,c,l*br*k,.25,em=l*lz*1.1);T.tau=tau_
    for j,(R_,la,co,ax,k1,b) in enumerate(((1.30,.15,OU,('x','y'),1,2.9),(1.10,.12,PR,('y','x'),-1,3.2),(.92,.10,BZ,('x','z'),2,3.5))):
        k=float(sm(b,b+1.1,tau))
        if k<=0:continue
        M=rot(TAU*k1*t+j*1.1+(1-k)*3,ax[0])@rot((.62,1.05,1.45)[j],ax[1]);g,th=anel(R_*(.25+.75*k),la,.035,M);nn=(72,60,48)[j];T.tau=99;T.sup(g+sol,co,(.62+.55*((np.abs(((th*nn/TAU)%1)-.5)>.36))[:,None]+.3*((np.abs(((th*12/TAU)%1)-.5)>.45))[:,None])*k,.9,em=.10*k);T.tau=tau
    q=np.linspace(0,TAU,120)
    for j,(R_,s,c,k1,inc) in enumerate(((.36,.045,C(.95,.55,.30),4,.25),(.52,.062,C(.30,.70,1.),3,-.35),(.70,.052,C(.95,.35,.45),2,.5))):
        M=rot(inc,'z')@rot(.35,'x');a=TAU*k1*t+j*2;o=lambda a:np.stack([R_*np.cos(a),0*np.asarray(a,A),R_*np.sin(a)],-1)@M.T+sol;T.fio(o(q),c*.55+.2,.45,3.7+.5*q/TAU);T.sup(bola(o(a),(s,s,s),18,26),c,1.,.5,em=.25,b=4.1);T.fio(o(np.linspace(a-1.1,a,40)),c,1.4*np.linspace(0,1,40)**2,4.3,tam=2)
    br=float(np.interp(tau,[4.15,4.45,4.8,5.8],[0,1.5,1.2,1.])) if tau<6 else 1.;T.tau=99
    if br>0:
        T.sup(bola(sol,(.155,.155,.155),30,44,lambda u,v:.03*np.sin(6*u+3*f)*np.sin(5*v-2*f)),(1.,.80,.36),1.,em=1.1*br,b=0)
        for j in range(24):a=TAU*j/24;L=.13+.05*np.sin(3*f+j*2.4)+.05*(j%2);T.fio(np.stack([np.cos(a)*(.18+L*np.linspace(0,1,10)),np.sin(a)*(.18+L*np.linspace(0,1,10)),0*np.linspace(0,1,10)],-1)+sol,(1.,.66,.20),br*np.linspace(1.,.2,10),soma=True,tam=2)
    a=TAU*(PLA[:,0]+t*(1+(PLA[:,1]>.5)));R_=1.55+1.6*PLA[:,2];T.ponto(np.stack([R_*np.cos(a),(PLA[:,3]-.5)*2.6,R_*np.sin(a)*.8+.3],-1),(1.,.75,.35),(.2+.8*PLA[:,4]**2)*float(sm(3.,5.,tau))*.8,tam=2)
    im=T.fim();x,y,_=T.proj(sol);im=im+((halo(x,y,60)*.55+halo(x,y,190)*.16)*br)[...,None]*C(1.,.60,.20)
    if 4.3<tau<6:im=im+(.42*np.exp(-((np.hypot(GX-x,GY-y)-(tau-4.3)*620)/14)**2)*np.exp(-(tau-4.3)/.5))[...,None]*C(1.,.75,.35)
    return im
