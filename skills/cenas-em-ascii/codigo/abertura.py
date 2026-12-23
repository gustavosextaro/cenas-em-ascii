"""Gera a abertura (6 s) e a saída (50 quadros) e junta: abertura + 3 voltas do laço + saída.
  python abertura.py teste dragao|beco|farol     python abertura.py video dragao|beco|farol"""
import sys,os,subprocess,importlib
from multiprocessing import Pool
def faz(a):
    nome,tipo,x=a;M=importlib.import_module(nome)
    if tipo=='q':return M._q((x,1920,f'i_{nome}{x}.png')) if nome=='dragao' else (M._q if nome=='beco' else M._um)((x,5,f'i_{nome}{x}.png'))
    n,i,j=x;return M._v((n,i,j,3840)) if nome=='dragao' else (M._v if nome=='beco' else M._tr)((n,i,j,10))
if __name__=='__main__':
    m,nome=sys.argv[1:3]
    with Pool(10) as p:
        if m=='teste':p.map(faz,[(nome,'q',10000+i) for i in(15,40,70,100,130,160)])
        else:
            T=p.map(faz,[(nome,'v',(20+k,10000+a,10000+a+20)) for k,a in enumerate(range(0,180,20))]+[(nome,'v',(29,20000,20050))],chunksize=1)
            for res in('4k',):
                open('_a.txt','w').write(''.join(f"file '{x}'\n" for x in T[:9]+[f'{nome}-4k.mp4']*3+T[9:]))
                subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i','_a.txt','-c','copy','-movflags','+faststart',f'{nome}-abertura-4k.mp4'],check=True)
            open('_a.txt','w').write(''.join(f"file '{x}'\n" for x in T[:9]));subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i','_a.txt','-c','copy',f'{nome}-so-abertura.mp4'],check=True)
            for x in T+['_a.txt']:os.remove(x)
