// Video «notebook 3D» de MoonOS (TikTok, 1080×1920, 15 s, 60 fps) al ritmo del sonido chariots.
//
// Pedido del dueño (16 de diciembre de 2026): una computadora en 3D con grabaciones REALES del sistema en la
// pantalla (grabadas nuevas en la máquina virtual, con el escritorio Noche), con lo que pidió para el showreel:
// texto que se revela desde una máscara, movimientos encadenados, una cámara que sigue lo importante y objetos
// que se transforman para abrir la escena siguiente. La notebook está hecha aquí con three.js (no es un modelo
// de ninguna marca) y la pantalla muestra, cuadro por cuadro, las grabaciones de moonos/marketing/arranque-real.
//
// Uso: node montar-notebook-3d.js <carpeta-de-trabajo> <audio> <salida.mp4>
//   En la carpeta: node_modules/three (npm install three), moonos.png y pantalla/NNNNN.jpg (un cuadro de la
//   pantalla por cada cuadro del video, los arma armar-pantalla() con ffmpeg).
//   CUADROS=1,6.5 node montar-notebook-3d.js <carpeta> - -   saca solo esos segundos como imágenes.
const { chromium } = require('playwright');
const { spawn, execFileSync } = require('child_process');
const path = require('path');
const fs = require('fs');

const [dir, audio, salida] = process.argv.slice(2);
const W = 1080, H = 1920, FPS = +(process.env.FPS || 60), DUR = 15.0;
const REAL = path.join(__dirname, '..', 'arranque-real');

// Qué muestra la pantalla en cada momento: [desde, hasta, archivo, segundo de la grabación] (los golpes del sonido)
const PANTALLA = JSON.parse(fs.readFileSync(path.join(__dirname, 'notebook-3d-pantalla.json'), 'utf8'));

function armarPantalla() {
  const sal = path.join(dir, 'pantalla');
  fs.mkdirSync(sal, { recursive: true });
  for (const [a, b, arch, desde, quieto] of PANTALLA) {
    const n0 = Math.round(a * FPS), n = Math.round(b * FPS) - n0;
    const tmp = path.join(dir, 'tramo');
    fs.rmSync(tmp, { recursive: true, force: true }); fs.mkdirSync(tmp);
    // «quieto»: la misma imagen todo el tramo (pantalla de bloqueo mientras se abre la tapa)
    const filtro = 'scale=1920:1080:flags=lanczos' + (quieto ? '' : ',fps=' + FPS);
    execFileSync('ffmpeg', ['-v', 'error', '-y', '-ss', String(desde), '-i', path.join(REAL, arch + '.mp4'),
      ...(quieto ? ['-frames:v', '1'] : ['-frames:v', String(n)]), '-vf', filtro, '-q:v', '3', path.join(tmp, '%05d.jpg')]);
    const hechos = fs.readdirSync(tmp).sort();
    for (let i = 0; i < n; i++) {
      const src = path.join(tmp, hechos[Math.min(i, hechos.length - 1)]);
      fs.copyFileSync(src, path.join(sal, String(n0 + i).padStart(5, '0') + '.jpg'));
    }
  }
}

const pagina = `<!DOCTYPE html><html><head><style>
@font-face{font-family:Black;src:url(file:///usr/share/fonts/opentype/inter/Inter-Black.otf)}
@font-face{font-family:Semi;src:url(file:///usr/share/fonts/opentype/inter/Inter-SemiBold.otf)}
*{box-sizing:border-box}body{margin:0;width:${W}px;height:${H}px;overflow:hidden;background:#05040b;color:#fff}
canvas{position:absolute;left:0;top:0}
.ab{position:absolute;left:50%;top:50%;will-change:transform,opacity}
.mascara{overflow:hidden;display:inline-block;padding:0 .005em .08em;margin:0 -.012em;vertical-align:bottom}
.mascara>span{display:inline-block}
.titulo{font-family:Black;letter-spacing:-.045em;line-height:1;white-space:nowrap;color:#fff;
  text-shadow:0 0 40px rgba(170,140,255,.7),0 0 120px rgba(120,80,255,.4)}
.chip{display:flex;align-items:center;gap:22px;padding:26px 44px 26px 30px;border-radius:999px;white-space:nowrap;
  background:linear-gradient(180deg,rgba(255,255,255,.16),rgba(255,255,255,.05));border:2px solid rgba(255,255,255,.22);
  box-shadow:0 30px 80px rgba(0,0,0,.55),inset 0 2px 0 rgba(255,255,255,.25);backdrop-filter:blur(30px)}
.chip .ic{width:74px;height:74px;border-radius:50%;display:grid;place-items:center;font-family:Black;font-size:40px;
  background:radial-gradient(circle at 35% 30%,#cdb8ff,#7a52ff 60%,#3b1d9e);box-shadow:0 0 40px rgba(150,110,255,.8)}
.chip .tx{display:flex;flex-direction:column;gap:4px}.chip b{font-family:Black;font-size:56px;letter-spacing:-.03em}
.chip i{font-style:normal;font-family:Semi;font-size:34px;color:#cfc6ea}
.buscador{display:flex;align-items:center;gap:22px;width:760px;height:120px;padding:0 40px;border-radius:999px;
  background:rgba(255,255,255,.1);border:2px solid rgba(255,255,255,.25);box-shadow:0 30px 90px rgba(0,0,0,.5),0 0 60px rgba(150,110,255,.35);
  font-family:Semi;font-size:54px}
#flash{position:absolute;inset:0;background:#fff;opacity:0}
#vineta{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 45%,transparent 50%,rgba(0,0,0,.55) 100%)}
</style>
<script type="importmap">{"imports":{"three":"file://${dir}/node_modules/three/build/three.module.js","three/addons/":"file://${dir}/node_modules/three/examples/jsm/"}}</script>
</head><body>
<canvas id="cielo" width="${W}" height="${H}"></canvas>
<div id="gl"></div><div id="capa"></div><div id="flash"></div><div id="vineta"></div>
<script type="module">
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
const W=${W},H=${H},FPS=${FPS},DIR=${JSON.stringify(dir)};
const cl=x=>Math.max(0,Math.min(1,x)),pr=(t,a,b)=>cl((t-a)/(b-a)),mix=(a,b,p)=>a+(b-a)*p;
const sale=p=>1-Math.pow(1-cl(p),4),entra=p=>Math.pow(cl(p),3);
const suave=p=>{p=cl(p);return p<.5?8*p*p*p*p:1-Math.pow(-2*p+2,4)/2};
const rebote=p=>{p=cl(p);const c=1.5;return 1+(c+1)*Math.pow(p-1,3)+c*Math.pow(p-1,2)};
const golpe=(t,t0,d=.3)=>t<t0?0:Math.max(0,1-(t-t0)/d);
// curva con valores clave [segundo, valor], suave entre ellos (como en un editor de video)
const curva=(t,k)=>{if(t<=k[0][0])return k[0][1];for(let i=1;i<k.length;i++){const[a,va]=k[i-1],[b,vb]=k[i];if(t<=b)return mix(va,vb,suave((t-a)/(b-a)))}return k[k.length-1][1]};

// ---- el cielo (nebulosa morada que se mueve, estrellas y grano) ----
const cv=document.getElementById('cielo'),cx=cv.getContext('2d');
const est=[...Array(170)].map(()=>({x:Math.random()*W,y:Math.random()*H,r:Math.random()*2.2+.4,f:Math.random()*6}));
function cielo(t,f){cx.fillStyle='#05040b';cx.fillRect(0,0,W,H);
  [[.25,.3,'120,70,255'],[.8,.55,'220,90,255'],[.45,.85,'60,90,255']].forEach(([fx,fy,c],i)=>{
    const x=W*(fx+.12*Math.sin(t*.5+i*2)),y=H*(fy+.06*Math.cos(t*.4+i)),r=cx.createRadialGradient(x,y,0,x,y,H*.55);
    r.addColorStop(0,'rgba('+c+','+(.5*f).toFixed(2)+')');r.addColorStop(1,'rgba(0,0,0,0)');cx.fillStyle=r;cx.fillRect(0,0,W,H)});
  est.forEach(s=>{cx.globalAlpha=(.3+.7*Math.abs(Math.sin(t*1.5+s.f)))*Math.max(.3,f);cx.fillStyle='#fff';cx.beginPath();
    cx.arc(s.x,((s.y-t*14)%H+H)%H,s.r,0,7);cx.fill()});cx.globalAlpha=1}

// ---- la notebook ----
const ren=new THREE.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});
ren.setSize(W,H);ren.setPixelRatio(1);ren.outputColorSpace=THREE.SRGBColorSpace;ren.toneMapping=THREE.ACESFilmicToneMapping;ren.toneMappingExposure=1.05;
document.getElementById('gl').appendChild(ren.domElement);
const esc=new THREE.Scene(),pm=new THREE.PMREMGenerator(ren);esc.environment=pm.fromScene(new RoomEnvironment(),.04).texture;
const cam=new THREE.PerspectiveCamera(32,W/H,.05,100);
const metal=new THREE.MeshPhysicalMaterial({color:0x2b2a33,metalness:.85,roughness:.32,clearcoat:.4,clearcoatRoughness:.3});
const negro=new THREE.MeshPhysicalMaterial({color:0x050507,metalness:.2,roughness:.15,clearcoat:1});
const AN=3.2,FO=2.15,GR=.11;                         // ancho, fondo y grosor de la base
const nb=new THREE.Group();esc.add(nb);
const base=new THREE.Mesh(new RoundedBoxGeometry(AN,GR,FO,6,.05),metal);base.position.y=GR/2;nb.add(base);
// teclado: teclas dibujadas en una textura, con luz morada de fondo
const tc=document.createElement('canvas');tc.width=1600;tc.height=640;const tg=tc.getContext('2d');
tg.fillStyle='#0c0b10';tg.fillRect(0,0,1600,640);
const filas=[14,14,13,12,10];filas.forEach((n,f)=>{const w=1520/n;for(let i=0;i<n;i++){const x=40+i*w,y=20+f*122;
  tg.shadowColor='rgba(150,110,255,.9)';tg.shadowBlur=18;tg.fillStyle='#1b1a22';tg.beginPath();tg.roundRect(x+6,y+6,w-12,108,14);tg.fill()}});
tg.shadowBlur=0;tg.fillStyle='#1b1a22';tg.beginPath();tg.roundRect(400,20+4*122+6,800,108,14);tg.fill();
const teclado=new THREE.Mesh(new THREE.PlaneGeometry(2.7,1.08),new THREE.MeshStandardMaterial({map:new THREE.CanvasTexture(tc),roughness:.6,metalness:.1,
  emissive:0x6a40ff,emissiveIntensity:.0,emissiveMap:new THREE.CanvasTexture(tc)}));
teclado.material.map.colorSpace=THREE.SRGBColorSpace;teclado.rotation.x=-Math.PI/2;teclado.position.set(0,GR+.002,-.28);nb.add(teclado);
const pad=new THREE.Mesh(new RoundedBoxGeometry(1.1,.004,.68,2,.002),new THREE.MeshPhysicalMaterial({color:0x34333c,metalness:.7,roughness:.25}));
pad.position.set(0,GR+.002,.62);nb.add(pad);
// la tapa gira desde la bisagra de atrás
const bis=new THREE.Group();bis.position.set(0,GR,-FO/2+.02);nb.add(bis);
const LA=2.08,tapa=new THREE.Mesh(new RoundedBoxGeometry(AN,LA,.06,6,.03),metal);tapa.position.set(0,LA/2,-.03);bis.add(tapa);
const marco=new THREE.Mesh(new RoundedBoxGeometry(AN-.06,LA-.06,.01,4,.004),negro);marco.position.set(0,LA/2,.003);bis.add(marco);
const SW=3.0,SH=SW*9/16,lienzo=document.createElement('canvas');lienzo.width=1920;lienzo.height=1080;const lg=lienzo.getContext('2d');
const tex=new THREE.CanvasTexture(lienzo);tex.colorSpace=THREE.SRGBColorSpace;tex.anisotropy=8;
const pantalla=new THREE.Mesh(new THREE.PlaneGeometry(SW,SH),new THREE.MeshBasicMaterial({map:tex,toneMapped:false}));
pantalla.position.set(0,LA/2+.05,.01);bis.add(pantalla);
// reflejo de vidrio sobre la pantalla
const vidrio=new THREE.Mesh(new THREE.PlaneGeometry(SW,SH),new THREE.MeshPhysicalMaterial({color:0xffffff,transparent:true,opacity:.06,roughness:.05,metalness:0,clearcoat:1}));
vidrio.position.copy(pantalla.position);vidrio.position.z+=.002;bis.add(vidrio);
// luz de la pantalla sobre el teclado y sombra suave debajo

const pl=new THREE.PointLight(0x9a7bff,0,6,1.5);pl.position.set(0,1.1,.4);bis.add(pl);
const sc=document.createElement('canvas');sc.width=sc.height=256;const sg=sc.getContext('2d'),rg=sg.createRadialGradient(128,128,0,128,128,128);
rg.addColorStop(0,'rgba(0,0,0,.75)');rg.addColorStop(1,'rgba(0,0,0,0)');sg.fillStyle=rg;sg.fillRect(0,0,256,256);
const sombra=new THREE.Mesh(new THREE.PlaneGeometry(5.2,3.6),new THREE.MeshBasicMaterial({map:new THREE.CanvasTexture(sc),transparent:true,depthWrite:false}));
sombra.rotation.x=-Math.PI/2;sombra.position.y=-.01;nb.add(sombra);
// luces: una de contorno morada que barre el borde y una blanca suave
const borde=new THREE.DirectionalLight(0xa58bff,3);esc.add(borde);const llave=new THREE.DirectionalLight(0xffffff,1.2);llave.position.set(2,4,3);esc.add(llave);
esc.add(new THREE.AmbientLight(0x404060,.4));

// ---- textos y chips (encima) ----
const capa=document.getElementById('capa');
function el(html,cls=''){const d=document.createElement('div');d.className='ab '+cls;d.innerHTML=html;capa.appendChild(d);return d}
function titulo(txt,tam){const e=el([...txt].map(c=>'<span class="mascara"><span>'+(c===' '?'&nbsp;':c)+'</span></span>').join(''),'titulo');
  e.style.fontSize=tam+'px';e._l=[...e.querySelectorAll('.mascara>span')];return e}
function revelar(e,t,t0,paso=.04,d=.45,sal=null){const n=e._l.length,luz=(t-t0-.35)/.7*(n+4)-2;e._l.forEach((s,i)=>{
  let y=(1-sale((t-t0-i*paso)/d))*115;if(sal!==null)y-=entra((t-sal-i*paso*.6)/.3)*115;s.style.transform='translateY('+y+'%)';
  const q=Math.max(0,1-Math.abs(i-luz)/1.6);s.style.color='rgb('+mix(255,215,q)+','+mix(255,200,q)+',255)'})}
function chip(ic,b,i){return el('<div class="ic">'+ic+'</div><div class="tx"><b>'+b+'</b><i>'+i+'</i></div>','chip')}
function poner(e,o){const{x=0,y=0,s=1,rx=0,ry=0,a=1,b=0}=o;e.style.opacity=a;e.style.visibility=a>.003?'visible':'hidden';
  e.style.transform='perspective(1400px) translate('+x+'px,'+y+'px) translate(-50%,-50%) rotateX('+rx+'deg) rotateY('+ry+'deg) scale('+s+')';
  e.style.filter=b>.4?'blur('+b.toFixed(1)+'px)':'none'}
const T1=titulo('Tu PC',210),T2=titulo('merece',150),T3=titulo('algo mejor.',150);
const CH=[[5.9,7.4,chip('▦','El dock','crece al pasar el mouse')],[7.75,9.55,chip('◉','La isla','música, volumen y batería')],
  [9.75,11.0,chip('◐','Eclipse','la IA de MoonOS · Super + J')],[11.2,12.2,chip('▶','Barra de juego','Super + G · FPS y clips')],
  [12.35,13.05,chip('⌘','Todas tus apps','y la Tienda con Flathub')]];
const FIN=titulo('MoonOS',190),busca=el('<span style="opacity:.7">⌕</span><span id="url"></span><span id="caret" style="width:4px;height:60px;background:#fff"></span>','buscador');
const logo=el('<img src="file://'+DIR+'/moonos.png" style="width:220px;height:220px;border-radius:50%;box-shadow:0 0 120px rgba(160,120,255,.9)">','');
const url=busca.querySelector('#url'),caret=busca.querySelector('#caret'),flash=document.getElementById('flash');
window.listo=()=>document.fonts.check('80px Black')&&[...document.images].every(i=>i.complete);
document.fonts.load('80px Black');document.fonts.load('40px Semi');

const img=new Image();
async function cuadro(n){return new Promise(r=>{img.onload=()=>{lg.drawImage(img,0,0,1920,1080);tex.needsUpdate=true;r()};img.onerror=()=>r();
  img.src='file://'+DIR+'/pantalla/'+String(n).padStart(5,'0')+'.jpg'})}

// cámara: dónde está (pos) y adónde mira (mira), con valores clave en el tiempo
const CX=[[0,-2.2],[3.4,-1.2],[5.4,0],[6.0,0],[7.45,.15],[7.9,2.4],[9.6,2.3],[10.0,-2.2],[11.06,-2.0],[11.4,.6],[12.25,.5],[12.6,0],[13.06,0],[15,1.6]];
const CY=[[0,.55],[3.4,.9],[5.4,2.0],[6.0,1.45],[6.4,.95],[7.45,.95],[7.9,1.7],[9.6,1.6],[10.0,1.4],[11.06,1.3],[11.4,.45],[12.25,.55],[12.6,1.5],[13.06,1.5],[15,4.2]];
const CZ=[[0,4.4],[3.4,4.0],[5.4,6.0],[6.0,3.1],[6.4,2.5],[7.45,2.5],[7.9,3.2],[9.6,3.0],[10.0,3.3],[11.06,3.1],[11.4,3.6],[12.25,3.4],[12.6,3.0],[13.06,3.0],[15,8.6]];
const MX=[[0,0],[7.45,0],[7.9,.2],[9.6,.2],[10.0,-.2],[11.06,-.2],[11.4,0]];
const MY=[[0,.2],[3.4,.4],[5.4,1.1],[6.0,1.1],[6.4,.55],[7.45,.55],[7.9,1.55],[9.6,1.5],[10.0,1.2],[11.06,1.2],[11.4,1.0],[12.25,1.0],[12.6,1.1],[13.06,1.1],[15,.2]];

window.pintar=async function(t,n){
  cielo(t,curva(t,[[0,.35],[3.6,.4],[5.4,.9],[13,.9],[15,1]]));
  await cuadro(n);
  // la tapa se abre con el sonido que sube; la pantalla se enciende al abrirse
  const ab=suave(pr(t,3.55,5.3));bis.rotation.x=mix(Math.PI/2*1.0,-0.2,ab);
  const luzPant=pr(t,4.2,5.0);pantalla.material.color.setScalar(luzPant*(1+golpe(t,5.4,.4)*.6));pl.intensity=luzPant*6;
  teclado.material.emissiveIntensity=.25+golpe(t,6.66,.3)+golpe(t,6.86,.3);
  // la luz morada recorre el borde mientras está cerrada
  borde.position.set(Math.cos(t*1.2)*4,2,Math.sin(t*1.2)*4-1);
  nb.rotation.y=curva(t,[[0,-.35],[3.4,-.15],[5.4,0],[13.06,0],[15,.5]]);
  nb.position.y=Math.sin(t*1.3)*.03;
  const temb=golpe(t,5.4,.35)*.04;
  cam.position.set(curva(t,CX)+Math.sin(t*40)*temb,curva(t,CY),curva(t,CZ));cam.lookAt(curva(t,MX),curva(t,MY),0);
  ren.render(esc,cam);
  flash.style.opacity=golpe(t,5.4,.35)*.75+golpe(t,7.45,.2)*.25;

  [...capa.children].forEach(c=>{c.style.visibility='hidden'});
  // «Tu PC / merece / algo mejor.»: cada palabra entra y empuja a la anterior hacia arriba
  if(t<3.9){const e2=sale(pr(t,1.2,1.6)),e3=sale(pr(t,2.3,2.7)),fuera=entra(pr(t,3.4,3.9));
    revelar(T1,t,.15);poner(T1,{y:-560-e2*150-e3*130-fuera*900,s:1-e2*.12,b:fuera*20});
    revelar(T2,t,1.2);poner(T2,{y:-520+(1-e2)*120-e3*130-fuera*900,a:pr(t,1.2,1.3),b:fuera*20});
    revelar(T3,t,2.3);poner(T3,{y:-390+(1-e3)*120-fuera*900,a:pr(t,2.3,2.4),b:fuera*20})}
  CH.forEach(([a,b,c])=>{if(t>=a-.05&&t<b+.3){const e=sale(pr(t,a,a+.4)),s=entra(pr(t,b-.05,b+.25));
    poner(c,{y:640+(1-e)*120,rx:(1-e)*-55,a:cl(pr(t,a,a+.15))*(1-s),b:s*14,x:s*-300})}});
  if(t>13.2){const p=golpe(t,14.43,.45);
    poner(logo,{y:-640,s:mix(.4,1,rebote(pr(t,13.3,13.8)))*(1+p*.08),a:pr(t,13.3,13.45)});
    revelar(FIN,t,13.45,.05);poner(FIN,{y:-370});
    const u='moonoslinux.com';url.textContent=u.slice(0,Math.floor(pr(t,13.85,14.4)*u.length));caret.style.opacity=Math.sin(t*12)>0?1:0;
    poner(busca,{y:mix(-140,-200,sale(pr(t,13.8,14.15))),a:pr(t,13.8,14.0),s:1+p*.04})}
};
window.preparado=true;
</script></body></html>`;

(async () => {
  if (!process.env.CUADROS || !fs.existsSync(path.join(dir, 'pantalla'))) armarPantalla();
  const html = path.join(dir, 'notebook.html');
  fs.writeFileSync(html, pagina);
  const b = await chromium.launch({ args: ['--allow-file-access-from-files', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: W, height: H } });
  p.on('pageerror', e => console.error('Error en la página:', e.message));
  await p.goto('file://' + html);
  await p.waitForFunction(() => window.preparado && window.listo(), null, { timeout: 60000 });
  if (process.env.CUADROS) {
    for (const s of process.env.CUADROS.split(',')) { await p.evaluate(([t, n]) => window.pintar(t, n), [+s, Math.round(+s * FPS)]);
      await p.screenshot({ path: path.join(dir, `cuadro-${s}.jpg`), type: 'jpeg', quality: 80 }); }
    await b.close(); return;
  }
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-',
    '-i', audio, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-pix_fmt', 'yuv420p',
    '-c:a', 'aac', '-b:a', '192k', '-t', String(DUR), salida], { stdio: ['pipe', 'inherit', 'inherit'] });
  const N = Math.round(DUR * FPS);
  for (let i = 0; i < N; i++) {
    await p.evaluate(([t, n]) => window.pintar(t, n), [i / FPS, i]);
    const jpg = await p.screenshot({ type: 'jpeg', quality: 93 });
    if (!ff.stdin.write(jpg)) await new Promise(r => ff.stdin.once('drain', r));
    if (i % 120 === 0) console.log('cuadro', i, 'de', N);
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await b.close();
  console.log('Listo:', salida);
})();
