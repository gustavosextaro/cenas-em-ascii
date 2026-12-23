"""MODELO de cena 3D. Copie este arquivo, troque o nome e mude a cena."""
from motor import *
NQ=300;TIPO='T';BRILHO=.4                # T = 3D; BRILHO = forca do halo de luz
CORPO=C(.20,.75,.85);ANEL=C(1.,.70,.28)
def cena(t,tau):
    """t vai de 0 a 1 no laco. tau = segundos desde o inicio da abertura (vale 99 depois dela)."""
    f=TAU*t
    T=Tela(cam=(1.2*np.sin(f),.8,6),alvo=(0,0,0),foco=3.2,tau=tau)                 # camera
    # superficie: bola(centro,raios) ou tubo(pontos,raios,raios,...). b = segundo em que ela nasce (ate 4.8)
    T.sup(bola((0,0,0),(1,1,1),60,90,lambda u,v:.06*np.sin(6*v)*np.sin(5*u+2*f)),CORPO,l=1.,e=.5,b=1.)
    # fios: lista de pontos no espaco
    a=np.linspace(0,TAU,200)
    for k in range(3):
        P=np.stack([1.7*np.cos(a),0*a,1.7*np.sin(a)],-1)@rot(.5+k*1.05,'x').T@rot(f+k,'y').T
        T.fio(P,ANEL,1.2,b=2.2+.5*k,tam=2)
    # pontos soltos transparentes
    r=np.random.default_rng(2).random((300,3));T.ponto((r-.5)*[8,5,4]+np.stack([0*r[:,0],.1*np.sin(f+r[:,0]*TAU),0*r[:,0]],-1),(.6,.8,1.),.6*r[:,1],b=3.)
    return T.fim()
