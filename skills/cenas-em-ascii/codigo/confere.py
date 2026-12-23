import subprocess,sys,importlib,re,numpy as np
n=sys.argv[1];NQ=int(re.search(r'^NQ=(\d+)|;NQ=(\d+)',open(n+'.py',encoding='utf8').read(),re.M).group(1));tot=180+NQ+30     # abertura + 1a volta + inicio da 2a, e o fim
def le(v,extra=()):
    b=subprocess.run(['ffmpeg','-loglevel','error',*extra,'-i',v,'-vf','scale=320:180:flags=area','-f','rawvideo','-pix_fmt','gray','-'],stdout=subprocess.PIPE).stdout;return np.frombuffer(b,np.uint8).reshape(-1,180,320).astype(np.float32)
a=le(f'{n}-abertura-1080p.mp4');d=np.abs(np.diff(a,axis=0)).mean((1,2));m=a.mean((1,2));ok=len(a)==230+3*NQ
def clar(i):
    e=i[0];s=0;k=[]
    for t,v in enumerate(i):
        if s>=0 and v>e:e=v;s=1
        elif s<=0 and v<e:e=v;s=-1
        elif abs(v-e)>=20:e=v;k.append(t);s=-s
    return k
k=clar(m);pior=max([sum(1 for y in k if x<=y<x+30) for x in k] or [0])
print(f"{n:8s} quadros {len(a)} {'OK' if ok else 'ERRADO'} | "+' '.join(f"{r} {d[j-1]:.2f}(viz {np.r_[d[j-5:j-1],d[j:j+4]].mean():.2f})" for r,j in(('abre',180),('volta',180+NQ),('fecha',180+3*NQ)))+f" | ini {m[0]:.1f} fim {m[-1]:.1f} | maior passo no laco {d[181:179+NQ].max():.2f} med {np.median(d[181:179+NQ]):.2f} | inversoes fortes/s {pior}")
