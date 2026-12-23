"""Comando unico das cenas em ASCII.
  python criar.py checar           confere se o computador tem o que precisa
  python criar.py iniciar PASTA    cria uma pasta de trabalho com as cenas (nao substitui o que ja existir)
  python criar.py lista            mostra as cenas
  python criar.py previa NOME      gera uma folha com 9 momentos (segundos)
  python criar.py video NOME       grava em 4K e Full HD, com abertura, em ../videos/novos (alguns minutos)"""
import sys,os,subprocess,shutil,re,importlib.util
ORIGEM=os.getcwd();os.chdir(os.path.dirname(os.path.abspath(__file__)));os.environ.setdefault('OPENBLAS_NUM_THREADS','1');os.environ['PYTHONWARNINGS']='ignore'
PY=sys.executable;ANTIGAS=('dragao','beco','farol','guardiao');FORA=('motor','abertura','confere','criar');SAIDA=os.path.join('..','videos','novos');PREV=os.path.join('..','previas')
def cenas():return sorted(f[:-3] for f in os.listdir('.') if f.endswith('.py') and f[:-3] not in FORA)
def roda(*a,**k):subprocess.run(a,check=True,**k)
def ff(*a):roda('ffmpeg','-y','-loglevel','error',*a)
def checar():
    falta=[p for m,p in(('numpy','numpy'),('cv2','opencv-python'),('PIL','pillow')) if not importlib.util.find_spec(m)]
    if falta:print('FALTA:',' '.join(falta),'-> python -m pip install -r requisitos.txt')
    if not shutil.which('ffmpeg'):print('FALTA: ffmpeg -> instale o ffmpeg e abra o terminal de novo');falta.append('ffmpeg')
    if not falta:print('Tudo pronto.')
    return not falta
def iniciar(p):
    p=os.path.abspath(os.path.join(ORIGEM,os.path.expanduser(p)));c=os.path.join(p,'codigo');novos=mantidos=0
    for d in(c,os.path.join(p,'previas'),os.path.join(p,'videos','novos')):os.makedirs(d,exist_ok=True)
    for f in sorted(os.listdir('.')):
        if f.endswith(('.py','.txt')):
            if os.path.exists(os.path.join(c,f)):mantidos+=1
            else:shutil.copy(f,c);novos+=1
    print(f'Pasta de trabalho: {p}\n{novos} arquivos copiados, {mantidos} ja existiam e foram mantidos.')
def main():
    if len(sys.argv)==2 and sys.argv[1]=='checar':sys.exit(0 if checar() else 1)
    if len(sys.argv)==3 and sys.argv[1]=='iniciar':return iniciar(sys.argv[2])
    if len(sys.argv)<2 or sys.argv[1] not in('lista','previa','video') or (sys.argv[1]!='lista' and len(sys.argv)<3):return print(__doc__)
    if sys.argv[1]=='lista':return print('\n'.join(cenas()))
    if os.path.exists(os.path.join('..','SKILL.md')):sys.exit('Esta e a pasta da skill. Rode antes: python criar.py iniciar PASTA, e use o criar.py de PASTA/codigo.')
    os.makedirs(PREV,exist_ok=True);n=sys.argv[2].replace('.py','')
    if n not in cenas():return print(f'Nao achei a cena "{n}". Cenas: '+', '.join(cenas()))
    if sys.argv[1]=='previa':
        if n in ANTIGAS:
            q=(0,90,180,270);roda(PY,n+'.py','quadro',','.join(map(str,q)),'_p');I=[x for k in q for x in('-i',f'_p{k}.png')];ff(*I,'-filter_complex','[0][1]hstack[a];[2][3]hstack[b];[a][b]vstack,scale=1920:-1','-frames:v','1',f'folha_{n}.png');[os.remove(f'_p{k}.png') for k in q]
        else:
            roda(PY,'motor.py','folha',n);[os.remove(f'z_{n}_{k}.png') for k in range(9)]
        d=os.path.join(PREV,f'folha_{n}.png');shutil.move(f'folha_{n}.png',d);return print('Pronto:',os.path.abspath(d))
    print('Gravando. Pode levar de 2 a 6 minutos...',flush=True)
    if n in ANTIGAS:
        roda(PY,n+'.py','video',n+'-4k.mp4')
        if n!='guardiao':roda(PY,'abertura.py','video',n);os.remove(n+'-so-abertura.mp4')
    else:roda(PY,'motor.py','video',n,env={**os.environ,'CRF':'12'})
    v=n+('-4k' if n=='guardiao' else '-abertura-4k')+'.mp4';h=v.replace('4k','1080p');ff('-i',v,'-vf','scale=1920:1080:flags=area','-c:v','libx264','-preset','veryfast','-crf','21','-g','900','-sc_threshold','0','-pix_fmt','yuv420p','-movflags','+faststart',h)
    if n not in ANTIGAS:roda(PY,'confere.py',n)
    os.makedirs(SAIDA,exist_ok=True)
    for x in {v,h,n+'-4k.mp4'}:shutil.move(x,os.path.join(SAIDA,x))
    print('Pronto:',os.path.abspath(SAIDA))
if __name__=='__main__':main()
