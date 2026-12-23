"""Buraco negro: a luz e curvada raio a raio pela gravidade; o disco de gas gira e se dobra por cima da sombra."""
from motor import *
NQ=360;TIPO='T';BRILHO=.55;NV=ruido(512,512,6,81,4);NW=ruido(512,512,5,82,3);RI,RE=2.7,9.6
def raios():
    p='raios_buraco1.npz'
    if os.path.exists(p):
        z=np.load(p);return z['a'],z['d'],z['m']
    T=Tela((0,2.35,16.),(0,-.15,0),2.75);v=np.stack([(GX-BW/2)/(2.75*BH/2),-(GY-BH/2)/(2.75*BH/2),0*GX-1],-1);a=.17;v=np.stack([v[...,0]*np.cos(a)-v[...,1]*np.sin(a),v[...,0]*np.sin(a)+v[...,1]*np.cos(a),v[...,2]],-1);v=nor(A(v@T.R)).reshape(-1,3);n=len(v);x=np.repeat(T.c[None],n,0);h2=(np.cross(x,v)**2).sum(1);o=np.full((n,3,3),-1,A);nc=np.zeros(n,int);viv=np.ones(n,bool);cap=np.zeros(n,bool)
    for _ in range(420):
        i=np.nonzero(viv)[0]
        if not len(i):break
        X,V=x[i],v[i];ra=np.linalg.norm(X,axis=1);dt=np.clip(.09*(ra-.6),.025,1.2)[:,None];ac=lambda X:-1.5*h2[i][:,None]*X/(np.linalg.norm(X,axis=1)[:,None]**5);a1=ac(X);Vm=V+a1*dt/2;Xn=X+Vm*dt;Vn=Vm+ac(Xn)*dt/2
        cr=(X[:,1]*Xn[:,1]<0)&(nc[i]<3);w=(X[:,1]/(X[:,1]-Xn[:,1]+1e-12))[:,None];Pc=X+(Xn-X)*w;rc=np.hypot(Pc[:,0],Pc[:,2]);ok=cr&(rc>RI-.4)&(rc<RE+.4);j=i[ok];o[j,nc[j],0]=rc[ok];o[j,nc[j],1]=np.arctan2(Pc[ok,2],Pc[ok,0]);dz=nor(Vn[ok]);o[j,nc[j],2]=(dz[:,0]*Pc[ok,2]-dz[:,2]*Pc[ok,0])/rc[ok];nc[j]+=1
        x[i],v[i]=Xn,Vn;rn=np.linalg.norm(Xn,axis=1);cap[i[rn<1.02]]=1;viv[i[(rn<1.02)|((rn>22)&((Xn*Vn).sum(1)>0))]]=0
    a_,d_,m_=A(o).reshape(BH,BW,3,3),A(nor(v)).reshape(BH,BW,3),cap.reshape(BH,BW);np.savez(p,a=a_,d=d_,m=m_);return a_,d_,m_
RA_,DI,SO=raios();dth,dph=np.arccos(np.clip(DI[...,1],-1,1)),np.arctan2(DI[...,2],DI[...,0]);g=np.random.default_rng(4);CEU=np.zeros((512,2048,3),A)
for _ in range(3600):y,x=g.integers(0,512),g.integers(0,2048);CEU[y,x]=(.12+1.2*g.random()**5)*mix(C(.7,.82,1.),C(1.,.8,.6),A(g.random()))
CEU=np.maximum(CEU,cv2.GaussianBlur(CEU,(3,3),0)*1.6);CEU+=(sm(.52,.85,campo(NV,*np.meshgrid(np.arange(2048)/4.,np.arange(512)/2.)))*.16)[...,None]*C(.55,.22,.60)
RP,PP=np.hypot(GX-BW/2,GY-BH/2),np.arctan2(GY-BH/2,GX-BW/2)
def disco(r_,ph,b,t,tau):
    K=4;om=(RI/np.maximum(r_,1))**1.5*TAU*1.0;s=0.
    for j in(0,1):p=(t*K+j*.5)%1;an=ph+om*(p-.5);w=1-abs(2*p-1);cy=int(t*K+j*.5)%K*131;tr=campo(NV,an*512*2/TAU+(j*170)+cy,r_*46+cy)*.55+campo(NW,an*512*3/TAU+99*j+cy,r_*150)*.45;s=s+w*tr
    s=np.clip((s-.28)/.42,0,1)**1.5;x=(r_-RI)/(RE-RI);env=sm(0,.05,x)*sm(1,.55,x);dop=(1+.36*b*np.sqrt(RI/np.maximum(r_,1))*1.25)**3;T_=np.clip((RI/np.maximum(r_,1))**.8*(.70+.38*dop)*(.75+.4*s),0,1.35);c=cor(T_,[0,.28,.5,.78,1.05,1.35],[(.18,.015,.02),(.62,.10,.03),(1.,.36,.07),(1.,.68,.25),(1.,.92,.70),(.88,.96,1.)])
    if tau<6:fr=(1-x)*2.6+.35*np.sin(ph*2+x*9);env=env*sm(0,.7,(tau-1.7)-fr*.95)
    return c,env*(.16+1.15*s)*(.45+.42*dop)*np.clip(1.15-.5*x,0,2)
def cena(t,tau):
    f=TAU*t;am=float(sm(.2,2.2,tau));st=cv2.remap(CEU,A(np.mod(dph/TAU*2048+2048*t/8*0+22*np.sin(f),2048)),A(dth/np.pi*511),1,borderMode=cv2.BORDER_WRAP)*(~SO)[...,None]*am*(.9+.1*np.sin(3*f));im=st;tr=np.ones((BH,BW),A)
    for k in range(3):
        a=RA_[:,:,k];m=a[...,0]>0
        if not m.any():continue
        c,l=disco(a[...,0][m],a[...,1][m],a[...,2][m],t,tau);im[m]+=c*(l*tr[m]*(1.05,1.15,1.5)[k])[:,None];tr[m]*=1-np.clip(l*.85,0,.92)
    if tau<6:                                              # a estrela acende, encolhe e colapsa
        e=float(np.interp(tau,[0,.5,1.1,1.45,1.6],[0,.8,1.,1.1,0]));ra=float(np.interp(tau,[0,.9,1.25,1.55],[10,52,46,2]));d=np.hypot(GX-BW/2,GY-BH/2);im=im*float(sm(1.3,2.,tau)) if tau<2 else im;im=im+((sm(ra+3,ra-3,d)*(.8+.35*campo(NV,GX,GY+60*tau))+np.exp(-np.maximum(d-ra,0)/(ra*.55+4))*.55)*e)[...,None]*C(1.,.72,.34)
        if tau>1.5:im=im+(.8*np.exp(-((RP-(tau-1.5)*560)/(10+14*(tau-1.5)))**2)*np.exp(-(tau-1.5)/.55))[...,None]*C(.60,.78,1.)
    return im
