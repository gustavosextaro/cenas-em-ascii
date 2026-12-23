"""O Dragão e a Pérola: cena original em caracteres, 100% por fórmulas. Laço de 16 s."""
import sys,os,subprocess,numpy as np,cv2
from multiprocessing import Pool
import guardiao as G
from guardiao import nor,sm,tubo,bola,up,ruido,BW,BH,TAU
A=np.float32;NQ=G.NQ=480;G._capa=lambda:np.zeros(30000,A)
JADE=A([.10,.78,.58]);OURO=A([1.,.68,.22]);MARF=A([1.,.90,.72]);FOGO=A([1.,.36,.16])
r0=np.random.default_rng(12);NV=ruido(512,512,6,31,3);NW=ruido(512,512,5,8,5)
# tempo de abertura: 10000+i entra (6 s); 20000+i sai (50 quadros); fora disso, laço normal
def abre(q,NQ):
    if q>=20000:return q-20000,6*(1-(q-19999)/50)
    if q>=10000:return NQ-180+q-10000,(q-10000)/30
    return q,99.
_ra=np.random.default_rng(77);ALE=_ra.random(1<<16).astype(A);DIR=nor(_ra.normal(size=(1<<16,3))).astype(A)
class Fios(list):
    b=0.
    def append(s,a):list.append(s,a+(np.broadcast_to(A(s.b),(len(a[0]),)).copy(),))
def caminho(p):                                            # curva fechada; o corpo inteiro segue a cabeça
    return np.stack([2.25*np.sin(p)+.30*np.sin(2*p+1.),.62*np.sin(2*p+.6)+.34*np.sin(3*p+2.),1.35*np.cos(p)+.25*np.cos(3*p)],-1)
COMP=4.75;NA=700;u=np.linspace(0,1,NA)
def espinha(f):
    ph=f-COMP*u;P=caminho(ph);o=.10*np.sin(26*u-5*f)*sm(.02,.25,u);P[:,1]+=o;P[:,0]+=.06*np.cos(22*u-4*f)*sm(.05,.3,u)
    t=nor(-np.gradient(P,axis=0));U=A([0,1,0])-t*t[:,1:2];U=nor(U);return A(P),A(t),A(U),A(np.cross(U,t))
RA=np.interp(u,[0,.03,.12,.35,.6,.85,1],[.17,.165,.20,.255,.20,.09,.012])
EST=[(r0.integers(0,BW),r0.integers(0,BH),r0.random()**3*.8+.1,r0.integers(1,5),r0.random()*TAU) for _ in range(260)]
MJ=r0.random((230,6))
def cena(q,_):
    q,tau=abre(q,NQ);nas=[0.]
    f=TAU*q/NQ;img=np.zeros((BH,BW,3),A);S=[];LN=Fios();c=A([.22*np.sin(f),.25+.08*np.sin(2*f),7.2]);FO=3.45
    def proj(P):d=c[2]-P[...,2];e=FO*BH/2/np.maximum(d,.3);return BW/2+(P[...,0]-c[0])*e,BH/2-(P[...,1]-c[1]*.6)*e,d
    for x,y,b,n,p in EST:img[y,x]=A([.7,.85,1])*b*(.55+.45*np.sin(n*f+p))*1.8
    yy,xx=np.mgrid[0:BH,0:BW].astype(A);w=lambda n,a,b:cv2.remap(n,A(np.mod(a,512)),A(np.mod(b,512)),1,borderMode=cv2.BORDER_WRAP)
    nv=w(NV,xx*.8+512*q/NQ+22*w(NW,yy*2.2,xx*.4),yy*2.6+30*w(NW,xx*.9-512*q/NQ,yy*1.6));nb=np.exp(-((yy/BH-1.0)/.26)**2)+.55*np.exp(-((yy/BH-.0)/.14)**2)
    P,t,U,Sd=espinha(f);cb=P[0];Fr=nor(t[0]+.25*t[8]);Up=nor(U[0]-Fr*(U[0]@Fr));Si=np.cross(Up,Fr)
    pr=A(caminho(np.array([f+.40]))[0]+[0,.10*np.sin(5*f)+.12,0]);px,py,pd=proj(pr)
    il=np.exp(-np.hypot(xx-px,(yy-py))/150);img+=(nb*sm(.44,.74,nv)*(.17+.60*il))[...,None]*(A([.20,.42,.55])*(1-il[...,None])+OURO*il[...,None])
    img*=sm(1.2,4.6,tau)
    def add(g,l,cor,e=.4):
        g=A(g);b=nas[0];b=.95+(.55-g[...,2])*1.0 if isinstance(b,str) else b;S.append((g,np.broadcast_to(A(l),g.shape[:2]).copy(),np.broadcast_to(A(cor),g.shape).copy(),e,np.broadcast_to(A(b),g.shape[:2]).copy()))
    # corpo: escamas em losango, barriga clara em placas
    nas[0]=1.45+2.5*u[:,None]
    th=np.linspace(0,TAU,64);k,h=np.meshgrid(u,th,indexing='ij');a,b=k*118,h*14/TAU
    lo=np.maximum(np.abs(((a+b)%1)-.5),np.abs(((a-b)%1)-.5))*2;esc=.25+.95*(1-lo)**.8;bar=sm(.30,.62,-np.sin(h));esc=esc*(1-bar)+bar*(.45+.55*((k*150)%1))
    rr=RA[:,None]*(1+.05*(1-lo)*(1-bar));g=P[:,None]+(rr*np.cos(h))[...,None]*Sd[:,None]+(rr*np.sin(h)*1.08)[...,None]*U[:,None]
    onda=.5+.5*np.sin(k*16-4*f);cor=(JADE*(1-.35*onda[...,None])+A([.05,.35,.85])*.45*onda[...,None])*(1-bar[...,None])+OURO*bar[...,None];add(g,esc,cor,.8)
    # crista em chamas ao longo do dorso
    v=np.linspace(0,1,9)[None];sp=((u*74)%1)[:,None];alt=(.07+.24*(1-sp)**1.2)*(RA[:,None]/.25)**.6*sm(.015,.06,u)[:,None]
    ond=.10*np.sin(u*60-9*f)[:,None]*v;nas[0]=1.85+2.5*u[:,None]+.35*v;g=P[:,None]+U[:,None]*(RA[:,None]*.95+alt*v)[...,None]-t[:,None]*(alt*v*v*.9)[...,None]+Sd[:,None]*(ond*alt*3)[...,None]
    add(g,.45+.75*v+0*alt,FOGO*(1-v[...,None])+OURO*v[...,None],.2)
    # cauda em pluma
    LN.b=4.0+.6*np.linspace(0,1,26)
    for i in range(46):
        an=(i/45-.5)*2.3;s=np.linspace(0,1,26);L=.55-.18*abs(an);d=-t[-1]*np.cos(an)+U[-1]*np.sin(an);x=P[-1]+d*(L*s)[:,None]+Sd[-1]*(.10*np.sin(6*s-6*f+i))[:,None]*s[:,None]+U[-1]*(.09*np.sin(5*s-5*f+i*.2)*s)[:,None];LN.append((x,.95-.5*s,OURO*(1-s[:,None])+FOGO*s[:,None]))
    # patas com garras
    for j,(ua,la) in enumerate(((.17,1),(.17,-1),(.56,1),(.56,-1))):
        nas[0]=2.0+2.5*ua;i=int(ua*NA);p=P[i];s=la;b_=.16*np.sin(3*f+j*1.7);o=p+Sd[i]*s*RA[i]*.75-U[i]*.08;co=o+Sd[i]*s*.24-U[i]*(.14+b_*.3)-t[i]*.16;ma=co+Sd[i]*s*.03-U[i]*(.24-b_*.4)+t[i]*(.26+b_*.5)
        add(tubo([o,co,ma],[.095,.075,.045],[.095,.075,.045],50,36,tuple(Sd[i]),lambda k,h:.12*np.abs(np.sin(k*40))*np.abs(np.sin(h*4))),.75,JADE,.5)
        for z in(-.6,-.2,.2,.6):
            d=nor(t[i]*np.cos(z)+Sd[i]*np.sin(z)-U[i]*.25);add(tubo([ma,ma+d*.10+U[i]*.03,ma+d*.20-U[i]*.05],[.026,.022,.003],[.026,.022,.003],20,14,tuple(U[i])),.95,MARF,.9)
    # cabeça
    nas[0]='cab';E=1.80;loc=lambda g:cb+E*(g[...,0:1]*Si+g[...,1:2]*Up+g[...,2:3]*Fr);ab=.30+.10*np.sin(2*f);n0=len(S)
    es=lambda a,b:.05*np.abs(np.sin(a*9))*np.abs(np.sin(b*8));add(bola((0,.03,.02),(.165,.145,.23),50,70,es),.75,JADE);add(bola((0,.035,.27),(.105,.075,.21),40,60,lambda a,b:.10*np.abs(np.sin(b*3+1.57))*np.abs(np.sin(a*14))),.75,JADE)
    add(bola((0,.075,.46),(.085,.050,.06)),.9,OURO);[add(bola((s*.045,.105,.475),(.026,.022,.026),12,16),1.,FOGO) for s in(-1,1)]
    ca,sa=np.cos(ab),np.sin(ab);q1=bola((0,-.03,.24),(.085,.030,.22),30,50);y,z=q1[...,1].copy(),q1[...,2]-.02;q1[...,1]=-.07+y*ca-z*sa;q1[...,2]=.02+z*ca+y*sa;add(q1,.65,JADE*.6+OURO*.4)
    lg=bola((0,-.035,.20),(.045,.016,.19),14,24);y,z=lg[...,1].copy(),lg[...,2];lg[...,1]=-.05+y-z*sa*.55+.03*np.sin(z*20-8*f);add(lg,.9,FOGO)
    for s in(-1,1):
        add(bola((s*.105,.125,.11),(.045,.032,.10),16,24),.95,OURO);nas[0]=4.55;add(bola((s*.122,.080,.145),(.034,.030,.040),16,24),2.6+5*np.exp(-max(tau-4.6,0)/.35)*(tau<6),A([1.,.86,.35]),0);nas[0]='cab'
        for i in range(6):z=.16+.052*i;add(tubo([(s*(.088-.004*i),-.015,z),(s*(.086-.004*i),-.085+.012*(i%2),z+.012)],[.015,.002],[.015,.002],10,10),1.,MARF,.6)
        for i in range(5):z=.15+.055*i;add(tubo([(s*.066,-.085-z*sa,z*ca),(s*.066,-.035-z*sa,z*ca)],[.012,.002],[.012,.002],8,10),1.,MARF,.6)
        add(tubo([(s*.075,.135,-.03),(s*.13,.27,-.17),(s*.17,.33,-.36),(s*.24,.45,-.52)],[.034,.028,.020,.004],[.034,.028,.020,.004],60,20,disp=lambda k,h:.14*np.sin(k*70)),.95,MARF,.7);add(tubo([(s*.145,.30,-.24),(s*.21,.33,-.27),(s*.27,.41,-.30)],[.020,.014,.003],[.020,.014,.003],26,16),.95,MARF,.7)
        add(tubo([(s*.15,.06,-.06),(s*.25,.09,-.16),(s*.32,.07,-.30)],[.05,.035,.003],[.02,.015,.003],24,20),.8,JADE)
    for i in range(n0,len(S)):S[i]=(A(loc(S[i][0])),)+S[i][1:]
    # bigodes, juba e barba: fios que atrasam atrás do corpo
    s=np.linspace(0,1,60);LN.b=1.9+1.1*s
    for sd in(-1,1):
        a0=loc(A([[sd*.08,.05,.44]]))[0];x=a0+Si*(sd*(.75*s**.7+.10*np.sin(7*s-6*f)))[:,None]+Up*(.30*np.sin(3.2*s)+.16*np.sin(8*s-7*f+sd)*s)[:,None]-Fr*(1.25*s**1.6)[:,None]
        for o in(0,.012,.024):LN.append((x+Up*o*(1-s[:,None]),1.15-.55*s,OURO*np.ones((60,1))))
    s=np.linspace(0,1,34);LN.b=2.0+1.3*s
    for a,b,e,p,k1,k2 in MJ[:170]:
        an=a*TAU;ba=np.array([.155*np.cos(an),.03+.15*np.sin(an),-.03-.16*b]);L=.28+.38*e;id_=np.clip((s*L/7.2*NA*1.0+6).astype(int),0,NA-1);o=loc(A(ba[None]))[0]
        ra=(np.cos(an)*Sd[id_]+np.sin(an)*U[id_])*(.24+.20*np.sin(np.pi*s*.8)*k1)[:,None]*s[:,None]**.5
        x=(o-P[id_[0]])*(1-s[:,None])+P[id_]+ra+U[id_]*(.09*np.sin(9*s-7*f+p*6)*s)[:,None]+Sd[id_]*(.07*np.sin(8*s-6*f+k2*6)*s)[:,None]-t[id_]*(.12*s*k2)[:,None]
        LN.append((x,(.35+.75*k2)*(1-.45*s),FOGO*(1-s[:,None])+OURO*s[:,None]))
    # pérola com aura
    nas[0]=.15;LN.b=.5;add(bola(pr,(.15,.15,.15),30,40),2.2,A([1.,.95,.80]),0);an=np.linspace(0,TAU,90)
    for j in range(3):x=pr+.24*np.stack([np.cos(an),np.sin(an)*np.cos(2*f+j*1.05),np.sin(an)*np.sin(2*f+j*1.05)],-1);LN.append((x,.75+.45*np.sin(an*3-6*f),OURO*np.ones((90,1))))
    for i in range(60):                                    # faíscas que a pérola deixa no caminho
        a=(i/60+q/NQ*8)%1;pp=caminho(np.array([f+.40-.9*a]))[0]+A([0,.12,0])+.35*a*np.sin(A([i*2.1,i*3.7,i*5.3]));LN.append((np.stack([pp,pp+A([.012,0,0])]),A([1.3,1.3])*(1-a)**1.5,OURO*np.ones((2,1))))
    # ---- projeção, luz e profundidade ----
    L1=nor(A([-.45,.75,.60]));L2=nor(A([.5,.35,-.7]));X,Y,Z,CC=[],[],[],[]
    for g,l,cor,e,nb_ in S:
        N=np.cross(np.gradient(g,axis=0),np.gradient(g,axis=1));N=nor(cv2.GaussianBlur(A(N),(0,0),.6));x,y,_=proj(g);sh=G.denso(g,x,y);p=up(g,sh).reshape(-1,3);bb=up(nb_,sh).ravel();n=nor(up(A(N),sh)).reshape(-1,3);l=up(l,sh).ravel();cc=up(cor,sh).reshape(-1,3)
        V=nor(c-p);n=np.where((n*V).sum(-1,keepdims=True)<0,-n,n);dp=pr-p;dd=np.linalg.norm(dp,axis=-1);pl=np.clip((n*dp).sum(-1)/np.maximum(dd,.05),0,1)*(1.5+2.0*(1-sm(4.6,5.8,tau)))*sm(.2,.8,tau)/(1+dd*dd*2.2)
        fd=.50+.50*sm(8.9,5.9,c[2]-p[:,2]);sp=np.clip((n*nor(L1+V)).sum(-1),0,1)**24*e;rim=np.clip(n@L2,0,1)*np.clip(1.2-(n*V).sum(-1),0,1)**1.4
        lum=l*(2.05*np.clip(n@L1,0,1)**1.25+.13)*fd;co=cc*lum[:,None]+cc*(l*pl)[:,None]*A([1.5,1.05,.6])+(rim*1.0*l*fd)[:,None]*A([.35,.65,1.])+(sp*fd)[:,None]*A([.9,1.,.95])*.8+np.maximum(l-1.2,0)[:,None]*cc
        if tau<6:
            ix_=np.arange(len(p))%65536;ida=tau-bb-ALE[ix_]*.40;m=ida>0;ida=ida[m];kk=(1-sm(0,.65,ida))**1.5;q3=ix_[m];p=p[m]+DIR[q3]*(kk*(.15+.55*ALE[q3[::-1]]))[:,None]+A([0,.18,0])*kk[:,None];co=co[m]+(np.exp(-ida/.20)*1.25)[:,None]*A([1.,.74,.34])
            if not len(p):continue
        x,y,z=proj(p);X.append(x);Y.append(y);Z.append(z);CC.append(co)
    for x3,l,cor,bb in LN:
        if tau<6:
            m=tau-bb>0
            if m.sum()<2:continue
            x3,l,cor=x3[m],np.asarray(l)[m]+1.2*np.exp(-(tau-bb[m])/.18),cor[m]
        x,y,z=proj(A(x3));n=len(x);m=max(2,int(np.hypot(np.diff(x),np.diff(y)).sum()/.6)+2);i=np.linspace(0,n-1,m);j=np.arange(n);fd=.42+.58*sm(8.9,5.6,z.mean())
        cc=np.stack([np.interp(i,j,(cor[:,k]*l)) for k in range(3)],-1)*fd*1.25
        for o in(0,1):X.append(np.interp(i,j,x)+o*.8);Y.append(np.interp(i,j,y));Z.append(np.interp(i,j,z)-.01);CC.append(cc)
    if not X:X,Y,Z,CC=[np.zeros(0,A)],[np.zeros(0,A)],[np.zeros(0,A)],[np.zeros((0,3),A)]   # escuro total
    X,Y,Z,CC=map(np.concatenate,(X,Y,Z,CC));xi,yi=np.round(X).astype(int),np.round(Y).astype(int);m=(xi>=0)&(xi<BW)&(yi>=0)&(yi<BH);ix=yi[m]*BW+xi[m];o=np.argsort(-Z[m],kind='stable');img.reshape(-1,3)[ix[o]]=CC[m][o]
    # névoa da frente e halo da pérola
    n2=w(NV,xx*.9-1024*q/NQ+90+20*w(NW,yy*2,xx*.5),yy*3.1+200);fr=np.exp(-((yy/BH-1.04)/.13)**2)*sm(.46,.72,n2);img=img*(1-.75*fr[...,None])+(fr*(.26+.5*il))[...,None]*(A([.22,.45,.58])*(1-il[...,None])+OURO*il[...,None])
    vis=pd<np.append(Z,pd).min()+9;return A(img+(np.exp(-np.hypot(xx-px,yy-py)/22)*.30*vis*sm(.1,.4,tau)+np.exp(-np.hypot(xx-px,yy-py)/34)*1.1*np.exp(-max(tau-.15,0)/.35)*(.15<tau<6)+.55*np.exp(-((np.hypot(xx-px,yy-py)-max(tau-4.55,0)*640)/13)**2)*np.exp(-max(tau-4.55,0)/.55)*(4.55<tau<6))[...,None]*OURO)
G.cena=cena
def _q(a):q,l,s=a;w,h=G.dims(l);cv2.imwrite(s,G.quadro(q,0,l,G.atlas(w,h))[...,::-1])
def _v(a):return G._trecho(a)
if __name__=='__main__':
    if sys.argv[1]=='quadro':
        with Pool(6) as p:p.map(_q,[(int(q),1920,f'{sys.argv[3]}{q}.png') for q in sys.argv[2].split(',')])
    else:
        K=11;b=np.linspace(0,NQ,K+1).astype(int)
        with Pool(K) as p:t=p.map(_v,[(n,b[n],b[n+1],3840) for n in range(K)])
        open('_ld.txt','w').write(''.join(f"file '{x}'\n" for x in t));subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i','_ld.txt','-c','copy','-movflags','+faststart',sys.argv[2]],check=True)
        for x in t+['_ld.txt']:os.remove(x)
