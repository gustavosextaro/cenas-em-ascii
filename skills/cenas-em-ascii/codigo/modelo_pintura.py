"""MODELO de paisagem pintada em pontos (384 x 216). Copie este arquivo, troque o nome e mude a cena."""
from motor import *
NQ=300                                   # duracao do laco em quadros (30 por segundo): 300 = 10 s
TIPO='P'                                 # P = pintura
X,Y=PX,PY;HZ=140                         # posicao de cada ponto; linha do horizonte
LUA=C(1.,.86,.62);CEU=C(.05,.04,.16);BRILHO_=C(.55,.18,.35);MAR=C(.02,.05,.12)   # cores: vermelho, verde, azul de 0 a 1
LX,LY,LR=250,62,26                       # lua: posicao e tamanho
ESTRELAS=np.random.default_rng(1).random((160,3))
def cena(t,tau):
    """t vai de 0 a 1 no laco. tau = segundos desde o inicio da abertura (vale 99 depois dela)."""
    f=TAU*t                              # use sempre sin(numero inteiro * f): assim o laco emenda
    im=mix(np.broadcast_to(CEU,(PH,PW,3)),BRILHO_,sm(.2,1,Y/HZ)).copy()
    for a,b,p in ESTRELAS:im[int(b*HZ),int(a*PW)]+=.3+.3*np.sin(2*f+p*TAU)
    d=np.hypot(X-LX,Y-LY);im+=(np.exp(-np.maximum(d-LR,0)/22)*.4)[...,None]*LUA;im=mix(im,LUA*1.1,sm(LR+1,LR-1,d))
    nuvem=sm(.55,.75,tx(F.R1,X+NN*t,Y*3));im=mix(im,BRILHO_*1.2,nuvem*.6)          # NN*t = uma volta inteira do ruido
    dy=np.maximum(Y-HZ,.5);longe=900/dy;onda=.6*tx(F.R1,(X-LX)*longe/38+NN*t,longe*5-NN*2*t)+.4*tx(F.R2,(X-LX)*longe/24-NN*t,longe*9-NN*3*t)   # ondas em perspectiva
    rastro=np.exp(-((X-LX)/(12+dy*.7))**2)*sm(.50,.62,onda)
    im=np.where((Y>=HZ)[...,None],MAR+BRILHO_*.25*onda[...,None]+rastro[...,None]*LUA,im)
    if tau<6:                            # ABERTURA (6 s): a lua acende e a luz se espalha
        im=im*sm(0,60,float(np.interp(tau,[.5,5],[0,430]))-d)[...,None]
    return im
