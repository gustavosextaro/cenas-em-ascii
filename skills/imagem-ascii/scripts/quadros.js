// uso: node quadros.js dados.json t1 t2 ... -> RGBA cru de cada quadro no stdout. "info" lista os efeitos.
const A=require('./motor.js'),fs=require('fs'),[f,...ts]=process.argv.slice(2);
if(f==='info')console.log(JSON.stringify({efeitos:A.EFEITOS,particulas:A.PARTICULAS,cheio:A.M.map(m=>m.reduce((a,b)=>a+b,0))}));
else{const o=JSON.parse(fs.readFileSync(f,'utf8'));o.d=Uint8Array.from(Buffer.from(o.d,'base64'));
for(const t of ts){const p=new Uint32Array(o.w*o.h*64);A.quadro(o,+t,p);fs.writeSync(1,Buffer.from(p.buffer))}}
