// Video vertical «Super + J» (TikTok, 1080×1920, 10,2 s), con la música del video de referencia y sin voz.
//
// Pedido del dueño (15 de diciembre de 2026): desde ahora Luna y Eclipse tienen un solo atajo, Super + J, que abre
// la cajita con brillo. Video al estilo del anuncio que mandó (acercamientos suaves de una cajita sobre el
// escritorio, fondo oscuro), mezclando lo real con lo diseñado. En la entrevista eligió: mostrar las teclas
// Super + J, escribirle «¿Cómo subo el FPS?» y hablarle con el 🎙; imágenes mezcladas; la música del video, sin voz;
// vertical.
//
//  - Real: el escritorio es un cuadro de la grabación de MoonOS en la máquina virtual (arranque-real/dock.mp4) y
//    la cajita son cuadros de moonos-luna-rapida de verdad, dibujados por la propia app (pantalla offscreen,
//    reloj controlado), con la pregunta escrita letra por letra.
//  - Diseñado: las teclas en 3D, los textos, el cursor, el toque al micrófono y la pastilla «Escuchando…».
//
// Uso: node montar-super-j.js <carpeta-cuadros-reales> <musica.wav> <salida.mp4>
//      node montar-super-j.js <carpeta-cuadros-reales> --bocetos <carpeta> [t1,t2,…]
// La carpeta tiene 00000.jpg… (1920×1080, 30 por segundo de la app): 0–2,1 s se abre, 2,1–3,3 escribe,
// 3,3–4,3 piensa y desde 4,3 responde.
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const args = process.argv.slice(2);
const BOCETOS = args[1] === '--bocetos';
const [REAL, AUDIO, SALIDA] = BOCETOS ? [args[0], null, args[2]] : args;
if (!SALIDA) { console.error('Uso: node montar-super-j.js <cuadros> <musica> <salida.mp4> | <cuadros> --bocetos <carpeta> [t,…]'); process.exit(2); }
const W = 1080, H = 1920, FPS = +(process.env.FPS || 60), DUR = 10.2;
const N_REAL = fs.readdirSync(REAL).filter(f => f.endsWith('.jpg')).length;
const T = { super: 0.75, j: 1.08, real: 1.9, cerca: 4.1, mic: 7.6, toque: 8.25, escucha: 8.5, fin: 9.55 };

const HTML = `<!doctype html><html><head><meta charset="utf-8"><style>
* { margin: 0; padding: 0; box-sizing: border-box; }
html { background: #000; }
body { width: ${W}px; height: ${H}px; overflow: hidden; background: #07060f; font-family: 'Inter', sans-serif; color: #f1eefc; }
#fondo { position: absolute; inset: 0; }
.teclas { position: absolute; left: 0; right: 0; top: 50%; height: 260px; margin-top: -130px; display: flex; gap: 46px;
  justify-content: center; align-items: center; perspective: 1200px; }
.tecla { position: relative; height: 230px; border-radius: 42px; transform-style: preserve-3d; }
.tecla .cara { position: absolute; inset: 0; border-radius: 42px; display: flex; align-items: center; justify-content: center;
  background: linear-gradient(180deg, #2b2650 0%, #1a1734 100%); border: 2px solid rgba(190,175,255,.35);
  box-shadow: inset 0 3px 0 rgba(255,255,255,.18), inset 0 -10px 24px rgba(0,0,0,.45); font-weight: 800; font-size: 74px;
  letter-spacing: -1px; color: #efeaff; }
.tecla .base { position: absolute; left: 0; right: 0; top: 22px; bottom: -22px; border-radius: 42px; background: #0d0b1f;
  box-shadow: 0 30px 60px rgba(0,0,0,.6); }
#tsuper { width: 420px; } #tj { width: 230px; }
.mas { font-size: 90px; font-weight: 300; color: rgba(220,210,255,.7); }
#aro { position: absolute; left: 50%; top: 50%; border-radius: 50%; filter: blur(40px);
  background: conic-gradient(from 0deg, #8b6cff, #4fd1ff, #43e6a8, #ffb86b, #ff6fb5, #8b6cff); opacity: 0; }
#escena { position: absolute; inset: 0; overflow: hidden; }
#mundo { position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; transform-origin: 0 0; border-radius: 26px; overflow: hidden;
  box-shadow: 0 60px 140px rgba(0,0,0,.75), 0 0 0 2px rgba(200,190,255,.18); }
#mundo img { width: 1920px; height: 1080px; display: block; }
#cursor { position: absolute; left: 0; top: 0; width: 22px; height: 32px; opacity: 0; }
#onda { position: absolute; border-radius: 50%; border: 3px solid rgba(255,255,255,.9); opacity: 0; }
#escucha { position: absolute; left: 50%; top: 50%; width: 900px; height: 190px; margin: -95px 0 0 -450px; border-radius: 95px;
  background: rgba(24,20,48,.72); border: 2px solid rgba(200,185,255,.35); backdrop-filter: blur(28px);
  box-shadow: 0 40px 100px rgba(0,0,0,.55), inset 0 2px 0 rgba(255,255,255,.12); display: flex; align-items: center;
  padding: 0 54px; gap: 30px; opacity: 0; }
#escucha .luna { width: 96px; height: 96px; border-radius: 50%; background: radial-gradient(circle at 35% 35%, #fff, #cfc6ff 60%, #8f7cff);
  box-shadow: 0 0 40px rgba(170,150,255,.8); flex: none; }
#barras { display: flex; gap: 12px; align-items: center; height: 120px; }
#barras i { display: block; width: 14px; border-radius: 7px; background: linear-gradient(180deg, #d9d0ff, #8b6cff); }
#escucha b { font-size: 46px; white-space: nowrap; font-weight: 700; margin-left: auto; color: #eee9ff; }
#titulo { position: absolute; left: 60px; right: 60px; top: 230px; text-align: center; font-size: 84px; font-weight: 800;
  letter-spacing: -2px; line-height: 1.05; text-shadow: 0 6px 30px rgba(0,0,0,.6); }
#sub { position: absolute; left: 60px; right: 60px; top: 340px; text-align: center; font-size: 44px; font-weight: 500;
  color: rgba(225,218,255,.78); }
#velo { position: absolute; inset: 0; background: #000; opacity: 0; }
#flash { position: absolute; inset: 0; background: #fff; opacity: 0; mix-blend-mode: screen; }
canvas#grano { position: absolute; inset: 0; opacity: .07; mix-blend-mode: overlay; }
</style></head><body>
<canvas id="fondo" width="${W}" height="${H}"></canvas>
<div id="escena"><div id="mundo"><img id="real"></div>
  <svg id="cursor" viewBox="0 0 22 32"><path d="M2 2 L2 26 L8 20 L12 30 L16 28 L12 19 L20 19 Z" fill="#fff" stroke="#111" stroke-width="2" stroke-linejoin="round"/></svg>
  <div id="onda"></div></div>
<div id="aro"></div>
<div class="teclas" id="teclas"><div class="tecla" id="tsuper"><div class="base"></div><div class="cara">Super</div></div>
  <div class="mas" id="mas">+</div><div class="tecla" id="tj"><div class="base"></div><div class="cara">J</div></div></div>
<div id="escucha"><div class="luna"></div><div id="barras"></div><b>Escuchando…</b></div>
<div id="titulo"></div><div id="sub"></div>
<canvas id="grano" width="540" height="960"></canvas>
<div id="flash"></div><div id="velo"></div>
<script>
const W=${W}, H=${H}, T=${JSON.stringify(T)}, DUR=${DUR}, N=${N_REAL}, REAL=${JSON.stringify('file://' + path.resolve(REAL) + '/')};
const $=id=>document.getElementById(id);
const cl=x=>Math.max(0,Math.min(1,x)), su=x=>{x=cl(x);return x*x*x*(x*(6*x-15)+10)}, sa=x=>{x=cl(x);return 1-Math.pow(1-x,3)};
const tr=(t,a,b)=>su((t-a)/(b-a)), mix=(a,b,k)=>a+(b-a)*k;
for(let i=0;i<15;i++){ $('barras').appendChild(document.createElement('i')); }
const fc=$('fondo').getContext('2d'), gc=$('grano').getContext('2d');
function fondo(t){
  fc.fillStyle='#07060f'; fc.fillRect(0,0,W,H);
  const manchas=[[.2,.25,.7,'139,108,255',.30],[.85,.7,.8,'79,209,255',.16],[.5,.95,.6,'255,111,181',.12]];
  for(const [x,y,r,c,a] of manchas){
    const X=W*x+Math.sin(t*.35+x*9)*90, Y=H*y+Math.cos(t*.3+y*7)*90, R=W*r;
    const g=fc.createRadialGradient(X,Y,0,X,Y,R); g.addColorStop(0,'rgba('+c+','+a+')'); g.addColorStop(1,'rgba('+c+',0)');
    fc.fillStyle=g; fc.fillRect(0,0,W,H);
  }
  // puntitos (trama) muy suaves
  fc.fillStyle='rgba(200,190,255,.06)';
  for(let y=30;y<H;y+=44) for(let x=(y/44%2)*22+20;x<W;x+=44) fc.fillRect(x,y,2,2);
}
function grano(t){ const d=gc.createImageData(540,960); let s=Math.floor(t*60)*9301+49297;
  for(let i=0;i<d.data.length;i+=4){ s=(s*1103515245+12345)&0x7fffffff; const v=s%255; d.data[i]=d.data[i+1]=d.data[i+2]=v; d.data[i+3]=255; }
  gc.putImageData(d,0,0); }
// cámara sobre el escritorio real (coordenadas de la pantalla de 1920×1080)
const CAJA={x:1504,y:38,w:400,h:42}, MIC={x:1880,y:59};
function camara(t){
  // 1) el escritorio entero, inclinado, entrando;  2) acercamiento a la cajita;  3) más cerca, al micrófono
  const ver=[{s:W/1920*0.92, cx:960, cy:540}, {s:2.45, cx:1704, cy:128}, {s:3.3, cx:1790, cy:96}];
  let a,b,k;
  if(t<T.cerca){ a=ver[0]; b=ver[1]; k=tr(t,T.real+0.9,T.cerca+0.35); }
  else if(t<T.mic){ a=ver[1]; b=ver[1]; k=0; }
  else { a=ver[1]; b=ver[2]; k=tr(t,T.mic,T.mic+0.75); }
  if(t>=T.cerca && t<T.cerca+0.35){ a=ver[0]; b=ver[1]; k=tr(t,T.real+0.9,T.cerca+0.35); }
  const s=Math.exp(mix(Math.log(a.s),Math.log(b.s),k)), cx=mix(a.cx,b.cx,k), cy=mix(a.cy,b.cy,k);
  const deriva=Math.sin(t*.7)*6;
  return {s, x:W/2-cx*s, y:H*0.54-cy*s+deriva};
}
let ultimo=-1;
async function pintar(t){
  fondo(t); grano(t);
  // ---- escena 1: las teclas
  const vis1=1-tr(t,T.real-0.15,T.real+0.25);
  $('teclas').style.opacity=vis1;
  const entra=k=>sa((t-k)/0.6);
  const ks=entra(0.05), kj=entra(0.22);
  const prs=Math.exp(-Math.pow((t-T.super-0.12)/0.09,2))*0 + (t>T.super? 1:0)*(1-tr(t,T.real-0.3,T.real));
  const prj=(t>T.j? 1:0)*(1-tr(t,T.real-0.3,T.real));
  const tecla=(el,k,p,rot)=>{ el.style.opacity=k; el.style.transform='translateY('+((1-k)*260+p*18)+'px) rotateX('+(18-12*k)+'deg) rotateY('+rot*(1-k)+'deg) scale('+(0.85+0.15*k)+')';
    el.querySelector('.cara').style.transform='translateY('+p*16+'px)';
    el.querySelector('.cara').style.boxShadow='inset 0 3px 0 rgba(255,255,255,.18), inset 0 -10px 24px rgba(0,0,0,.45), 0 0 '+(p*70)+'px rgba(160,140,255,'+(p*.75)+')';
    el.querySelector('.cara').style.borderColor='rgba('+(190+65*p)+','+(175+60*p)+',255,'+(.35+.5*p)+')'; };
  tecla($('tsuper'),ks,prs,-20); tecla($('tj'),kj,prj,20); $('mas').style.opacity=kj*0.9;
  // el aro de colores sale de las teclas y llena la pantalla (como el brillo de la cajita)
  const ka=tr(t,T.j,T.real+0.35);
  const r=mix(120,2600,sa(ka)); const aro=$('aro');
  aro.style.width=aro.style.height=r+'px'; aro.style.marginLeft=aro.style.marginTop=(-r/2)+'px';
  aro.style.transform='rotate('+(t*90)+'deg)'; aro.style.opacity=t<T.j?0:(0.9*(1-tr(t,T.real,T.real+0.7)));
  $('flash').style.opacity=0.35*Math.exp(-Math.pow((t-T.j)/0.07,2));
  // ---- escenas 2 a 4: el escritorio real con la cajita
  const vis2=tr(t,T.real-0.1,T.real+0.4);
  $('escena').style.opacity=vis2;
  if(vis2>0){
    // cuadro de la app: 0–2,1 s se abre (en 1,9–4,1 del video), y después sigue a la par
    let cap = t<T.cerca ? (t-T.real)/(T.cerca-T.real)*2.1 : 2.1+(t-T.cerca);
    let n=Math.max(0,Math.min(N-1,Math.round(cap*30)));
    if(n!==ultimo){ const im=$('real'); im.src=REAL+String(n).padStart(5,'0')+'.jpg'; await im.decode(); ultimo=n; }
    const c=camara(t), m=$('mundo');
    const inclina=1-tr(t,T.real,T.cerca);
    m.style.transform='translate('+c.x+'px,'+c.y+'px) scale('+c.s+')';
    $('escena').style.perspective='2000px';
    m.style.filter='brightness('+(0.75+0.25*tr(t,T.real,T.real+0.8))+')';
    m.style.borderRadius=(26/c.s*1.2)+'px';
    $('mundo').style.rotate=(inclina*-4)+'deg';
    // cursor y toque al micrófono
    const kc=tr(t,T.mic+0.2,T.toque);
    const cx0=c.x+(MIC.x+160)*c.s, cy0=c.y+(MIC.y+170)*c.s, cx1=c.x+MIC.x*c.s, cy1=c.y+MIC.y*c.s;
    const cur=$('cursor'); cur.style.opacity=(t>T.mic+0.15?1:0)*(1-tr(t,T.escucha,T.escucha+0.3));
    const apr=Math.exp(-Math.pow((t-T.toque)/0.06,2));
    cur.style.transform='translate('+mix(cx0,cx1,kc)+'px,'+mix(cy0,cy1,kc)+'px) scale('+(2.2-0.35*apr)+')';
    const ko=(t-T.toque)/0.6, on=$('onda');
    if(ko>0&&ko<1){ const R=mix(40,320,sa(ko)); on.style.opacity=(1-ko); on.style.width=on.style.height=R+'px';
      on.style.left=(cx1-R/2)+'px'; on.style.top=(cy1-R/2)+'px'; } else on.style.opacity=0;
    m.style.filter+=' blur('+(14*tr(t,T.escucha,T.escucha+0.5))+'px)';
  }
  // ---- pastilla «Escuchando…»
  const ke=tr(t,T.escucha,T.escucha+0.45), es=$('escucha');
  es.style.opacity=ke*(1-tr(t,T.fin+0.2,DUR));
  es.style.transform='translateY('+((1-ke)*60)+'px) scale('+(0.9+0.1*ke)+')';
  [...$('barras').children].forEach((b,i)=>{ const v=0.5+0.5*Math.sin(t*9+i*0.7)*Math.sin(t*3.3+i*1.9);
    b.style.height=(18+92*Math.abs(v)*ke)+'px'; });
  // ---- textos
  const textos=[[0.35,T.real-0.1,'Super + J','Un solo atajo'],[T.real+0.5,T.cerca+0.1,'Luna y Eclipse','en una cajita'],
    [T.cerca+0.25,T.mic-0.1,'Escríbele','lo que quieras'],[T.mic+0.25,T.fin+0.3,'O háblale','con el micrófono']];
  let txt='',sub='',op=0;
  for(const [a,b,x,y] of textos){ if(t>=a-0.05&&t<b+0.3){ txt=x; sub=y; op=tr(t,a,a+0.35)*(1-tr(t,b-0.05,b+0.25)); } }
  $('titulo').textContent=txt; $('sub').textContent=sub;
  $('titulo').style.opacity=op; $('sub').style.opacity=op*0.95;
  $('titulo').style.transform='translateY('+((1-op)*26)+'px)'; $('titulo').style.filter='blur('+((1-op)*10)+'px)';
  $('velo').style.opacity=tr(t,T.fin+0.1,DUR);
}
window.pintar=pintar;
</script></body></html>`;

(async () => {
  const html = path.join(BOCETOS ? SALIDA : path.dirname(path.resolve(SALIDA)), '.super-j.html');
  if (BOCETOS) fs.mkdirSync(SALIDA, { recursive: true });
  fs.writeFileSync(html, HTML);
  const navegador = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const pagina = await navegador.newPage({ viewport: { width: W, height: H } });
  await pagina.goto('file://' + html, { waitUntil: 'load' });
  await pagina.evaluate(() => document.fonts.ready);
  if (BOCETOS) {
    const tiempos = (args[3] || '0.5,1.2,2.2,3.4,4.6,5.6,6.8,7.9,8.3,9.0').split(',').map(Number);
    for (const t of tiempos) {
      await pagina.evaluate(t => pintar(t), t);
      await pagina.screenshot({ path: path.join(SALIDA, 'boceto-' + t.toFixed(2) + '.jpg'), type: 'jpeg', quality: 85 });
    }
    await navegador.close(); return;
  }
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-', '-t', String(DUR), '-i', AUDIO,
    '-map', '0:v', '-map', '1:a', '-af', 'afade=t=out:st=' + (DUR - 0.6) + ':d=0.6', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17',
    '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', SALIDA], { stdio: ['pipe', 'inherit', 'inherit'] });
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
