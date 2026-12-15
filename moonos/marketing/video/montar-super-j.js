// Video vertical «Super + J» (TikTok, 1080×1920, 10,4 s), con la música del video de referencia y sin voz.
//
// Pedido del dueño (15 de diciembre de 2026): Luna y Eclipse tienen un solo atajo, Super + J, que abre la cajita
// con brillo. Video al estilo del anuncio que mandó. En la entrevista eligió: las teclas Super + J, escribirle algo
// y hablarle con el 🎙; imágenes mezcladas (reales y diseñadas); la música del video, sin voz; vertical.
// La v1 «se veía muy básica, solo mostraba una cosa»: la v2 muestra varias cosas que de verdad hace la cajita,
// cada una con su ángulo de cámara y su efecto, la burbuja de voz y un final con el logo.
//
//  Real: el escritorio (cuadro de la grabación de MoonOS en la VM, arranque-real/dock.mp4); la cajita (cuadros de
//        moonos-luna-rapida dibujados por la propia app con capturar-luna-rapida.py, con las respuestas de verdad
//        de Luna: volumen, Turbo y captura); la ventana de Turbo y la burbuja de voz de Luna (sus capturas de prueba).
//  Diseñado: las teclas en 3D, los textos, los movimientos de cámara, el aviso del volumen, el destello de la
//        captura, el cursor y el final. La respuesta de Eclipse es un ejemplo (aquí no hay IA encendida).
//
// Uso: node montar-super-j.js <carpeta-cuadros> <carpeta-fotos> <musica.wav> <salida.mp4>
//      node montar-super-j.js <carpeta-cuadros> <carpeta-fotos> --bocetos <carpeta> [t1,t2,…]
//  <carpeta-cuadros>: 00000.jpg… (1920×1080, 30 por segundo): 0–2 s se abre la cajita y después 4 pedidos de 1,9 s.
//  <carpeta-fotos>:   turbo.png, burbuja0.png (Luna esperando), burbuja.png (Luna respondiendo), logo.png.
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const args = process.argv.slice(2);
const BOCETOS = args[2] === '--bocetos';
const [REAL, FOTOS, AUDIO, SALIDA] = BOCETOS ? [args[0], args[1], null, args[3]] : args;
if (!SALIDA) { console.error('Uso: node montar-super-j.js <cuadros> <fotos> <musica> <salida.mp4> | <cuadros> <fotos> --bocetos <carpeta> [t,…]'); process.exit(2); }
const W = 1080, H = 1920, FPS = +(process.env.FPS || 60), DUR = 10.4;
const N_REAL = fs.readdirSync(REAL).filter(f => f.endsWith('.jpg')).length;
const url = f => 'file://' + path.resolve(FOTOS, f);
// Escenas (segundos del video) y qué trozo de la captura de la app usa cada una (segundos de la captura)
const E = [
  { id: 'teclas',  a: 0.0, b: 1.05 },
  { id: 'abre',    a: 1.05, b: 2.3, cap: [0.0, 2.0],  t1: 'Super + J', t2: 'abre a Luna y Eclipse' },
  { id: 'volumen', a: 2.3, b: 4.0, cap: [2.0, 3.9],   t1: 'Controla tu PC', t2: '«sube el volumen»' },
  { id: 'turbo',   a: 4.0, b: 5.7, cap: [3.9, 5.8],   t1: 'Te ayuda a jugar', t2: '«activa el modo turbo»' },
  { id: 'captura', a: 5.7, b: 7.1, cap: [5.8, 7.7],   t1: 'Hace lo que pidas', t2: '«toma una captura»' },
  { id: 'fps',     a: 7.1, b: 8.6, cap: [7.7, 9.6],   t1: 'Responde con IA', t2: 'Eclipse te explica' },
  { id: 'voz',     a: 8.6, b: DUR + 0.2,                t1: 'O háblale', t2: 'con el micrófono' },
  // sin final con el logo (lo pidió el dueño): el video termina en la burbuja de voz
  { id: 'fin',     a: DUR + 1, b: DUR + 2 },
];

const HTML = `<!doctype html><html><head><meta charset="utf-8"><style>
* { margin: 0; padding: 0; box-sizing: border-box; }
html { background: #000; }
body { width: ${W}px; height: ${H}px; overflow: hidden; background: #07060f; font-family: 'Inter', sans-serif; color: #f1eefc; }
canvas { position: absolute; inset: 0; }
.capa { position: absolute; inset: 0; }
.teclas { position: absolute; left: 0; right: 0; top: 50%; height: 260px; margin-top: -130px; display: flex; gap: 46px;
  justify-content: center; align-items: center; perspective: 1200px; }
.tecla { position: relative; height: 230px; border-radius: 42px; }
.tecla .cara { position: absolute; inset: 0; border-radius: 42px; display: flex; align-items: center; justify-content: center;
  background: linear-gradient(180deg, #2b2650 0%, #1a1734 100%); border: 2px solid rgba(190,175,255,.35); font-weight: 800;
  font-size: 74px; letter-spacing: -1px; color: #efeaff; }
.tecla .base { position: absolute; left: 0; right: 0; top: 22px; bottom: -22px; border-radius: 42px; background: #0d0b1f;
  box-shadow: 0 30px 60px rgba(0,0,0,.6); }
#tsuper { width: 420px; } #tj { width: 230px; }
.mas { font-size: 90px; font-weight: 300; color: rgba(220,210,255,.7); }
#aro { position: absolute; left: 50%; top: 50%; border-radius: 50%; filter: blur(40px);
  background: conic-gradient(from 0deg, #8b6cff, #4fd1ff, #43e6a8, #ffb86b, #ff6fb5, #8b6cff); opacity: 0; }
#escena { perspective: 2200px; overflow: hidden; }
#mundo { position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; transform-origin: 0 0; overflow: hidden;
  box-shadow: 0 60px 160px rgba(0,0,0,.8), 0 0 0 2px rgba(200,190,255,.2); }
#mundo img { width: 1920px; height: 1080px; display: block; }
#marco { position: absolute; inset: 0; pointer-events: none; opacity: 0;
  box-shadow: inset 0 0 90px 10px rgba(139,108,255,.55), inset 0 0 220px 30px rgba(79,209,255,.18); }
.vidrio { position: absolute; background: rgba(24,20,48,.74); border: 2px solid rgba(200,185,255,.3); backdrop-filter: blur(26px);
  box-shadow: 0 40px 100px rgba(0,0,0,.55), inset 0 2px 0 rgba(255,255,255,.12); opacity: 0; }
#vol { left: 140px; right: 140px; top: 1430px; height: 150px; border-radius: 75px; display: flex; align-items: center; gap: 30px; padding: 0 46px; }
#vol svg { width: 70px; height: 70px; flex: none; }
#vol .riel { flex: 1; height: 22px; border-radius: 11px; background: rgba(255,255,255,.14); overflow: hidden; }
#vol .lleno { height: 100%; width: 50%; border-radius: 11px; background: linear-gradient(90deg, #8b6cff, #c9bcff); box-shadow: 0 0 24px rgba(160,140,255,.8); }
#vol b { font-size: 46px; font-weight: 700; width: 120px; text-align: right; }
#turbo { position: absolute; left: 50%; top: 1210px; width: 820px; height: 700px; margin-left: -410px; border-radius: 28px; overflow: hidden;
  box-shadow: 0 50px 140px rgba(0,0,0,.7), 0 0 0 2px rgba(190,175,255,.35), 0 0 120px rgba(139,108,255,.35); opacity: 0; transform-origin: 50% 0; }
#turbo img { width: 100%; display: block; }
#flash { background: #fff; opacity: 0; }
#miniatura { position: absolute; width: 1920px; height: 1080px; transform-origin: 0 0; border-radius: 30px; overflow: hidden; opacity: 0;
  border: 10px solid #fff; box-shadow: 0 40px 120px rgba(0,0,0,.6); }
#miniatura img { width: 100%; height: 100%; display: block; }
#chip { left: 50%; top: 1340px; height: 96px; margin-left: -190px; width: 380px; border-radius: 48px; display: flex; align-items: center;
  justify-content: center; gap: 18px; font-size: 42px; font-weight: 700; }
#chip i { font-style: normal; color: #ffd27a; text-shadow: 0 0 20px rgba(255,210,122,.9); }
#cursor { position: absolute; left: 0; top: 0; width: 22px; height: 32px; opacity: 0; transform-origin: 0 0; }
#onda { position: absolute; border-radius: 50%; border: 3px solid rgba(255,255,255,.9); opacity: 0; }
#burbuja { position: absolute; left: 50%; top: 50%; width: 760px; height: 215px; margin: -107px 0 0 -380px; opacity: 0;
  filter: drop-shadow(0 40px 80px rgba(0,0,0,.6)) drop-shadow(0 0 60px rgba(139,108,255,.45)); }
#burbuja img { position: absolute; left: 0; top: 0; width: 760px; }
#barras { position: absolute; left: 50%; top: 50%; margin: 170px 0 0 -230px; width: 460px; height: 120px; display: flex; gap: 12px;
  align-items: center; justify-content: center; opacity: 0; }
#barras i { display: block; width: 14px; border-radius: 7px; background: linear-gradient(180deg, #d9d0ff, #8b6cff); }
#fin { display: flex; flex-direction: column; align-items: center; justify-content: center; opacity: 0; }
#fin img { width: 260px; height: 260px; filter: drop-shadow(0 0 60px rgba(170,150,255,.7)); }
#fin .grande { margin-top: 50px; font-size: 120px; font-weight: 800; letter-spacing: -3px; }
#fin .web { margin-top: 26px; font-size: 44px; font-weight: 500; color: rgba(225,218,255,.75); }
#titulo { position: absolute; left: 50px; right: 50px; top: 210px; text-align: center; font-size: 88px; font-weight: 800;
  letter-spacing: -2px; line-height: 1.05; text-shadow: 0 6px 30px rgba(0,0,0,.6); }
#sub { position: absolute; left: 60px; right: 60px; top: 325px; text-align: center; font-size: 46px; font-weight: 500;
  color: rgba(225,218,255,.8); }
#velo { background: #000; opacity: 0; }
canvas#grano { opacity: .07; mix-blend-mode: overlay; }
</style></head><body>
<canvas id="fondo" width="${W}" height="${H}"></canvas>
<div class="capa" id="escena"><div id="mundo"><img id="real"></div></div>
<div class="capa" id="marco"></div>
<div id="aro"></div>
<div class="teclas" id="teclas"><div class="tecla" id="tsuper"><div class="base"></div><div class="cara">Super</div></div>
  <div class="mas" id="mas">+</div><div class="tecla" id="tj"><div class="base"></div><div class="cara">J</div></div></div>
<div class="vidrio" id="vol"><svg viewBox="0 0 24 24" fill="none" stroke="#efeaff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
  <path d="M11 5L6 9H2v6h4l5 4z" fill="#efeaff"/><path d="M15.5 8.5a5 5 0 010 7"/><path d="M18.5 5.5a9 9 0 010 13"/></svg>
  <div class="riel"><div class="lleno" id="lleno"></div></div><b id="pct">50%</b></div>
<div id="turbo"><img src="${url('turbo.png')}"></div>
<div id="miniatura"><img id="mini"></div>
<div class="capa" id="flash"></div>
<div class="vidrio" id="chip"><i>✦</i> Eclipse</div>
<svg id="cursor" viewBox="0 0 22 32"><path d="M2 2 L2 26 L8 20 L12 30 L16 28 L12 19 L20 19 Z" fill="#fff" stroke="#111" stroke-width="2" stroke-linejoin="round"/></svg>
<div id="onda"></div>
<div id="burbuja"><img id="b0" src="${url('burbuja0.png')}"><img id="b1" src="${url('burbuja.png')}"></div>
<div id="barras"></div>
<div class="capa" id="fin"><img src="${url('logo.png')}"><div class="grande">Super + J</div><div class="web">moonoslinux.com</div></div>
<div id="titulo"></div><div id="sub"></div>
<canvas id="grano" width="540" height="960"></canvas>
<div class="capa" id="velo"></div>
<script>
const W=${W}, H=${H}, E=${JSON.stringify(E)}, DUR=${DUR}, N=${N_REAL}, REAL=${JSON.stringify('file://' + path.resolve(REAL) + '/')};
const $=id=>document.getElementById(id);
const cl=x=>Math.max(0,Math.min(1,x)), su=x=>{x=cl(x);return x*x*x*(x*(6*x-15)+10)}, sa=x=>{x=cl(x);return 1-Math.pow(1-x,3)};
const tr=(t,a,b)=>su((t-a)/(b-a)), mix=(a,b,k)=>a+(b-a)*k, esc=id=>E.find(e=>e.id===id);
for(let i=0;i<15;i++) $('barras').appendChild(document.createElement('i'));
const fc=$('fondo').getContext('2d'), gc=$('grano').getContext('2d');
function fondo(t){
  fc.fillStyle='#07060f'; fc.fillRect(0,0,W,H);
  for(const [x,y,r,c,a] of [[.2,.25,.7,'139,108,255',.30],[.85,.7,.8,'79,209,255',.16],[.5,.95,.6,'255,111,181',.12]]){
    const X=W*x+Math.sin(t*.35+x*9)*90, Y=H*y+Math.cos(t*.3+y*7)*90, R=W*r;
    const g=fc.createRadialGradient(X,Y,0,X,Y,R); g.addColorStop(0,'rgba('+c+','+a+')'); g.addColorStop(1,'rgba('+c+',0)');
    fc.fillStyle=g; fc.fillRect(0,0,W,H);
  }
  fc.fillStyle='rgba(200,190,255,.06)';
  for(let y=30;y<H;y+=44) for(let x=(y/44%2)*22+20;x<W;x+=44) fc.fillRect(x,y,2,2);
}
function grano(t){ const d=gc.createImageData(540,960); let s=Math.floor(t*60)*9301+49297;
  for(let i=0;i<d.data.length;i+=4){ s=(s*1103515245+12345)&0x7fffffff; const v=s%255; d.data[i]=d.data[i+1]=d.data[i+2]=v; d.data[i+3]=255; }
  gc.putImageData(d,0,0); }
// Ángulo de cámara de cada escena (s = zoom, cx/cy = punto de la pantalla real que queda al centro, ry/rx/rz = giro)
const CAM = {
  abre0:   {s:.50, cx:960,  cy:540, ry:28, rx:14, rz:-4, y:.52},
  abre:    {s:.86, cx:1300, cy:420, ry:-8, rx:6,  rz:0,  y:.50},
  volumen: {s:2.2, cx:1690, cy:120, ry:-12,rx:4,  rz:-2, y:.50},
  turbo:   {s:1.55,cx:1600, cy:180, ry:14, rx:8,  rz:2,  y:.36},
  captura: {s:2.6, cx:1704, cy:100, ry:0,  rx:16, rz:0,  y:.48},
  fps:     {s:2.3, cx:1704, cy:130, ry:-6, rx:-6, rz:-3, y:.53},
  voz:     {s:3.2, cx:1800, cy:90,  ry:0,  rx:0,  rz:0,  y:.47},
};
const ORDEN=['abre','volumen','turbo','captura','fps','voz'];
function camara(t){
  // dentro de cada escena la cámara se mueve un poco; entre escenas, un paso rápido y suave
  let a=CAM.abre0, b=CAM.abre, k=tr(t,esc('abre').a,esc('abre').b);
  for(let i=1;i<ORDEN.length;i++){ const e=esc(ORDEN[i]); if(t>=e.a-0.35){ a=CAM[ORDEN[i-1]]; b=CAM[ORDEN[i]]; k=tr(t,e.a-0.35,e.a+0.15); } }
  const c={}; for(const p of ['cx','cy','ry','rx','rz','y']) c[p]=mix(a[p],b[p],k);
  c.s=Math.exp(mix(Math.log(a.s),Math.log(b.s),k));
  const salto=Math.sin(Math.PI*k)*(k>0&&k<1?1:0);  // en el paso, desenfoque de movimiento
  c.s*=1+0.015*Math.sin(t*1.3); c.ry+=Math.sin(t*.9)*1.5;
  return {...c, x:W/2-c.cx*c.s, y:H*c.y-c.cy*c.s, mov:salto};
}
let ultimo=-1;
function capDe(t){
  for(const e of E){ if(e.cap && t>=e.a && t<e.b) return mix(e.cap[0],e.cap[1],(t-e.a)/(e.b-e.a)); }
  return t<E[1].a ? 0 : E[5].cap[1];
}
function texto(t){
  let x='',y='',op=0;
  for(const e of E){ if(!e.t1) continue; if(t>=e.a-0.05&&t<e.b+0.1){ x=e.t1; y=e.t2; op=tr(t,e.a+0.05,e.a+0.4)*(1-tr(t,e.b-0.2,e.b+0.05)); } }
  $('titulo').textContent=x; $('sub').textContent=y;
  $('titulo').style.opacity=op; $('sub').style.opacity=op*.95;
  $('titulo').style.transform='translateY('+((1-op)*30)+'px) scale('+(0.94+0.06*op)+')'; $('titulo').style.filter='blur('+((1-op)*12)+'px)';
  $('sub').style.transform='translateY('+((1-op)*40)+'px)';
}
async function pintar(t){
  fondo(t); grano(t);
  // ---- las teclas
  const e1=esc('abre');
  $('teclas').style.opacity=1-tr(t,e1.a-0.1,e1.a+0.2);
  const ks=sa(t/0.45), kj=sa((t-0.12)/0.45), ps=t>0.38?1:0, pj=t>0.62?1:0;
  const tecla=(el,k,p,rot)=>{ el.style.opacity=k; el.style.transform='translateY('+((1-k)*260+p*18)+'px) rotateX('+(18-12*k)+'deg) rotateY('+rot*(1-k)+'deg) scale('+(0.85+0.15*k)+')';
    const c=el.querySelector('.cara'); c.style.transform='translateY('+p*16+'px)';
    c.style.boxShadow='inset 0 3px 0 rgba(255,255,255,.18), inset 0 -10px 24px rgba(0,0,0,.45), 0 0 '+(p*70)+'px rgba(160,140,255,'+(p*.75)+')';
    c.style.borderColor='rgba('+(190+65*p)+','+(175+60*p)+',255,'+(.35+.5*p)+')'; };
  tecla($('tsuper'),ks,ps,-20); tecla($('tj'),kj,pj,20); $('mas').style.opacity=kj*.9;
  const ka=tr(t,0.62,e1.a+0.4), r=mix(120,2700,sa(ka)), aro=$('aro');
  aro.style.width=aro.style.height=r+'px'; aro.style.marginLeft=aro.style.marginTop=(-r/2)+'px';
  aro.style.transform='rotate('+(t*90)+'deg)'; aro.style.opacity=t<0.62?0:.9*(1-tr(t,e1.a,e1.a+0.6));
  // ---- el escritorio real con la cajita
  const fin=esc('fin'), voz=esc('voz');
  const vis=tr(t,e1.a-0.1,e1.a+0.35)*(1-tr(t,fin.a-0.2,fin.a+0.3));
  $('escena').style.opacity=vis; $('marco').style.opacity=vis*0.8*(0.75+0.25*Math.sin(t*3));
  if(vis>0){
    const n=Math.max(0,Math.min(N-1,Math.round(capDe(t)*30)));
    if(n!==ultimo){ const im=$('real'); im.src=REAL+String(n).padStart(5,'0')+'.jpg'; await im.decode(); ultimo=n; }
    const c=camara(t), m=$('mundo');
    m.style.transform='translate('+c.x+'px,'+c.y+'px) scale('+c.s+') rotateY('+c.ry+'deg) rotateX('+c.rx+'deg) rotateZ('+c.rz+'deg)';
    m.style.borderRadius=(30/c.s)+'px';
    m.style.filter='brightness('+(0.8+0.2*tr(t,e1.a,e1.a+0.8))+') blur('+(c.mov*6 + 16*tr(t,voz.a+0.55,voz.a+0.9))+'px)';
  }
  // ---- volumen: el aviso se llena de 50 a 60 %
  const ev=esc('volumen'), kv=tr(t,ev.a+1.05,ev.a+1.35)*(1-tr(t,ev.b-0.2,ev.b+0.1)), vol=$('vol');
  vol.style.opacity=kv; vol.style.transform='translateY('+((1-kv)*80)+'px) scale('+(0.92+0.08*kv)+')';
  const pct=Math.round(mix(50,60,tr(t,ev.a+1.2,ev.a+1.6))); $('lleno').style.width=pct+'%'; $('pct').textContent=pct+'%';
  // ---- turbo: se abre la ventana real de Turbo, en 3D
  const et=esc('turbo'), kt=tr(t,et.a+0.95,et.a+1.35)*(1-tr(t,et.b-0.15,et.b+0.15)), tu=$('turbo');
  tu.style.opacity=kt; tu.style.transform='translateY('+((1-kt)*220)+'px) perspective(1600px) rotateX('+(20*(1-kt)+6)+'deg) rotateY('+(-10+Math.sin(t)*3)+'deg) scale('+(0.8+0.12*kt)+')';
  // ---- captura: destello y la foto que se achica a la esquina
  const ec=esc('captura'), tc=ec.a+0.95;
  $('flash').style.opacity=0.85*Math.exp(-Math.pow((t-tc)/0.06,2))*(t>tc-0.2?1:0);
  const km=tr(t,tc,tc+0.5), mi=$('miniatura');
  if(t>tc && t<ec.b+0.1){ if(!$('mini').src) $('mini').src=REAL+'00000.jpg';
    $('mini').src=$('real').src;
    const s0=W/1920, s1=0.2; const s=mix(s0,s1,km);
    mi.style.opacity=1-tr(t,ec.b-0.15,ec.b+0.1);
    mi.style.transform='translate('+mix(0,W-1920*s1-50,km)+'px,'+mix(H*.4,H-1080*s1-190,km)+'px) scale('+s+') rotate('+(-4*km)+'deg)';
  } else mi.style.opacity=0;
  // ---- Eclipse
  const ef=esc('fps'), kf=tr(t,ef.a+0.95,ef.a+1.2)*(1-tr(t,ef.b-0.15,ef.b+0.1)), ch=$('chip');
  ch.style.opacity=kf; ch.style.transform='translateY('+((1-kf)*50)+'px) scale('+(0.9+0.1*kf)+')';
  // ---- voz: cursor toca el 🎙 y aparece la burbuja de Luna (la de verdad)
  const toque=voz.a+0.45, c2=camara(t);
  const mx=c2.x+1880*c2.s, my=c2.y+59*c2.s, kc=tr(t,voz.a,toque);
  const cur=$('cursor'); cur.style.opacity=(t>voz.a-0.05&&t<voz.a+0.75)?1:0;
  const apr=Math.exp(-Math.pow((t-toque)/0.06,2));
  cur.style.transform='translate('+mix(mx+260,mx,kc)+'px,'+mix(my+300,my,kc)+'px) scale('+(2.4-0.4*apr)+')';
  const ko=(t-toque)/0.55, on=$('onda');
  if(ko>0&&ko<1){ const R=mix(40,320,sa(ko)); on.style.opacity=1-ko; on.style.width=on.style.height=R+'px'; on.style.left=(mx-R/2)+'px'; on.style.top=(my-R/2)+'px'; }
  else on.style.opacity=0;
  const kb=tr(t,voz.a+0.55,voz.a+0.85)*(1-tr(t,voz.b-0.15,voz.b+0.15)), bu=$('burbuja');
  bu.style.opacity=kb; bu.style.transform='scale('+(1.3+0.06*kb)+') translateY('+((1-kb)*60)+'px)';
  const resp=tr(t,voz.a+1.0,voz.a+1.15); $('b0').style.opacity=1-resp; $('b1').style.opacity=resp;
  $('barras').style.opacity=kb*(1-resp);
  [...$('barras').children].forEach((b,i)=>{ const v=Math.sin(t*9+i*0.7)*Math.sin(t*3.3+i*1.9); b.style.height=(18+92*Math.abs(v))+'px'; });
  // ---- final
  const kfin=tr(t,fin.a,fin.a+0.5), f=$('fin');
  f.style.opacity=kfin; f.style.transform='scale('+(0.92+0.08*sa((t-fin.a)/0.8))+')';
  f.style.filter='blur('+((1-kfin)*14)+'px)';
  texto(t);
  $('velo').style.opacity=tr(t,DUR-0.5,DUR);
}
window.pintar=pintar;
</script></body></html>`;

(async () => {
  const dir = BOCETOS ? SALIDA : path.dirname(path.resolve(SALIDA));
  if (BOCETOS) fs.mkdirSync(SALIDA, { recursive: true });
  const html = path.join(dir, '.super-j.html');
  fs.writeFileSync(html, HTML);
  const navegador = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const pagina = await navegador.newPage({ viewport: { width: W, height: H } });
  await pagina.goto('file://' + html, { waitUntil: 'load' });
  await pagina.evaluate(() => document.fonts.ready);
  if (BOCETOS) {
    const tiempos = (args[4] || '0.5,1.6,3.6,5.3,6.8,8.2,9.6,10.5').split(',').map(Number);
    for (const t of tiempos) {
      await pagina.evaluate(t => pintar(t), t);
      await pagina.screenshot({ path: path.join(SALIDA, 'boceto-' + t.toFixed(2) + '.jpg'), type: 'jpeg', quality: 85 });
    }
    await navegador.close(); fs.unlinkSync(html); return;
  }
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-', '-i', AUDIO,
    '-map', '0:v', '-map', '1:a', '-af', 'apad,afade=t=out:st=' + (DUR - 0.8) + ':d=0.8', '-t', String(DUR),
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', SALIDA],
    { stdio: ['pipe', 'inherit', 'inherit'] });
  const total = Math.round(DUR * FPS);
  for (let i = 0; i < total; i++) {
    await pagina.evaluate(t => pintar(t), i / FPS);
    const cuadro = await pagina.screenshot({ type: 'jpeg', quality: 93 });
    if (!ff.stdin.write(cuadro)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await new Promise((r, j) => ff.on('close', c => (c === 0 ? r() : j(new Error('ffmpeg ' + c)))));
  fs.unlinkSync(html);
  await navegador.close();
})();
