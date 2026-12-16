// Video «aparatos 3D» de MoonOS (TikTok, 1080×1920, 15 s, 60 fps) con el sonido de los carros (voz-nuevo.mp3).
//
// Pedido del dueño (16 de diciembre de 2026), después de la entrevista:
//   - no solo la notebook: también un PC con monitor y torre de luces moradas;
//   - estilo cinematográfico, como un anuncio (cámara lenta y elegante);
//   - las ventanas salen de la pantalla y quedan flotando alrededor como tarjetas de vidrio
//     (el dock, Eclipse y la barra de juego, que son lo más importante);
//   - la cámara se aleja y al final se ven todos los aparatos juntos;
//   - en el cierre, las tarjetas vuelven a la pantalla.
// Las pantallas y las tarjetas son grabaciones REALES de MoonOS (moonos/marketing/arranque-real). Los aparatos
// están hechos aquí con three.js: no son modelos de ninguna marca.
//
// Uso: node montar-aparatos-3d.js <carpeta-de-trabajo> <audio> <salida.mp4>
//   En la carpeta: node_modules/three (npm install three) y moonos.png. Lo demás lo arma el script con ffmpeg.
//   CUADROS=1,6.5 node montar-aparatos-3d.js <carpeta> - -   saca solo esos segundos como imágenes.
const { chromium } = require('playwright');
const { spawn, execFileSync } = require('child_process');
const path = require('path');
const fs = require('fs');

const [dir, audio, salida] = process.argv.slice(2);
const W = 1080, H = 1920, FPS = +(process.env.FPS || 60), DUR = 15.0;
const REAL = path.join(__dirname, '..', 'arranque-real');
const CONF = JSON.parse(fs.readFileSync(path.join(__dirname, 'aparatos-3d.json'), 'utf8'));

// Cuadros de cada pantalla: [desde, hasta, archivo, segundo de la grabación, quieto]
function armarPantalla(tramos, nombre) {
  const sal = path.join(dir, nombre);
  fs.rmSync(sal, { recursive: true, force: true }); fs.mkdirSync(sal, { recursive: true });
  for (const [a, b, arch, desde, quieto] of tramos) {
    const n0 = Math.round(a * FPS), n = Math.round(b * FPS) - n0;
    const tmp = path.join(dir, 'tramo');
    fs.rmSync(tmp, { recursive: true, force: true }); fs.mkdirSync(tmp);
    const filtro = 'scale=1920:1080:flags=lanczos' + (quieto ? '' : ',fps=' + FPS);
    execFileSync('ffmpeg', ['-v', 'error', '-y', '-ss', String(desde), '-i', path.join(REAL, arch + '.mp4'),
      '-frames:v', String(quieto ? 1 : n), '-vf', filtro, '-q:v', '3', path.join(tmp, '%05d.jpg')]);
    const hechos = fs.readdirSync(tmp).sort();
    for (let i = 0; i < n; i++)
      fs.copyFileSync(path.join(tmp, hechos[Math.min(i, hechos.length - 1)]), path.join(sal, String(n0 + i).padStart(5, '0') + '.jpg'));
  }
}
// Recortes de las ventanas reales que salen de la pantalla
function armarTarjetas() {
  for (const t of CONF.tarjetas) {
    const [x, y, w, h] = t.recorte;
    execFileSync('ffmpeg', ['-v', 'error', '-y', '-ss', String(t.segundo), '-i', path.join(REAL, t.archivo + '.mp4'),
      '-frames:v', '1', '-vf', `scale=1920:1080:flags=lanczos,crop=${w}:${h}:${x}:${y}`, path.join(dir, 'tarjeta-' + t.id + '.png')]);
  }
}

const pagina = `<!DOCTYPE html><html><head><style>
@font-face{font-family:Black;src:url(file:///usr/share/fonts/opentype/inter/Inter-Black.otf)}
@font-face{font-family:Semi;src:url(file:///usr/share/fonts/opentype/inter/Inter-SemiBold.otf)}
*{box-sizing:border-box}body{margin:0;width:${W}px;height:${H}px;overflow:hidden;background:#05040b;color:#fff}
canvas{position:absolute;left:0;top:0}
.ab{position:absolute;left:0;top:0;will-change:transform,opacity}
.mascara{overflow:hidden;display:inline-block;padding:0 .005em .08em;margin:0 -.012em;vertical-align:bottom}
.mascara>span{display:inline-block}
.titulo{font-family:Black;letter-spacing:-.045em;line-height:1;white-space:nowrap;color:#fff;
  text-shadow:0 0 40px rgba(170,140,255,.7),0 0 120px rgba(120,80,255,.4)}
.etq{display:flex;flex-direction:column;align-items:center;gap:6px;white-space:nowrap;text-align:center}
.etq b{font-family:Black;font-size:58px;letter-spacing:-.03em;text-shadow:0 0 30px rgba(160,120,255,.8),0 6px 30px rgba(0,0,0,.8)}
.etq i{font-style:normal;font-family:Semi;font-size:32px;color:#d8cff5;letter-spacing:.01em;text-shadow:0 4px 20px rgba(0,0,0,.9)}
.etq .ln{width:0;height:3px;border-radius:3px;background:linear-gradient(90deg,transparent,#b89cff,transparent);margin-top:6px}
#flash{position:absolute;inset:0;background:#fff;opacity:0}
#vineta{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 45%,transparent 50%,rgba(0,0,0,.6) 100%)}
#franjas{position:absolute;inset:0;pointer-events:none}
#franjas:before,#franjas:after{content:'';position:absolute;left:0;right:0;height:0;background:#000}
</style>
<script type="importmap">{"imports":{"three":"file://${dir}/node_modules/three/build/three.module.js","three/addons/":"file://${dir}/node_modules/three/examples/jsm/"}}</script>
</head><body>
<canvas id="cielo" width="${W}" height="${H}"></canvas>
<div id="gl"></div><div id="capa"></div><div id="flash"></div><div id="vineta"></div>
<script type="module">
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
const W=${W},H=${H},FPS=${FPS},DIR=${JSON.stringify(dir)},TARJ=${JSON.stringify(CONF.tarjetas)};
const cl=x=>Math.max(0,Math.min(1,x)),pr=(t,a,b)=>cl((t-a)/(b-a)),mix=(a,b,p)=>a+(b-a)*p;
const sale=p=>1-Math.pow(1-cl(p),4),entra=p=>Math.pow(cl(p),3);
const suave=p=>{p=cl(p);return p<.5?4*p*p*p:1-Math.pow(-2*p+2,3)/2};
const golpe=(t,t0,d=.3)=>t<t0?0:Math.max(0,1-(t-t0)/d);
// curva con valores clave [segundo, valor], suave entre ellos (como en un editor de video)
const curva=(t,k)=>{if(t<=k[0][0])return k[0][1];for(let i=1;i<k.length;i++){const[a,va]=k[i-1],[b,vb]=k[i];if(t<=b)return mix(va,vb,suave((t-a)/(b-a)))}return k[k.length-1][1]};
const v3=(t,k)=>new THREE.Vector3(curva(t,k.map(([s,v])=>[s,v[0]])),curva(t,k.map(([s,v])=>[s,v[1]])),curva(t,k.map(([s,v])=>[s,v[2]])));

// ---- el cielo (nebulosa morada lenta y estrellas) ----
const cv=document.getElementById('cielo'),cx=cv.getContext('2d');
const est=[...Array(170)].map(()=>({x:Math.random()*W,y:Math.random()*H,r:Math.random()*2+.4,f:Math.random()*6}));
function cielo(t,f){cx.fillStyle='#05040b';cx.fillRect(0,0,W,H);
  [[.25,.3,'120,70,255'],[.8,.55,'220,90,255'],[.45,.85,'60,90,255']].forEach(([fx,fy,c],i)=>{
    const x=W*(fx+.1*Math.sin(t*.25+i*2)),y=H*(fy+.05*Math.cos(t*.2+i)),r=cx.createRadialGradient(x,y,0,x,y,H*.55);
    r.addColorStop(0,'rgba('+c+','+(.45*f).toFixed(2)+')');r.addColorStop(1,'rgba(0,0,0,0)');cx.fillStyle=r;cx.fillRect(0,0,W,H)});
  est.forEach(s=>{cx.globalAlpha=(.3+.7*Math.abs(Math.sin(t*1.2+s.f)))*Math.max(.3,f);cx.fillStyle='#fff';cx.beginPath();
    cx.arc(s.x,((s.y-t*6)%H+H)%H,s.r,0,7);cx.fill()});cx.globalAlpha=1}

// ---- escena ----
const ren=new THREE.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});
ren.setSize(W,H);ren.setPixelRatio(1);ren.outputColorSpace=THREE.SRGBColorSpace;ren.toneMapping=THREE.ACESFilmicToneMapping;ren.toneMappingExposure=1.05;
document.getElementById('gl').appendChild(ren.domElement);
const esc=new THREE.Scene(),pm=new THREE.PMREMGenerator(ren);esc.environment=pm.fromScene(new RoomEnvironment(),.04).texture;
const cam=new THREE.PerspectiveCamera(32,W/H,.05,200);
const metal=new THREE.MeshPhysicalMaterial({color:0x2b2a33,metalness:.85,roughness:.32,clearcoat:.4,clearcoatRoughness:.3});
const negro=new THREE.MeshPhysicalMaterial({color:0x050507,metalness:.2,roughness:.15,clearcoat:1});
function sombraSuave(w,h,a=.75){const c=document.createElement('canvas');c.width=c.height=256;const g=c.getContext('2d'),r=g.createRadialGradient(128,128,0,128,128,128);
  r.addColorStop(0,'rgba(0,0,0,'+a+')');r.addColorStop(1,'rgba(0,0,0,0)');g.fillStyle=r;g.fillRect(0,0,256,256);
  const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),new THREE.MeshBasicMaterial({map:new THREE.CanvasTexture(c),transparent:true,depthWrite:false}));m.rotation.x=-Math.PI/2;return m}
// pantalla: un lienzo que recibe los cuadros de la grabación real
function pantallaNueva(sw){const c=document.createElement('canvas');c.width=1920;c.height=1080;const tx=new THREE.CanvasTexture(c);tx.colorSpace=THREE.SRGBColorSpace;tx.anisotropy=8;
  const m=new THREE.Mesh(new THREE.PlaneGeometry(sw,sw*9/16),new THREE.MeshBasicMaterial({map:tx,toneMapped:false}));
  const vid=new THREE.Mesh(new THREE.PlaneGeometry(sw,sw*9/16),new THREE.MeshPhysicalMaterial({color:0xffffff,transparent:true,opacity:.06,roughness:.05,clearcoat:1}));
  vid.position.z=.002;m.add(vid);return {m,c,g:c.getContext('2d'),tx,sw,sh:sw*9/16}}

// la notebook
const AN=3.2,FO=2.15,GR=.11;
const nb=new THREE.Group();esc.add(nb);
const base=new THREE.Mesh(new RoundedBoxGeometry(AN,GR,FO,6,.05),metal);base.position.y=GR/2;nb.add(base);
const tc=document.createElement('canvas');tc.width=1600;tc.height=640;const tg=tc.getContext('2d');
tg.fillStyle='#0c0b10';tg.fillRect(0,0,1600,640);
[14,14,13,12,10].forEach((n,f)=>{const w=1520/n;for(let i=0;i<n;i++){const x=40+i*w,y=20+f*122;
  tg.shadowColor='rgba(150,110,255,.9)';tg.shadowBlur=18;tg.fillStyle='#1b1a22';tg.beginPath();tg.roundRect(x+6,y+6,w-12,108,14);tg.fill()}});
const ttx=new THREE.CanvasTexture(tc);ttx.colorSpace=THREE.SRGBColorSpace;
const teclado=new THREE.Mesh(new THREE.PlaneGeometry(2.7,1.08),new THREE.MeshStandardMaterial({map:ttx,roughness:.6,metalness:.1,emissive:0x6a40ff,emissiveIntensity:0,emissiveMap:ttx}));
teclado.rotation.x=-Math.PI/2;teclado.position.set(0,GR+.002,-.28);nb.add(teclado);
const pad=new THREE.Mesh(new RoundedBoxGeometry(1.1,.004,.68,2,.002),new THREE.MeshPhysicalMaterial({color:0x34333c,metalness:.7,roughness:.25}));
pad.position.set(0,GR+.002,.62);nb.add(pad);
const bis=new THREE.Group();bis.position.set(0,GR,-FO/2+.02);nb.add(bis);
const LA=2.08,tapa=new THREE.Mesh(new RoundedBoxGeometry(AN,LA,.06,6,.03),metal);tapa.position.set(0,LA/2,-.03);bis.add(tapa);
const marco=new THREE.Mesh(new RoundedBoxGeometry(AN-.06,LA-.06,.01,4,.004),negro);marco.position.set(0,LA/2,.003);bis.add(marco);
const PN=pantallaNueva(3.0);PN.m.position.set(0,LA/2+.05,.01);bis.add(PN.m);
const pl=new THREE.PointLight(0x9a7bff,0,6,1.5);pl.position.set(0,1.1,.4);bis.add(pl);
const sNb=sombraSuave(5.2,3.6);sNb.position.y=-.01;nb.add(sNb);

// el PC: monitor grande con pie y torre con ventiladores morados (detrás y arriba de la notebook)
const pc=new THREE.Group();esc.add(pc);pc.position.set(0,1.3,-5.2);
const MW=4.2,MH=MW*9/16+.28;
const mon=new THREE.Group();mon.position.y=2.15;pc.add(mon);
mon.add(new THREE.Mesh(new RoundedBoxGeometry(MW+.12,MH,.12,6,.04),metal));
const mMarco=new THREE.Mesh(new RoundedBoxGeometry(MW+.04,MH-.08,.01,4,.004),negro);mMarco.position.z=.062;mon.add(mMarco);
const PM=pantallaNueva(MW-.1);PM.m.position.set(0,.06,.07);mon.add(PM.m);
const cuello=new THREE.Mesh(new RoundedBoxGeometry(.32,1.5,.16,4,.05),metal);cuello.position.set(0,.85,-.2);pc.add(cuello);
const pie=new THREE.Mesh(new RoundedBoxGeometry(1.7,.07,1.0,6,.03),metal);pie.position.set(0,.035,-.1);pc.add(pie);
const plM=new THREE.PointLight(0x9a7bff,0,9,1.5);plM.position.set(0,2.1,1.2);pc.add(plM);
const sPc=sombraSuave(9,4.5,.6);sPc.position.y=-.005;pc.add(sPc);
// torre: vidrio oscuro, tres ventiladores con anillo de luz y una línea de luz
const torre=new THREE.Group();torre.position.set(2.25,0,.4);torre.rotation.y=-.45;torre.scale.setScalar(.72);pc.add(torre);
const caja=new THREE.Mesh(new RoundedBoxGeometry(1.15,2.6,2.3,6,.05),new THREE.MeshPhysicalMaterial({color:0x0b0a12,metalness:.5,roughness:.2,clearcoat:1}));
caja.position.y=1.3;torre.add(caja);
const luzMor=new THREE.MeshBasicMaterial({color:0xa27dff,toneMapped:false});
const aspas=[];for(let i=0;i<3;i++){const g=new THREE.Group();g.position.set(0,.55+i*.75,1.16);torre.add(g);
  g.add(new THREE.Mesh(new THREE.TorusGeometry(.3,.025,12,48),luzMor));
  const a=new THREE.Group();for(let k=0;k<7;k++){const b=new THREE.Mesh(new THREE.BoxGeometry(.25,.07,.01),new THREE.MeshStandardMaterial({color:0x22203a,emissive:0x4a2db0,emissiveIntensity:.6}));
    b.position.x=.13;const r=new THREE.Group();r.rotation.z=k*Math.PI*2/7;b.rotation.x=.4;r.add(b);a.add(r)}g.add(a);aspas.push(a)}
const tira=new THREE.Mesh(new THREE.BoxGeometry(.02,2.4,.02),luzMor);tira.position.set(-.58,1.3,1.1);torre.add(tira);
const plT=new THREE.PointLight(0x8a60ff,0,5,1.5);plT.position.set(-1.2,1.3,0);torre.add(plT);

const borde=new THREE.DirectionalLight(0xa58bff,3);esc.add(borde);const llave=new THREE.DirectionalLight(0xffffff,1.2);llave.position.set(2,4,3);esc.add(llave);
esc.add(new THREE.AmbientLight(0x404060,.4));

// ---- tarjetas de vidrio: las ventanas reales que salen de la pantalla ----
function rr(g,x,y,w,h,r){g.beginPath();g.roundRect(x,y,w,h,r)}
const tarjetas={};
const imgs=[];
TARJ.forEach(c=>{const im=new Image();im.src='file://'+DIR+'/tarjeta-'+c.id+'.png';imgs.push(im);
  const [x,y,w,h]=c.recorte,P=40,cvs=document.createElement('canvas');cvs.width=w+2*P;cvs.height=h+2*P;
  const tx=new THREE.CanvasTexture(cvs);tx.colorSpace=THREE.SRGBColorSpace;tx.anisotropy=8;
  const k=PN.sw/1920,gw=(w+2*P)*k,gh=(h+2*P)*k;
  const m=new THREE.Mesh(new THREE.PlaneGeometry(gw,gh),new THREE.MeshBasicMaterial({map:tx,transparent:true,toneMapped:false,depthWrite:false,side:THREE.DoubleSide}));
  m.renderOrder=5;esc.add(m);
  // dónde nace: el mismo lugar de la ventana en la pantalla de la notebook
  const lx=(x+w/2)/1920-.5,ly=.5-(y+h/2)/1080;
  tarjetas[c.id]={c,im,cvs,tx,m,P,lx,ly,listo:false};
  im.onload=()=>{const g=cvs.getContext('2d'),R=Math.min(26,h*.18);
    g.shadowColor='rgba(150,110,255,.85)';g.shadowBlur=34;g.fillStyle='rgba(20,16,40,.9)';rr(g,P,P,w,h,R);g.fill();g.shadowBlur=0;
    g.save();rr(g,P,P,w,h,R);g.clip();g.drawImage(im,P,P,w,h);
    const lg=g.createLinearGradient(P,P,P,P+h);lg.addColorStop(0,'rgba(255,255,255,.16)');lg.addColorStop(.35,'rgba(255,255,255,0)');g.fillStyle=lg;g.fillRect(P,P,w,h);g.restore();
    g.lineWidth=3;g.strokeStyle='rgba(255,255,255,.35)';rr(g,P+1.5,P+1.5,w-3,h-3,R);g.stroke();tx.needsUpdate=true;tarjetas[c.id].listo=true}});
// [sale, llega, vuelve] y adónde va a flotar (posición, escala, giro)
const VUELO={dock:{s:5.75,l:6.9,v:13.06,pos:[.05,.8,1.1],esc:1.0,gy:.0,gx:-.35},
  eclipse:{s:7.75,l:8.9,v:13.18,pos:[1.15,2.15,.5],esc:1.25,gy:-.35,gx:.05},
  barra:{s:9.75,l:10.7,v:13.3,pos:[-.5,3.05,-.3],esc:.68,gy:.3,gx:.08}};
const ETQ={dock:['El dock','crece al pasar el mouse'],eclipse:['Eclipse','la IA de MoonOS'],barra:['Barra de juego','Super + G']};
const capa=document.getElementById('capa');
function el(html,cls=''){const d=document.createElement('div');d.className='ab '+cls;d.innerHTML=html;capa.appendChild(d);return d}
const etqs={};Object.keys(ETQ).forEach(k=>{etqs[k]=el('<b>'+ETQ[k][0]+'</b><i>'+ETQ[k][1]+'</i><div class="ln"></div>','etq')});
const tmpM=new THREE.Matrix4(),qOrig=new THREE.Quaternion(),qFin=new THREE.Quaternion(),pOrig=new THREE.Vector3(),eFin=new THREE.Euler();
function moverTarjeta(id,t){const T=tarjetas[id],V=VUELO[id],m=T.m;
  // posición sobre la pantalla (de donde sale y adonde vuelve)
  PN.m.updateWorldMatrix(true,false);pOrig.set(T.lx*PN.sw,T.ly*PN.sh,.015).applyMatrix4(PN.m.matrixWorld);
  PN.m.getWorldQuaternion(qOrig);
  const fl=Math.sin(t*1.1+V.s)*.045;
  const pFin=new THREE.Vector3(V.pos[0],V.pos[1]+fl,V.pos[2]);
  eFin.set(V.gx+Math.sin(t*.8+V.s)*.03,V.gy+Math.cos(t*.7+V.s)*.04,0);qFin.setFromEuler(eFin);
  let p=sale(pr(t,V.s,V.l));const ret=suave(pr(t,V.v,V.v+.75));p=p*(1-ret);
  m.visible=t>=V.s;
  m.position.lerpVectors(pOrig,pFin,p);m.position.z+=Math.sin(p*Math.PI)*.5;
  m.quaternion.slerpQuaternions(qOrig,qFin,p);
  m.scale.setScalar(mix(1,V.esc,p));
  m.material.opacity=t<V.v+.6?1:1-pr(t,V.v+.6,V.v+.75);
  // etiqueta debajo de la tarjeta, mientras está sola en su escena
  const e=etqs[id],fin={dock:7.45,eclipse:9.6,barra:11.06}[id],a=pr(t,V.l-.35,V.l)*(1-pr(t,fin-.25,fin));
  if(a>0.003){const q=m.position.clone();q.y-=(id==='barra'?.52:.3)*m.scale.x;q.project(cam);
    e.style.visibility='visible';e.style.opacity=a;
    e.style.transform='translate('+((q.x+1)/2*W)+'px,'+((1-q.y)/2*H+30+(1-sale(pr(t,V.l-.35,V.l+.2)))*40)+'px) translate(-50%,0)';
    e.querySelector('.ln').style.width=(sale(pr(t,V.l-.2,V.l+.4))*360)+'px'} else e.style.visibility='hidden'}

// ---- textos ----
function titulo(txt,tam){const e=el([...txt].map(c=>'<span class="mascara"><span>'+(c===' '?'&nbsp;':c)+'</span></span>').join(''),'titulo');
  e.style.fontSize=tam+'px';e._l=[...e.querySelectorAll('.mascara>span')];return e}
function revelar(e,t,t0,paso=.05,d=.6,sal=null){const n=e._l.length,luz=(t-t0-.45)/.9*(n+4)-2;e._l.forEach((s,i)=>{
  let y=(1-sale((t-t0-i*paso)/d))*115;if(sal!==null)y-=entra((t-sal-i*paso*.6)/.4)*115;s.style.transform='translateY('+y+'%)';
  const q=Math.max(0,1-Math.abs(i-luz)/1.6);s.style.color='rgb('+mix(255,215,q)+','+mix(255,200,q)+',255)'})}
function centro(e,x,y,a=1,b=0){e.style.visibility=a>.003?'visible':'hidden';e.style.opacity=a;
  e.style.transform='translate('+(W/2+x)+'px,'+(H/2+y)+'px) translate(-50%,-50%)';e.style.filter=b>.4?'blur('+b.toFixed(1)+'px)':'none'}
const T1=titulo('Tu PC',200),T2=titulo('merece',140),T3=titulo('algo mejor.',140);
const flash=document.getElementById('flash');
const logo=new Image();logo.src='file://'+DIR+'/moonos.png';imgs.push(logo);
window.listo=()=>document.fonts.check('80px Black')&&imgs.every(i=>i.complete)&&Object.values(tarjetas).every(x=>x.listo);
document.fonts.load('80px Black');document.fonts.load('40px Semi');

// cierre dentro de las pantallas: logo, MoonOS y la página
function pantallaFinal(P,a,t){if(a<=0)return;const g=P.g;g.save();g.globalAlpha=a;
  const r=g.createRadialGradient(960,500,0,960,540,1100);r.addColorStop(0,'#2a1866');r.addColorStop(1,'#07050f');g.fillStyle=r;g.fillRect(0,0,1920,1080);
  const s=1+golpe(t,14.43,.5)*.06;g.translate(960,540);g.scale(s,s);
  g.shadowColor='rgba(170,130,255,.9)';g.shadowBlur=70;g.drawImage(logo,-130,-370,260,260);
  g.font='170px Black';g.textAlign='center';g.fillStyle='#fff';g.shadowBlur=50;g.fillText('MoonOS',0,60);
  g.shadowBlur=0;g.font='64px Semi';g.fillStyle='#d6ccff';const u='moonoslinux.com';g.fillText(u.slice(0,Math.ceil(pr(t,13.9,14.4)*u.length)),0,200);
  g.restore()}

const cuadroImg=[new Image(),new Image()];
function cargar(i,P,carp,n){return new Promise(r=>{const im=cuadroImg[i];im.onload=()=>{P.g.drawImage(im,0,0,1920,1080);r()};im.onerror=()=>r();
  im.src='file://'+DIR+'/'+carp+'/'+String(n).padStart(5,'0')+'.jpg'})}

// cámara: posición y punto al que mira, con valores clave (movimientos lentos de anuncio)
const CAM=[[0,[-2.6,.7,4.6]],[3.5,[-1.2,1.0,4.3]],[5.4,[0,1.35,4.9]],[7.2,[.1,1.2,5.3]],[7.6,[.5,1.5,5.2]],[9.4,[1.25,2.0,5.3]],
  [9.75,[.6,2.3,5.6]],[10.9,[-.45,2.6,6.1]],[11.3,[-.4,2.65,6.6]],[13.0,[.2,2.9,14.2]],[15,[0,2.7,13.0]]];
const MIRA=[[0,[0,.35,0]],[3.5,[0,.55,-.2]],[5.4,[0,1.05,-.6]],[7.2,[.05,.85,.4]],[7.6,[.4,1.3,.2]],[9.4,[1.1,1.85,.2]],
  [9.75,[.4,2.1,0]],[10.9,[-.45,2.65,-.2]],[11.3,[-.4,2.55,-.5]],[13.0,[.15,2.6,-2.2]],[15,[0,2.5,-2.2]]];

window.pintar=async function(t,n){
  cielo(t,curva(t,[[0,.3],[3.6,.35],[5.4,.85],[15,1]]));
  await cargar(0,PN,'pantalla-nb',n);await cargar(1,PM,'pantalla-mon',n);
  const fin=pr(t,13.75,14.1);pantallaFinal(PN,fin,t);pantallaFinal(PM,fin,t);PN.tx.needsUpdate=true;PM.tx.needsUpdate=true;
  // la tapa se abre con el sonido que sube y la pantalla se enciende
  const ab=suave(pr(t,3.4,5.3));bis.rotation.x=mix(Math.PI/2,-0.2,ab);
  const lz=pr(t,4.2,5.0);PN.m.material.color.setScalar(lz*(1+golpe(t,5.4,.5)*.5));pl.intensity=lz*6;
  teclado.material.emissiveIntensity=.25+golpe(t,5.4,.6)*.6;
  // el PC aparece en la oscuridad cuando la cámara se aleja
  const pz=pr(t,11.0,12.2),pzS=suave(pz);pc.position.y=mix(.4,1.3,pzS);pc.visible=t>10.9;
  PM.m.material.color.setScalar(pr(t,11.6,12.3)*(1+golpe(t,12.25,.4)*.4));plM.intensity=pr(t,11.6,12.3)*7;
  luzMor.color.setRGB(.64*pzS,.49*pzS,1*pzS);plT.intensity=pzS*4;aspas.forEach((a,i)=>a.rotation.z=t*(6+i));
  borde.position.set(Math.cos(t*.6)*4,2.5,Math.sin(t*.6)*4-1);
  nb.rotation.y=curva(t,[[0,-.4],[3.5,-.18],[5.4,0],[11,0],[13,.12],[15,.05]]);
  nb.position.y=Math.sin(t*.9)*.02;
  const p=v3(t,CAM),q=v3(t,MIRA);cam.position.copy(p);cam.lookAt(q);
  cam.updateMatrixWorld();
  Object.keys(tarjetas).forEach(id=>moverTarjeta(id,t));
  ren.render(esc,cam);
  flash.style.opacity=golpe(t,5.4,.45)*.55+golpe(t,14.43,.35)*.25;

  // «Tu PC / merece / algo mejor.»: cada palabra entra lento y empuja a la anterior hacia arriba
  [T1,T2,T3].forEach(e=>e.style.visibility='hidden');
  if(t<3.9){const e2=sale(pr(t,1.2,1.8)),e3=sale(pr(t,2.3,2.9)),fuera=entra(pr(t,3.3,3.9)),bb=fuera*18,aa=1-fuera;
    revelar(T1,t,.2);centro(T1,0,-600-e2*140-e3*120,aa,bb);
    revelar(T2,t,1.2);centro(T2,0,-560+(1-e2)*110-e3*120,pr(t,1.2,1.3)*aa,bb);
    revelar(T3,t,2.3);centro(T3,0,-440+(1-e3)*110,pr(t,2.3,2.4)*aa,bb)}
};
window.preparado=true;
</script></body></html>`;

(async () => {
  if (!process.env.CUADROS || !fs.existsSync(path.join(dir, 'pantalla-nb'))) {
    armarPantalla(CONF.notebook, 'pantalla-nb'); armarPantalla(CONF.monitor, 'pantalla-mon');
  }
  armarTarjetas();
  const html = path.join(dir, 'aparatos.html');
  fs.writeFileSync(html, pagina);
  const b = await chromium.launch({ args: ['--allow-file-access-from-files', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: W, height: H } });
  p.on('pageerror', e => console.error('Error en la página:', e.message));
  await p.goto('file://' + html);
  await p.waitForFunction(() => window.preparado && window.listo(), null, { timeout: 60000 });
  if (process.env.CUADROS) {
    for (const s of process.env.CUADROS.split(',')) { await p.evaluate(([t, n]) => window.pintar(t, n), [+s, Math.round(+s * FPS)]);
      await p.screenshot({ path: path.join(dir, `ap-${s}.jpg`), type: 'jpeg', quality: 80 }); }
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
