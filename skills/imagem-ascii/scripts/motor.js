// Motor ASCII. Todo quadro é função pura de (receita, tempo): sem Math.random, sem fonte do sistema, sem rede.
// o = {w,h,d,camadas:[{tipo,forca,vel}],particulas,quantidade,mouse,entrada,rolagem}
// d = 4 bytes por ponto: r, g, b e marcas (bits 0-6 = camadas de efeito, bit 7 = transparente)
const ASCII=(()=>{
  const S=8;
  // letras em mapa de bits 8x8, da mais vazia para a mais cheia:  . - : = + x o * % @ #
  const LETRAS=['0000000000000000','0000000000181800','000000007E000000','0018180000181800','00007E007E000000','0018187E18180000','00663C183C660000','003C6666663C0000','005A3C7E3C5A0000','00E6EC18306ECE00','003C66DEDEC07C00','0066FF6666FF6600'];
  const M=LETRAS.map(l=>Uint8Array.from({length:64},(_,i)=>parseInt(l.substr((i>>3)*2,2),16)>>(7-(i&7))&1));
  const h=n=>{n=Math.imul(n^n>>>16,0x45d9f3b);n=Math.imul(n^n>>>16,0x45d9f3b);return((n^n>>>16)>>>0)/4294967296};
  const sen=Math.sin;
  // c: dx,dy = de onde puxar a cor; luz = multiplicador; branco = reflexo 0..1
  const EFEITOS={
    vento(c,x,y,t,F){c.dx+=(sen(t*1.7+y*.11+x*.04)+.5*sen(t*3.1+x*.3+y*.2))*1.3*F;c.dy+=sen(t*1.3+x*.13)*.6*F},
    agua(c,x,y,t,F){c.dx+=(sen(y*.9+t*2)*1.2+sen(y*.31-t*1.3))*F;const g=sen(x*.35+y*2.1+t*1.8)*sen(x*.17-y*1.3-t*1.1);if(g>.8)c.branco=(g-.8)*2*Math.min(1,F)},
    brilho(c,x,y,t,F){c.luz+=(sen(t*2+h(y*4096+x)*2.5)*.28+.12)*F},
    fumaca(c,x,y,t,F){c.dx+=sen(y*.25+t*1.6)*1.8*F;c.dy+=(1+sen(y*.18+x*.07+t*2.2))*1.4*F;c.luz+=sen(y*.3+t*2.4)*.15*F},
    piscar(c,x,y,t,F){if(h(Math.floor(t*4)+77)<.3)c.luz*=Math.max(0,1-.5*F)},
    pulsar(c,x,y,t,F){c.luz+=sen(t*2)*.25*F},
    flutuar(c,x,y,t,F){c.dy+=sen(t*1.5)*2*F},
  };
  const CORES={neve:[255,255,255],chuva:[170,205,255],folhas:[240,150,50],vagalumes:[225,255,120]};
  function particulas(o,t){
    const P=new Map(),W=o.w,H=o.h,p=o.particulas;if(!CORES[p])return P;
    for(let i=0,n=Math.round(W*.7*(o.quantidade??1));i<n;i++){
      const a=h(i+1),b=h(i+5000),v=.5+h(i+9000);let x,y,f=.9;
      if(p==='neve'){x=a*W+sen(t*.8+i)*4;y=b*H+t*v*9}
      if(p==='chuva'){x=a*W+t*8;y=b*H+t*(50+v*30);f=.55}
      if(p==='folhas'){if(i%3)continue;x=a*W+sen(t*1.4+i)*7+t*4;y=b*H+t*v*8}
      if(p==='vagalumes'){if(i%2)continue;x=a*W+sen(t*.4+i)*8;y=b*H+sen(t*.5+i*2)*6;f=Math.max(0,sen(t*1.7+i*3))}
      x=(Math.floor(x)%W+W)%W;y=(Math.floor(y)%H+H)%H;P.set(y*W+x,f);
      if(p==='chuva'&&y)P.set((y-1)*W+x,f*.6);if(p==='folhas'&&x<W-1)P.set(y*W+x+1,f*.7);
    }
    return P;
  }
  // desenha um quadro em px (Uint32, w*8 por h*8). some: 0 = inteira, 1 = desfeita
  function quadro(o,t,px,mx=-999,my=-999,some=0){
    const W=o.w,H=o.h,d=o.d,P=particulas(o,t),cor=CORES[o.particulas],raio=W*.11,c={};
    for(let y=0;y<H;y++)for(let x=0;x<W;x++){
      const n=y*W+x,e=d[n*4+3]&127;c.dx=c.dy=c.branco=0;c.luz=1;
      for(let k=0;k<o.camadas.length;k++)if(e>>k&1){const a=o.camadas[k];EFEITOS[a.tipo](c,x,y,t*a.vel,a.forca)}
      const q=Math.hypot(x-mx,y-my),perto=q<raio;
      if(perto){const k=1-q/raio;c.dx-=(x-mx)/(q||1)*k*4;c.dy-=(y-my)/(q||1)*k*4;c.luz+=k*.5}
      const X=Math.max(0,Math.min(W-1,Math.round(x+c.dx))),Y=Math.max(0,Math.min(H-1,Math.round(y+c.dy)));
      let i=(Y*W+X)*4;if(!perto&&(d[i+3]&127)!==e)i=n*4; // efeito não puxa cor de fora da própria região
      let nada=d[i+3]&128,r=d[i]*c.luz,g=d[i+1]*c.luz,b=d[i+2]*c.luz;
      if(c.branco){r+=(255-r)*c.branco;g+=(255-g)*c.branco;b+=(255-b)*c.branco}
      const p=P.get(n);
      if(p){if(nada){r=cor[0]*p;g=cor[1]*p;b=cor[2]*p;nada=0}else{r+=(cor[0]-r)*p;g+=(cor[1]-g)*p;b+=(cor[2]-b)*p}}
      if(o.pinta&&e){const z=e&1?[90,230,90]:e&2?[60,150,255]:[255,210,60];r=r*.55+z[0]*.45;g=g*.55+z[1]*.45;b=b*.55+z[2]*.45}
      if(some>0&&h(n+31)<some)nada=1;
      const l=Math.max(0,Math.min(1,(.3*r+.59*g+.11*b)/255)),m=M[Math.max(1,Math.min(M.length-1,Math.floor(Math.pow(l,.8)*M.length)))];
      const tinta=k=>(0xff000000|Math.min(255,b*k)<<16|Math.min(255,g*k)<<8|Math.min(255,r*k))>>>0,claro=nada?0:tinta(1.2),fundo=nada?0:tinta(.42);
      for(let v=0;v<S;v++)for(let u=0,z=(y*S+v)*W*S+x*S;u<S;u++)px[z+u]=m[v*S+u]?claro:fundo;
    }
  }
  function monta(cv,o){
    const cx=cv.getContext('2d'),parado=matchMedia('(prefers-reduced-motion: reduce)').matches;
    let out,px,W,H,t=0,feito=-1,prev=0,vis=true,mx=-999,my=-999;
    const pinta=()=>{
      if(W!==o.w||H!==o.h){W=o.w;H=o.h;cv.width=W*S;cv.height=H*S;out=cx.createImageData(W*S,H*S);px=new Uint32Array(out.data.buffer)}
      let some=0;if(!parado){if(o.entrada)some=Math.max(0,1-t/1.2);if(o.rolagem){const b=cv.getBoundingClientRect();some=Math.max(some,Math.min(1,-b.top/b.height*1.3))}}
      quadro(o,Math.floor(t*30)/30,px,mx,my,some);cx.putImageData(out,0,0)};
    cv.addEventListener('pointermove',e=>{if(!o.mouse||o.pinta)return;const b=cv.getBoundingClientRect();mx=(e.clientX-b.left)/b.width*W;my=(e.clientY-b.top)/b.height*H});
    cv.addEventListener('pointerleave',()=>{mx=my=-999});
    new IntersectionObserver(a=>{vis=a[a.length-1].isIntersecting}).observe(cv);
    const loop=n=>{if(!parado||o.editor)requestAnimationFrame(loop);if(!vis||n-prev<32)return;if(!parado&&prev)t+=Math.min(.1,(n-prev)/1000);prev=n;pinta()};
    pinta();requestAnimationFrame(loop);
  }
  return{quadro,monta,EFEITOS:Object.keys(EFEITOS),PARTICULAS:Object.keys(CORES),M,S};
})();
if(typeof module!=='undefined')module.exports=ASCII;
