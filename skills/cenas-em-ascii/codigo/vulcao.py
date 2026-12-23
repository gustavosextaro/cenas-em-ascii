"""Vulcao: erupcao noturna a beira-mar, com rios de lava, nuvem de cinzas e raios."""
from motor import *
NQ=360;TIPO='P';X,Y=PX,PY;R1,R2,R3=F.R1,F.R2,F.R3;N=512;HZ=164;CX,CY=214.,72.;r=np.random.default_rng(41)
ES=[(int(a*PW),int(b*110),c,d) for a,b,c,d in r.random((200,4))];FA=r.random((420,6));BR=r.random((150,6))
y_=np.maximum(Y-CY,0);LE=CX-13-y_*.62-.0088*y_**2+7*(tx(R2,Y*0+20,Y*2.2)-.5);LD=CX+14+y_*.66+.0080*y_**2+7*(tx(R2,Y*0+90,Y*2.2)-.5);ab_=CY+3*np.sin((X-CX)*.32)+1.5*np.sin(X*1.1);CO=(X>LE)&(X<LD)&(Y>ab_)&(Y<=HZ)
u=(X-CX)/(18+y_*1.5);h=np.abs(tx(R1,u*330+30,y_*.7)-.5)*2+.7*np.abs(tx(R2,u*620+9,y_*1.1)-.5)*2+.25*tx(R3,X*4,Y*4);h=blur(h,.7);gx,gy=cv2.Sobel(h,cv2.CV_32F,1,0),cv2.Sobel(h,cv2.CV_32F,0,1);RL=np.round(np.clip(.40+1.3*gx-.6*gy,0,1)*6)/6
RIOS=[]
for x0,di,am,w,fim,s in((-5,-.42,6,2.6,92,3),(3,.12,7,3.4,92,40),(8,.62,5,2.2,80,77),(-1,-.10,8,1.7,58,120),(6,.36,6,1.6,66,160)):
    c=CX+x0+di*y_*(1+.006*y_)+am*(tx(R2,Y*0+s,Y*2.6)-.5)*np.minimum(1,y_/14)*2;RIOS.append((np.abs(X-c),w*(1+.012*y_),fim,s,c))
def raio(sem,x0,y0,dx):
    g=np.random.default_rng(sem);m=np.zeros((PH,PW),np.uint8);p=[(x0,y0)]
    for _ in range(11):p.append((p[-1][0]+dx+g.normal(0,4.5),p[-1][1]+g.uniform(1.,6.5)))
    cv2.polylines(m,[np.int32(p)],False,255,1)
    for j in g.integers(2,9,4):
        q=[p[j]];s=g.choice([-1,1])
        for _ in range(g.integers(3,6)):q.append((q[-1][0]+s*g.uniform(2,7),q[-1][1]+g.uniform(0,5)))
        cv2.polylines(m,[np.int32(q)],False,130,1)
    return m.astype(A)/255
RA=[(.16,raio(3,190,14,-2.)),(.47,raio(8,232,8,2.6)),(.80,raio(15,212,18,-3.2))]
def cena(t,tau):
    f=TAU*t;amb=float(sm(1.2,4.6,tau));er=float(sm(.9,2.,tau));pu=.82+.12*np.sin(3*f)+.08*np.sin(7*f+1);v=Y/HZ
    im=mix(np.broadcast_to(C(.030,.022,.075),(PH,PW,3)),C(.23,.075,.13),sm(.25,1.,v))*amb;im=im.copy()
    for x,y,b,p in ES:im[y,x]+=(.12+.8*b**3)*(.6+.4*np.sin(TAU*p+(1+int(p*4))*f))*float(sm(.2,1.5,tau))
    im+=(np.exp(-np.hypot(X-CX,(Y-CY)*1.1)/62)*.50*pu*er)[...,None]*C(1.,.24,.06)
    # nuvem de cinzas: volumes que sobem e se abrem, acesos por baixo
    al=np.maximum(CY+6-Y,0);le=11+al*.62+.006*al**2;ei=CX+al*.10+.0035*al**2;q=(X-ei)/le;a1=tx(R1,q*92+30+16*np.sin(f)*0,Y*1.7*(1-al*.0025)+N*2*t+q*q*24);a2=tx(R2,q*160+99,Y*2.6+N*3*t+q*q*30);a3=tx(R3,X*2.2,Y*2.6+N*3*t);bi=lambda n:np.abs(2*n-1)**.7;d=.60*bi(a1)+.28*bi(a2)+.12*a3+.12;b=bi(tx(R1,q*92+30-4,Y*1.7*(1-al*.0025)+N*2*t+q*q*24-5))*.60+bi(tx(R2,q*160+99-6,Y*2.6+N*3*t+q*q*30-6))*.28+.12*a3+.12
    cob=sm(.0,.16,(1-np.abs(q))*1.0+(d-.5)*1.05)*(Y<CY+7);cob=cob*(sm(0,14,al-0*al+3))
    if tau<6:cob=cob*sm(0,16,float(np.interp(tau,[.9,4.8],[0,150]))-al+18*(d-.5))
    lu=np.clip(.10+.95*(d-.12)+1.5*(d-b),0,1);lu=np.round(lu*6)/6;q_=np.exp(-al/34)*pu;ci=C(.085,.070,.10)*amb+lu[...,None]*C(.36,.28,.32)*amb+((lu**1.3*q_*1.55+(1-np.abs(q)).clip(0,1)*q_*.28)*er)[...,None]*C(1.25,.40,.10)
    cl=0.
    for t0,m in RA:
        a=((t-t0)%1)*NQ/30
        if a<1.1 and tau>4.:i=np.exp(-a/.28)*min(1,a*12+.35);cl+=i;ci=ci+(lu*np.exp(-np.abs(X-m.max(0).argmax())/50)*.55*i)[...,None]*C(.62,.66,1.);cob=cob;ci=ci+((blur(m,2.)*2.+m*1.5)*i)[...,None]*C(.78,.80,1.)
    im=mix(im,ci,np.clip(cob,0,1)*.97)
    # cone
    glo=0.;lava=np.zeros((PH,PW),A);fr=float(np.interp(tau,[1.3,4.4],[0,96])) if tau<6 else 1e3
    for dx,w,fi,s,c in RIOS:
        lim=sm(0,5,np.minimum(fi,fr)-y_)*(Y>CY);fl=.55+.75*tx(R3,(X-c)*5+s,y_*2.6-N*2*t)+.55*(tx(R2,(X-c)*2+s*3,y_*3.4-N*3*t)-.5)*2;lava=np.maximum(lava,sm(w+.8,w-.9,dx)*fl*lim);glo=glo+np.exp(-dx/(4+w*2.2))*lim*.5
    ro=C(.115,.085,.115)*amb+RL[...,None]*(C(.25,.19,.25)*amb+C(1.,.32,.10)*(np.exp(-y_/26)*.50*pu*er)[...,None]+cl*C(.2,.22,.35))+(glo*(.25+.75*RL))[...,None]*C(1.,.24,.05)*.62;im=np.where(CO[...,None],ro,im);im=np.where((CO&(lava>.02))[...,None],cor(np.clip(lava*pu,0,1.35),[0,.35,.7,1.,1.35],[(.45,.03,.02),(1.,.17,.02),(1.,.46,.06),(1.2,.86,.30),(1.4,1.2,.75)]),im)
    im+=(np.exp(-((X-CX)/15)**2-((Y-CY-2)/5.5)**2)*(1.2*er*pu+.7*float(sm(.25,.8,tau)*sm(2,1,tau))))[...,None]*C(1.2,.55,.14)
    for a,b,e,p,k,z in FA:                                 # fonte de lava: pedras em arco
        n=5+int(4*p);s=(a+t*n)%1;T_=NQ/30/n;s2=s*T_*1.0;vx=(b-.5)*44*(1+.5*e);vy=(38+44*e*k**.5);x=CX+vx*s2;y=CY-vy*s2+36*s2*s2;xi,yi=int(x),int(y)
        if 0<=xi<PW and 0<=yi<PH and y<CY+(x-CX if x>CX else CX-x)*1.15+3 and s>.01:
            c=C(1.5,.95,.35)*(1-s*.6)+C(.2,-.25,-.2)*s;im[yi,xi]=np.maximum(im[yi,xi],np.maximum(c,0)*er)
            if z>.5 and yi+1<PH:im[yi+1,xi]=np.maximum(im[yi+1,xi],np.maximum(c,0)*.6*er)
    # mar com reflexo
    dy=np.maximum(Y-HZ,.5);z=800/dy;xx=(X-CX)*z/110;o=.6*tx(R1,xx*3+N*t,z*5-N*2*t)+.4*tx(R2,xx*5-N*t,z*9-N*3*t);rf=cv2.remap(im,A(X+(o-.5)*30*sm(0,35,dy)),A(np.clip(2*HZ-Y-2-dy*.5+(o-.5)*22*sm(0,45,dy),0,HZ-1)),1,borderMode=cv2.BORDER_REPLICATE);tr=np.exp(-((X-CX-4)/(16+dy*.9))**2);mar=rf*(.60*np.exp(-dy/60)+.12)[...,None]+C(.018,.020,.045)*amb+((sm(.52,.70,o)*tr*.80*pu*er)*np.exp(-dy/60))[...,None]*C(1.,.36,.08)+(sm(.60,.74,o)*.10*amb)[...,None]*C(.6,.4,.6);im=np.where((Y>=HZ)[...,None],mar,im)
    va=np.exp(-((X-CX-6)/64)**2)*np.exp(-np.abs(Y-HZ+2)/5)*(.5+.9*tx(R1,X*2+N*t,Y*3-N*t));im=mix(im,C(.75,.30,.20)*(.45+.55*pu),np.clip(va*.62*float(sm(3.4,4.8,tau)),0,1))
    # costa e palmeiras em silhueta
    co=199-26*np.exp(-((X-8)/62)**2)-15*np.exp(-((X-392)/50)**2)+3.5*(tx(R3,X*3,X*0+5)-.5)*2;g=np.zeros((PH*4,PW*4),A);pt=lambda P:np.int32(np.round(A(P)*4*8))
    for x0,H,le_,ph in((44,86,15,0.),(66,60,20,1.3),(20,70,-6,2.2),(352,64,-16,.7),(372,82,-9,2.9)):
        yb=float(np.interp(x0,X[0],co[0]))+3;s=np.linspace(0,1,14);w=.9*np.sin(2*f+ph);P=np.stack([x0+(le_+w)*s**1.6,yb-H*s],-1);[cv2.line(g,tuple(int(v) for v in P[i]*4),tuple(int(v) for v in P[i+1]*4),1.,int(11-6*s[i])) for i in range(13)]
        for j in range(11):
            a=-np.pi/2+(j-5)*.43+.05*np.sin(3*f+ph+j);L=25+5*np.sin(j*2.1+ph);q=np.linspace(0,1,14);px=P[-1,0]+np.cos(a)*L*q;py=P[-1,1]+np.sin(a)*L*q*.75+L*.62*q**2.1+.8*np.sin(3*f+ph+j+q*3)*q;cv2.polylines(g,[pt(np.stack([px,py],-1))],False,1.,4,cv2.LINE_8,3)
            for i in range(2,14):
                for sd in(-1,1):le2=6.2*np.sin(np.pi*min(q[i]*.9+.12,1));cv2.line(g,(int(px[i]*4),int(py[i]*4)),(int((px[i]+sd*1.7+np.cos(a)*1.6)*4),int((py[i]+le2*.95)*4)),1.,2)
    g=cv2.resize(g,(PW,PH),interpolation=cv2.INTER_AREA);g=np.maximum(g,(Y>co)*1.);bo=np.clip(g-np.roll(g,-1 if 0 else 1,0),0,1);im=im*(1-g[...,None])+C(.018,.012,.026)*g[...,None]*amb+(bo*.34*pu*er)[...,None]*C(1.,.30,.10)
    for a,b,e,p,k,z in BR:
        s=(a+t*(1+int(2*e)))%1;x=CX+(b-.5)*330+22*np.sin(TAU*(s+p));y=HZ+20-s*190;xi,yi=int(x),int(y)
        if 0<=xi<PW and 0<=yi<PH:im[yi,xi]+=C(1.2,.45,.10)*(.25+.75*k)*np.sin(np.pi*s)*(.6+.4*np.sin(TAU*(6*s+z)))*er
    if .25<tau<2.2:k=1.7*float(sm(.25,.6,tau)*sm(2.2,1.2,tau));im=cv2.warpAffine(im,A([[1,0,k*np.sin(tau*41)],[0,1,k*np.sin(tau*53+1)]]),(PW,PH),borderMode=cv2.BORDER_REPLICATE)
    vg=1-.32*(((X/PW-.5)*2)**2*.5+((Y/PH-.5)*2)**2*.6)**1.5;return im*vg[...,None]*(float(sm(0,.4,tau)))
