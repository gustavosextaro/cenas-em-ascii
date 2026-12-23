"""Motor comum das cenas. Cada cena define NQ, TIPO ('P' pintura em pontos | 'T' desenho 3D) e cena(t,tau).
  python motor.py folha NOME   |   python motor.py video NOME"""
import sys,os,subprocess,importlib,numpy as np,cv2
from multiprocessing import Pool
import guardiao as G,farol as F
from guardiao import nor,sm,tubo,bola,up,ruido,interp,BW,BH,COL,LIN,TAU
from farol import tx,mix,blur,PW,PH,N as NN,X as PX,Y as PY
def tx(n,u,v):u,v=np.broadcast_arrays(u,v);return F.tx(n,u,v)
A=np.float32;C=lambda *a:A(a);cv2.setNumThreads(1)
_r=np.random.default_rng(77);ALE=_r.random(1<<16).astype(A);DIR=nor(_r.normal(size=(1<<16,3))).astype(A)
GY,GX=np.mgrid[0:BH,0:BW].astype(A)
def abre(q,NQ):                                            # abertura 6 s | saida 50 quadros | laco
    if q>=20000:return q-20000,6*(1-(q-19999)/50)
    if q>=10000:return (NQ-180+q-10000)%NQ,(q-10000)/30
    return q,99.
def cor(x,xs,cs):x=np.asarray(x);cs=A(cs);return A(np.stack([np.interp(x,xs,cs[:,k]) for k in range(3)],-1))
def rot(a,eixo='y'):
    c,s=np.cos(a),np.sin(a);return A({'y':[[c,0,s],[0,1,0],[-s,0,c]],'x':[[1,0,0],[0,c,-s],[0,s,c]],'z':[[c,-s,0],[s,c,0],[0,0,1]]}[eixo])
class Tela:
    """Junta superficies, fios e pontos 3D; o mais perto vence; 'soma' e luz transparente."""
    def __init__(s,cam,alvo=(0,0,0),foco=3.2,tau=99.,fundo=None,L1=(-.45,.75,.6),L2=(.5,.35,-.7),longe=None,amb=.13,cL2=(.35,.65,1.),esp=1.,vento=(0,0,0),fogo=(1.,.74,.34),dur=.65):
        s.c=A(cam);z=nor(s.c-A(alvo));x=nor(np.cross(A([0,1,0]),z));s.R=A(np.stack([x,np.cross(z,x),z]));s.f=foco;s.tau=tau;s.img=np.zeros((BH,BW,3),A) if fundo is None else A(fundo).copy()
        s.L1=nor(A(L1));s.L2=nor(A(L2));s.lo=longe;s.amb=amb;s.cL2=A(cL2);s.esp=esp;s.v=A(vento);s.fg=A(fogo);s.dur=dur;s.O=[];s.S=[]
    def proj(s,P):v=(A(P)-s.c)@s.R.T;d=-v[...,2];e=s.f*BH/2/np.maximum(d,.3);return BW/2+v[...,0]*e,BH/2-v[...,1]*e,d
    def _nb(s,p,co,b):
        if s.tau>=6:return p,co
        ix=np.arange(len(p))%65536;ida=s.tau-np.broadcast_to(A(b),(len(p),))-ALE[ix]*.4;m=ida>0;ida=ida[m];k=(1-sm(0,s.dur,ida))**1.5;j=ix[m]
        return p[m]+(DIR[j]*(.15+.55*ALE[j[::-1]])[:,None]*s.esp+s.v)*k[:,None],co[m]+(np.exp(-ida/.2)*1.1)[:,None]*s.fg
    def _poe(s,p,co,b,soma,tam=1,dz=0.):
        p,co=s._nb(p,co,b)
        if not len(p):return
        x,y,d=s.proj(p);fd=1. if s.lo is None else (1-.75*sm(s.lo[0],s.lo[1],d))[:,None];co=A(co*fd);x=np.round(x).astype(np.int32);y=np.round(y).astype(np.int32)
        for a in range(tam):
            for c in range(tam):(s.S if soma else s.O).append((x+a,y+c,d-dz,co))
    def luz(s,p,n,cc,l,e,em):
        V=nor(s.c-p);nv=(n*V).sum(-1,keepdims=True);n=np.where(nv<0,-n,n);nv=np.abs(nv[:,0]);sp=np.clip((n*nor(s.L1+V)).sum(-1),0,1)**24*e;rim=np.clip(n@s.L2,0,1)*np.clip(1.2-nv,0,1)**1.4
        return cc*(l*(1.7*np.clip(n@s.L1,0,1)**1.2+s.amb)+em)[:,None]+(rim*l)[:,None]*s.cL2*.9+(sp)[:,None]*A([.9,.95,1.])*.7,nv
    def sup(s,g,co=(1,1,1),l=1.,e=.3,em=0.,b=0.,soma=False,pot=2.,dz=0.):
        g=A(g);N=np.cross(np.gradient(g,axis=0),np.gradient(g,axis=1));N=nor(cv2.GaussianBlur(A(N),(0,0),.6));x,y,_=s.proj(g);sh=G.denso(g,x,y);bc=lambda a:up(A(np.broadcast_to(A(a),g.shape[:2])).copy(),sh).ravel()
        p=up(g,sh).reshape(-1,3);n=nor(up(A(N),sh)).reshape(-1,3);cc=up(A(np.broadcast_to(A(co),g.shape)).copy(),sh).reshape(-1,3);L=bc(l);c2,nv=s.luz(p,n,cc,L,e,bc(em))
        if soma:c2=cc*(L*(.06+(1-nv)**pot)+bc(em))[:,None]
        s._poe(p,c2,bc(b),soma,1,dz)
    def nuvem(s,p,n,co,l=1.,e=.0,em=0.,b=0.,tam=1):
        c2,_=s.luz(A(p),A(n),A(np.broadcast_to(A(co),p.shape)),A(np.broadcast_to(A(l),(len(p),))),e,A(np.broadcast_to(A(em),(len(p),))));s._poe(A(p),c2,b,False,tam)
    def fio(s,P,co=(1,1,1),l=1.,b=0.,soma=False,passo=.8,tam=1,dz=0.):
        P=A(P);P=P[None] if P.ndim==2 else P;m,n=P.shape[:2];x,y,_=s.proj(P);T=np.hypot(np.diff(x),np.diff(y)).sum(1);co=np.broadcast_to(A(co),P.shape);l=np.broadcast_to(A(l),(m,n));b=np.broadcast_to(A(b),(m,n))
        q=np.concatenate([P,co*l[...,None],b[...,None]],-1);bal=np.ceil(np.clip(T/passo,1,3000)/24).astype(int)
        for k in np.unique(bal):
            z=q[bal==k];i=np.linspace(0,n-1,k*24+1);j=np.minimum(i.astype(int),n-2);w=A(i-j)[None,:,None];r=(z[:,j]*(1-w)+z[:,j+1]*w).reshape(-1,7);s._poe(r[:,:3],r[:,3:6],r[:,6],soma,tam,dz)
    def ponto(s,P,co,l=1.,b=0.,soma=True,tam=2):P=A(P).reshape(-1,3);s._poe(P,np.broadcast_to(A(co),P.shape)*np.broadcast_to(A(l),(len(P),))[:,None],b,soma,tam)
    def fim(s):
        im=s.img.reshape(-1,3);zb=np.full(BW*BH,1e6,A)
        if s.O:
            x,y,z,c=(np.concatenate(a) for a in zip(*s.O));m=(x>=0)&(x<BW)&(y>=0)&(y<BH)&(z>.35);i=y[m]*BW+x[m];z=z[m];o=np.argsort(-z,kind='stable');im[i[o]]=c[m][o];zb[i[o]]=z[o]
        for x,y,z,c in s.S:                                # media por pixel: a densidade de pontos nao muda o brilho
            m=(x>=0)&(x<BW)&(y>=0)&(y<BH)&(z>.35);i=y[m]*BW+x[m];k=z[m]<zb[i]+.04;i=i[k];c=c[m][k]
            if len(i):                                     # so a area ocupada pelo item
                xx,yy=i%BW,i//BW;x0,y0=xx.min(),yy.min();w,h=int(xx.max()-x0+1),int(yy.max()-y0+1);j=(yy-y0)*w+(xx-x0);n=np.maximum(np.bincount(j,minlength=w*h),1);R=s.img[y0:y0+h,x0:x0+w]
                for a in range(3):R[...,a]+=(np.bincount(j,c[:,a],w*h).astype(A)/n).reshape(h,w)
        return s.img
def sen(x):return np.maximum(np.sin(x),0)
def halo(px,py,r):return np.exp(-np.hypot(GX-px,GY-py)/r)
def campo(n,u,v):
    u,v=np.broadcast_arrays(A(np.mod(u,n.shape[1])),A(np.mod(v,n.shape[0])));f=u.shape
    if max(f)>30000 or len(f)==1:                          # listas longas: dobra em blocos (limite do OpenCV)
        q=u.size;w=1024;h=-(-q//w);a=np.zeros(h*w,A);b=a.copy();a[:q]=u.ravel();b[:q]=v.ravel();return cv2.remap(n,a.reshape(h,w),b.reshape(h,w),1,borderMode=cv2.BORDER_WRAP).ravel()[:q].reshape(f)
    return cv2.remap(n,A(u),A(v),1,borderMode=cv2.BORDER_WRAP)
def imagem(M,q):q,tau=abre(q,M.NQ);return A(np.clip(np.nan_to_num(M.cena(q/M.NQ,tau)),0,1.7))
def prepara(M,l):return F.atl(l//PW) if M.TIPO=='P' else G.atlas(*G.dims(l))
def quadro(M,q,l,at):
    im=imagem(M,q)
    if M.TIPO=='P':F.cena=lambda _:im;return F.quadro(q,l//PW,at)
    ix,c=G.letras(np.minimum(im,1.4),at);h,w=at.shape[1:];D=at[ix].transpose(0,2,1,3).reshape(LIN*h,COL*w);c=cv2.resize(c,(COL*w,LIN*h),interpolation=cv2.INTER_NEAREST)
    s=cv2.resize(im,(COL,LIN*2),interpolation=cv2.INTER_AREA);b=blur(s,3)*.10+(blur(np.maximum(s-.5,0),2.2)+blur(np.maximum(s-.5,0),8))*getattr(M,'BRILHO',.4);b=cv2.resize(b,(COL*w,LIN*h))
    return (np.clip(c*D[...,None]*1.08+b,0,1)*255).astype(np.uint8)
def _q(a):nome,q,s=a;M=importlib.import_module(nome);cv2.imwrite(s,cv2.resize(quadro(M,q,1920,prepara(M,1920)),(960,540),interpolation=cv2.INTER_AREA)[...,::-1])
def _seg(a):
    nome,k,i,j=a;M=importlib.import_module(nome);at=prepara(M,3840);s=f'_s_{nome}_{k:02d}.mp4';p=None
    for q in range(i,j):
        im=quadro(M,q,3840,at)
        if p is None:p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{im.shape[1]}x{im.shape[0]}','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf',os.environ.get('CRF','22'),'-threads','2','-pix_fmt','yuv420p',s],stdin=subprocess.PIPE)
        p.stdin.write(im.tobytes())
    p.stdin.close()
    if p.wait():raise RuntimeError(s)
    return s
def junta(L,s):
    t='_l_'+s+'.txt';open(t,'w').write(''.join(f"file '{x}'\n" for x in L));subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',t,'-c','copy','-movflags','+faststart',s],check=True);os.remove(t)
if __name__=='__main__':
    m=sys.argv[1]
    if m=='folha':
        nomes=sys.argv[2].split(',')
        for n in nomes:importlib.import_module(n)          # prepara caches antes de dividir
        L=[(n,q,f'z_{n}_{k}.png') for n in nomes for k,q in enumerate((10024,10055,10085,10120,10150,0,importlib.import_module(n).NQ//4,importlib.import_module(n).NQ//2,importlib.import_module(n).NQ*3//4))]
        with Pool(min(11,len(L))) as p:p.map(_q,L,chunksize=1)
        for n in nomes:I=[cv2.imread(f'z_{n}_{k}.png') for k in range(9)];cv2.imwrite(f'folha_{n}.png',cv2.resize(np.vstack([np.hstack(I[k:k+3]) for k in(0,3,6)]),(1920,1080),interpolation=cv2.INTER_AREA))
    else:
        n=sys.argv[2];NQ=importlib.import_module(n).NQ;T=[(n,k,a,min(a+30,NQ)) for k,a in enumerate(range(0,NQ,30))];K=len(T);T+=[(n,K+k,10000+30*k,10030+30*k) for k in range(6)]+[(n,K+6,20000,20025),(n,K+7,20025,20050)]
        with Pool(11) as p:R=p.map(_seg,T,chunksize=1)
        lim='CRF' in os.environ;pre='_m_' if lim else '';junta(R[:K],f'{pre}{n}-4k.mp4');junta(R[K:K+6]+R[:K]*3+R[K+6:],f'{pre}{n}-abertura-4k.mp4')
        if lim:                                            # cenas calmas: compressao unica e continua, sem "respirar" nas emendas
            P=[subprocess.Popen(['ffmpeg','-y','-loglevel','error','-i','_m_'+v,'-c:v','libx264','-preset','veryfast','-crf','21','-g','900','-sc_threshold','0','-threads','7','-pix_fmt','yuv420p','-movflags','+faststart',v]) for v in(f'{n}-4k.mp4',f'{n}-abertura-4k.mp4')]
            if any(p.wait() for p in P):raise RuntimeError('compressao final')
            for v in(f'_m_{n}-4k.mp4',f'_m_{n}-abertura-4k.mp4'):os.remove(v)
        for x in R:os.remove(x)
