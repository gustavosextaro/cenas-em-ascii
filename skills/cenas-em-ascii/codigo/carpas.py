"""Carpas: duas carpas giram no lago visto de cima, com vitorias-regias, petalas e gotas."""
from motor import *
NQ=360;TIPO='T';BRILHO=.30;r=np.random.default_rng(3);NV=ruido(512,512,5,51,4);NM=ruido(512,512,4,13,5)
CAM=(0,5.3,1.9);_t=Tela(CAM,(0,0,.05),3.15);_d=np.stack([(GX-BW/2)/(3.15*BH/2),-(GY-BH/2)/(3.15*BH/2),-np.ones_like(GX)],-1)@_t.R;_k=(-.55-CAM[1])/_d[...,1];WX,WZ=CAM[0]+_k*_d[...,0],CAM[2]+_k*_d[...,2];WD=np.hypot(WX,WZ*1.1)
NA=170;u=np.linspace(0,1,NA);LA=np.interp(u,[0,.05,.16,.38,.65,.88,1],[.025,.105,.175,.20,.125,.05,.034]);GO=r.random((13,3));PE=r.random((34,6))
PADS=[(-2.55,-1.10,.66,.5),(2.62,.98,.74,3.4),(-2.35,1.32,.46,5.2),(2.18,-1.38,.50,2.),(-1.55,-1.62,.34,1.),(3.15,-.35,.36,4.)]
nasce=lambda p:.75+.92*np.hypot(p[...,0],p[...,2]*1.1)
def cam(p):return np.stack([1.62*np.cos(p)+.12*np.cos(3*p),-.22+.05*np.sin(2*p),1.02*np.sin(p)+.08*np.sin(3*p)],-1)
def cena(t,tau):
    f=TAU*t;cs=512*t;a=campo(NV,WX*62+cs,WZ*62+14*campo(NM,WX*40,WZ*40+cs));b=campo(NV,WX*70+99,WZ*70-cs+14*campo(NM,WX*40-cs,WZ*40));ca=np.clip(1-np.abs(a-b)*6,0,1)**2.2
    fu=C(.012,.085,.115)+(ca*.62+.16*a)[...,None]*C(.10,.55,.62)*np.exp(-(WD/3.6)**2)[...,None];on=0.
    for x,z,p in GO:
        i=((t-p)%1)*NQ/30;
        if i<3.2:d=np.hypot(WX-(x-.5)*5.6,WZ-(z-.5)*3.2);on=on+sum(np.exp(-((d-(i*.42-j*.10))/.022)**2)*(i*.42>j*.10) for j in range(3))*np.exp(-i/1.1)*.55
    T=Tela(CAM,(0,0,.05),3.15,tau,None,L1=(-.35,.85,.35),L2=(.6,.2,-.7),cL2=(.2,.7,.8),amb=.22,esp=.35,fogo=(.10,.30,.34))
    som=np.zeros((BH//2,BW//2),A);K=[]
    for q in(0,1):
        ph=f+q*np.pi;P=cam(ph-1.02*u);tg=nor(-np.gradient(P,axis=0));lado=nor(np.cross(A([0,1,0]),tg));P=P+lado*((.012+.12*u**1.8)*np.sin(7.5*u-9*f+q))[:,None];tg=nor(-np.gradient(P,axis=0));lado=nor(np.cross(A([0,1,0]),tg));K.append((P,tg,lado))
        x,y,_=T.proj(P+A([.16,-.45,.20]))
        for i in range(0,NA,5):cv2.circle(som,(int(x[i]/2),int(y[i]/2)),max(1,int(LA[i]*95)),1.,-1)
    som=cv2.resize(blur(som,5),(BW,BH));fu=fu*(1-.80*som[...,None])
    if tau<6:v=(tau-.75)/.92;fu=fu*sm(0,.35,v-WD)[...,None]+(np.exp(-((WD-v)/.05)**2)*.9+np.exp(-((WD-v*.72)/.04)**2)*.4)[...,None]*C(.45,.95,1.)*float(sm(4.6,1.2,tau))*(v>0)
    T.img=A(fu+np.asarray(on)[...,None]*C(.45,.90,1.)*float(sm(2,4,tau)))
    h=np.linspace(0,TAU,76)
    for q,(P,tg,lado) in enumerate(K):
        g=P[:,None]+(LA[:,None]*np.cos(h))[...,None]*lado[:,None]+(LA[:,None]*.82*np.sin(h))[...,None]*A([0,1,0]);kk,hh=np.meshgrid(u,h,indexing='ij');mn=campo(NM,A(kk*400+q*150+30),A(np.sin(hh)*52+np.cos(hh)*80+90+q*70));lo=np.maximum(np.abs(((kk*46+hh*18/TAU)%1)-.5),np.abs(((kk*46-hh*18/TAU)%1)-.5))*2;es=np.where(kk>.13,.34+.50*(1-lo),.72)
        if q==0:c=np.where((mn>.50)[...,None],C(1.,.30,.06),C(1.,.95,.88))
        else:c=np.where((mn>.60)[...,None],C(.10,.11,.16),np.where((mn>.43)[...,None],C(1.,.62,.12),C(1.,.90,.70)))
        T.sup(g,c,es,.35,em=.07,b=nasce(g));ph=9*f+q
        for s in(-1,1):
            T.sup(bola(P[7]+lado[7]*s*.085+A([0,.055,0]),(.024,.022,.024),10,12),(.05,.05,.07),1.,1.6,b=nasce(P[7]))
            for i0,L,al in((30,.36,.55),(88,.20,.5)):      # nadadeiras em leque
                e=np.linspace(0,1,17)[:,None];w=np.linspace(0,1,16)[None];an=al+e*.95+.20*np.sin(3*f+s+q)+.10*np.sin(5*w-3*f);d=-tg[i0][None,None]*np.cos(an)[...,None]+lado[i0][None,None]*(s*np.sin(an))[...,None];F_=P[i0]+lado[i0]*s*LA[i0]*.8+d*(L*w*(1-.35*np.abs(e-.4)))[...,None]+A([0,-.03,0]);T.fio(F_,c[i0,10]*.5+.5*C(1.,.86,.72),.75-.35*w+.2*np.sin(w*20),nasce(F_))
            i=np.linspace(0,.99,34)
        e=np.linspace(-1,1,36)[:,None];w=np.linspace(0,1,20)[None];an=e*.50+.55*np.sin(7.5+1.5*w-9*f+q);d=-tg[-1][None,None]*np.cos(an)[...,None]+lado[-1][None,None]*np.sin(an)[...,None];F_=P[-1]+d*(.56*w*(.62+.38*np.abs(e)))[...,None];T.fio(F_,C(1.,.62,.36) if q==0 else C(1.,.78,.40),.95-.5*w+.18*np.sin(w*22),nasce(F_))
        i=np.linspace(50,112,40).astype(int);w=np.linspace(0,1,8)[None];F_=P[i][:,None]+A([0,1,0])*(LA[i]*.8)[:,None,None]+(lado[i]*(.09*np.sin(3*f+i*.05))[:,None])[:,None]*w[...,None]+(A([0,.10,0])-tg[i]*.10)[:,None]*w[...,None];T.fio(F_,C(1.,.80,.62),.8,nasce(F_))
        for s in(-1,1):w=np.linspace(0,1,14);F_=P[1]+lado[1]*s*.03+(tg[1]*.05+lado[1]*s*.16)*w[:,None]-tg[1]*(.12*w**2)[:,None];T.fio(F_,C(1.,.85,.6),.9,nasce(F_))
    # folhas, lotus, petalas
    for i,(x,z,R_,a0) in enumerate(PADS):
        x+=.03*np.sin(f+i);z+=.03*np.cos(f+i*2);rr=np.linspace(0.02,1,40)[:,None];th=np.linspace(.17,TAU-.17,110)[None];aa=th+a0+.05*np.sin(f+i);g=np.stack([x+R_*rr*np.cos(aa),.03+.035*rr**6+.012*np.sin(th*5+f)*rr,z+R_*rr*np.sin(aa)],-1);ve=np.abs(((th*11/TAU)%1)-.5)*2;T.sup(g,cor((rr*np.ones_like(th)),[0,.85,1],[(.42,.80,.30),(.12,.55,.28),(.55,.75,.30)]),.34+.42*(ve>.86)+.30*(rr>.94)+.10*np.sin(rr*30),.15,b=nasce(g))
        if i in(1,0,3):
            for k,(m,L,el,co) in enumerate(((11,.30,.35,(1.,.40,.62)),(8,.25,.80,(1.,.58,.74)),(6,.17,1.15,(1.,.80,.86)))):
                L=L*R_/.70
                for j in range(m):
                    an=TAU*(j+k*.5)/m;s=np.linspace(0,1,16)[:,None];w=np.linspace(-1,1,11)[None];e=el+.4*s*0-.05*np.sin(f+j);ra=L*s;wd=.34*L*sen(np.pi*s**.8)**.8*w;g=np.stack([x+(ra*np.cos(e))*np.cos(an)-wd*np.sin(an),.07+ra*np.sin(e)+.10*L*w*w,z+(ra*np.cos(e))*np.sin(an)+wd*np.cos(an)],-1);T.sup(g,co,.62+.5*s,.2,em=.14,b=nasce(g)+.35)
            T.ponto(np.stack([x+.035*DIR[:60,0],.12+.03*ALE[:60],z+.035*DIR[:60,2]],-1),(1.,.85,.3),1.,nasce(A([x,0,z]))+.4,soma=False)
    x=(PE[:,0]-.5)*6.2+.22*np.sin(f+PE[:,2]*TAU);z=(PE[:,1]-.5)*3.7+.18*np.cos(f+PE[:,3]*TAU);an=PE[:,4]*TAU+.7*np.sin(f+PE[:,5]*6);s=np.linspace(0,1,9)
    for w in np.linspace(-1,1,7):P=np.stack([x[:,None]+.10*((s-.5)*np.cos(an)[:,None]-.42*w*sen(np.pi*s)*np.sin(an)[:,None]),.05+.02*w*w+0*x[:,None]*s,z[:,None]+.10*((s-.5)*np.sin(an)[:,None]+.42*w*sen(np.pi*s)*np.cos(an)[:,None])],-1);T.fio(P,(1.,.55,.70),.95-.25*abs(w),nasce(P))
    if tau<1.2:
        T.tau=99;y=3.4*(1-(tau/.75)**2)
        if y>0:s=np.linspace(0,1,12);T.fio(np.stack([0*s,y+.4*s*(1-y/3.4)+.03*s,0*s],-1),(.7,1.,1.),1.6*(1-s),soma=False,tam=4)
    return T.fim()
