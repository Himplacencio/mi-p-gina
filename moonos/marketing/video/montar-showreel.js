// Video «showreel» de MoonOS al ritmo del sonido chariots, al estilo de un showreel de motion design:
// textos que se revelan con máscara, elementos que entran y empujan al siguiente, una cámara que sigue
// lo importante y objetos que se transforman para abrir la escena que viene. Imágenes del escritorio Noche.
// Uso: node montar-showreel.js <carpeta con escritorio.png isla.png eclipse.png barra.png apps.png moonos.png> <audio> <salida.mp4>
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');

const [dir, audio, salida] = process.argv.slice(2);
const W = 1080, H = 1920, FPS = 30, DUR = 15.0;
const NOMBRES = ['escritorio', 'isla', 'eclipse', 'barra', 'apps', 'moonos'];

const pagina = `<!DOCTYPE html><html><head><style>
@font-face{font-family:I;src:url(file:///usr/share/fonts/opentype/inter/Inter-Black.otf)}
@font-face{font-family:S;src:url(file:///usr/share/fonts/opentype/inter/Inter-SemiBold.otf)}
@font-face{font-family:M;src:url(file:///usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf)}
body{margin:0;background:#000}</style></head><body>
<canvas id="c" width="${W}" height="${H}"></canvas><script>
const W=${W},H=${H},c=document.getElementById('c'),g=c.getContext('2d');
const img={};let listas=0;
for(const n of ${JSON.stringify(NOMBRES)}){const i=new Image();i.onload=()=>listas++;i.src='file://${dir}/'+n+'.png';img[n]=i}
window.listo=()=>listas===${NOMBRES.length}&&document.fonts.check('80px I');
document.fonts.load('80px I');document.fonts.load('40px S');document.fonts.load('30px M');
const cl=x=>Math.max(0,Math.min(1,x));
const eo=x=>1-Math.pow(1-cl(x),4);                 // sale rápido y frena (entradas)
const ei=x=>Math.pow(cl(x),3);                     // arranca lento y acelera (salidas)
const eio=x=>{x=cl(x);return x<.5?8*x*x*x*x:1-Math.pow(-2*x+2,4)/2};
const back=x=>{x=cl(x);const s=1.9;return 1+(s+1)*Math.pow(x-1,3)+s*Math.pow(x-1,2)}; // se pasa un poco y vuelve
const mix=(a,b,x)=>a+(b-a)*x;
// golpes del sonido (medidos): entradas y empujones calzan con estos segundos
const golpe=(t,t0,d=.25)=>t<t0?0:Math.max(0,1-(t-t0)/d);

// texto que aparece desde una máscara: sube detrás de una línea invisible
function revelar(txt,x,y,tam,t,t0,d=.45,fuente='I',color='#fff',alin='center'){
  const k=eo((t-t0)/d); if(k<=0)return;
  g.save();g.font=tam+'px '+fuente;g.textAlign=alin;g.textBaseline='alphabetic';
  const m=g.measureText(txt),w=m.width,x0=alin==='center'?x-w/2:x;
  g.beginPath();g.rect(x0-40,y-tam*1.05,w+80,tam*1.32);g.clip();
  g.shadowColor='rgba(0,0,0,.7)';g.shadowBlur=24;g.fillStyle=color;g.fillText(txt,x,y+(1-k)*tam*1.2);g.restore();
}
// texto letra por letra, cada una desde su máscara
function letras(txt,x,y,tam,t,t0,paso=.05,d=.4,color='#fff'){
  g.save();g.font=tam+'px I';const w=g.measureText(txt).width;let px=x-w/2;
  for(let i=0;i<txt.length;i++){const ch=txt[i],cw=g.measureText(ch).width,k=eo((t-t0-i*paso)/d);
    if(k>0){g.save();g.beginPath();g.rect(px-4,y-tam*1.05,cw+8,tam*1.3);g.clip();
      g.fillStyle=color;g.textAlign='left';g.fillText(ch,px,y+(1-k)*tam*1.15);g.restore()}
    px+=cw}
  g.restore();
}
function rrect(x,y,w,h,r){g.beginPath();g.roundRect(x,y,w,h,r)}
// tarjeta con una imagen (ventana de MoonOS), redondeada y con sombra
function tarjeta(im,cx,cy,w,rot=0,a=1,r=34){
  if(a<=0)return;const h=w*im.height/im.width;
  g.save();g.globalAlpha=a;g.translate(cx,cy);g.rotate(rot);
  g.shadowColor='rgba(0,0,0,.65)';g.shadowBlur=90;g.shadowOffsetY=40;rrect(-w/2,-h/2,w,h,r);g.fillStyle='#000';g.fill();
  g.shadowColor='transparent';g.save();rrect(-w/2,-h/2,w,h,r);g.clip();g.drawImage(im,-w/2,-h/2,w,h);g.restore();
  g.strokeStyle='rgba(255,255,255,.14)';g.lineWidth=3;rrect(-w/2,-h/2,w,h,r);g.stroke();g.restore();
}
// el escritorio visto por una cámara: (fx,fy) = punto del escritorio (0-1) que queda al centro, z = acercamiento
function escritorio(fx,fy,z,oscuro=0,desenfoque=0){
  const im=img.escritorio,base=H/im.height*z,w=im.width*base,h=im.height*base;
  g.save();if(desenfoque)g.filter='blur('+desenfoque+'px)';
  // la cámara no se sale del escritorio (si no, se verían bordes negros)
  const x=Math.min(0,Math.max(W-w,W/2-fx*w)),y=Math.min(0,Math.max(H-h,H/2-fy*h));
  g.drawImage(im,x,y,w,h);g.restore();
  if(oscuro){g.fillStyle='rgba(4,4,8,'+oscuro+')';g.fillRect(0,0,W,H)}
}
function fondoNoche(){escritorio(.5,.6,1.3,.55,26)}
function logo(cx,cy,r,a=1){if(a<=0)return;g.save();g.globalAlpha=a;g.beginPath();g.arc(cx,cy,r,0,Math.PI*2);g.clip();
  g.drawImage(img.moonos,cx-r,cy-r,r*2,r*2);g.restore()}
function etiqueta(txt,sub,t,t0,y=1640){revelar(txt,W/2,y,88,t,t0,.42);if(sub)revelar(sub,W/2,y+90,46,t,t0+.12,.42,'S','#b9b4cc')}
function grano(){g.save();g.globalAlpha=.05;for(let i=0;i<900;i++){g.fillStyle=Math.random()<.5?'#fff':'#000';
  g.fillRect(Math.random()*W,Math.random()*H,2,2)}g.restore()}

window.pintar=function(t){
  g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.filter='none';g.fillStyle='#000';g.fillRect(0,0,W,H);

  // ---- 1. «Windows»: aparece desde la máscara; una barra entra y lo empuja fuera ----
  if(t<1.75){
    g.fillStyle='#0a0a0c';g.fillRect(0,0,W,H);
    const emp=ei((t-1.15)/.3);                        // la barra empuja el texto a la izquierda
    g.save();g.translate(-emp*W*1.1,0);
    revelar('Windows',W/2,900,170,t,.1,.5);
    revelar('«No apagues tu PC»',W/2,1010,50,t,.35,.45,'S','#9a9aa6');
    g.restore();
    const bx=mix(W*1.05,W*.5,eo((t-1.05)/.35));       // la barra llega al centro...
    const bh=mix(26,H*1.02,eio((t-1.42)/.33));         // ...y crece hasta ser el fondo de la escena siguiente
    const bw=mix(520,W*1.02,eio((t-1.42)/.33));
    if(t>1.05){g.fillStyle='#1c1c1f';rrect(bx-bw/2,H*.5-bh/2,bw,bh,mix(13,0,cl((t-1.42)/.33)));g.fill()}
  }
  // ---- 2. «Linux»: la terminal sube y empuja el título hacia arriba ----
  else if(t<3.45){
    g.fillStyle='#1c1c1f';g.fillRect(0,0,W,H);
    const sube=eo((t-2.15)/.45);
    revelar('Linux',W/2,880-sube*260,170,t,1.8,.45);
    // la terminal
    const ty=mix(H+300,1050,sube),tw=880,th=460;
    if(t>2.15){g.save();g.translate(W/2,ty);const tiembla=golpe(t,2.95,.35)*Math.sin(t*90)*14;g.translate(tiembla,0);
      g.shadowColor='rgba(0,0,0,.6)';g.shadowBlur=60;rrect(-tw/2,-th/2,tw,th,30);g.fillStyle='#0d0d10';g.fill();g.shadowColor='transparent';
      for(let i=0;i<3;i++){g.beginPath();g.arc(-tw/2+46+i*36,-th/2+40,10,0,7);g.fillStyle=['#ff5f57','#febc2e','#28c840'][i];g.fill()}
      g.font='38px M';g.textAlign='left';
      const lin=[['$ sudo pacman -S nvidia',2.35,'#d8d8dc'],['error: conflicto de',2.95,'#ff6b6b'],['       dependencias',3.0,'#ff6b6b'],['$ ¿y ahora qué?',3.2,'#d8d8dc']];
      lin.forEach(([s,t0,col],i)=>{const n=Math.floor(cl((t-t0)/.35)*s.length);g.fillStyle=col;g.fillText(s.slice(0,n),-tw/2+50,-th/2+130+i*72)});
      g.restore()}
  }
  // ---- 3. la terminal se encoge hasta ser la luna; «MoonOS» letra por letra; la luna se abre al escritorio ----
  else if(t<5.4){
    g.fillStyle='#07060f';g.fillRect(0,0,W,H);
    const k=eio((t-3.45)/.45);                         // terminal -> círculo
    const cw=mix(880,300,k),ch=mix(460,300,k),cy=mix(1050,760,k);
    if(k<1){g.fillStyle='#0d0d10';rrect(W/2-cw/2,cy-ch/2,cw,ch,mix(30,150,k));g.fill()}
    const zoom=ei((t-4.95)/.45);                       // la cámara entra en la luna
    const r=mix(150,H*1.3,zoom);
    if(k>=1||t>3.8){logo(W/2,mix(cy,760,1),r,cl((t-3.75)/.15))}
    if(zoom>0){g.save();g.beginPath();g.arc(W/2,760,Math.max(0,r*.82-30),0,Math.PI*2);g.clip();escritorio(.5,.5,1+(1-zoom)*.4);g.restore()}
    g.save();g.globalAlpha=1-zoom;
    letras('MoonOS',W/2,1130,190,t,3.95,.06,.4);
    revelar('Para jugar. Gratis.',W/2,1250,60,t,4.45,.4,'S','#b9a8ff');
    g.restore();
  }
  // ---- 4. el escritorio: la cámara baja al dock y lo sigue ----
  else if(t<7.45){
    const k=eio((t-5.75)/.5),fy=mix(.5,.93,k),z=mix(1,1.9,k);
    const pulso=golpe(t,6.66,.2)*.05+golpe(t,6.86,.2)*.05;
    escritorio(.5,fy,z+pulso);
    if(t>5.4&&t<5.6){g.fillStyle='rgba(255,255,255,'+(1-(t-5.4)/.2)*.5+')';g.fillRect(0,0,W,H)}
    etiqueta('El dock','crece al pasar el mouse',t,6.03,760);
  }
  // ---- 5. la cámara sube rápido a la isla; la isla se abre y se vuelve su panel ----
  else if(t<9.6){
    const s=eio((t-7.45)/.4),fy=mix(.93,.03,s),z=mix(1.9,2.6,s);
    const abre=back((t-8.05)/.5);
    escritorio(.5,fy,z,cl((t-8.05)/.3)*.55,cl((t-8.05)/.3)*24);
    if(t>=8.05){const w=mix(240,900,abre),y=mix(130,880,eo((t-8.05)/.5));tarjeta(img.isla,W/2,y,w,0,1,mix(60,34,cl(abre)))}
    etiqueta('Tu música','con la letra en pantalla',t,8.3);
  }
  // ---- 6. Eclipse entra desde la derecha y empuja a la isla ----
  else if(t<11.06){
    fondoNoche();
    const e=eo((t-9.6)/.42);
    tarjeta(img.isla,mix(W/2,-W*.75,e),880,900,mix(0,-.12,e),1-cl((t-9.75)/.3));
    tarjeta(img.eclipse,mix(W*1.7,W/2,e),900,mix(920,960,golpe(t,10.14,.3)),mix(.15,0,e));
    etiqueta('Eclipse','la IA de MoonOS, con Super + J',t,9.8);
  }
  // ---- 7. la barra de juego cae desde arriba y empuja a Eclipse hacia abajo ----
  else if(t<12.25){
    fondoNoche();
    const e=back((t-11.06)/.5),f=ei((t-11.06)/.35);
    tarjeta(img.eclipse,W/2,mix(900,H*1.55,f),960,mix(0,.1,f));
    tarjeta(img.barra,W/2,mix(-700,880,e),980,mix(-.18,0,cl(e)));
    etiqueta('Barra de juego','Super + G: FPS y clips',t,11.3);
  }
  // ---- 8. todas las apps salen del centro y la barra queda atrás ----
  else if(t<13.06){
    fondoNoche();
    const e=back((t-12.25)/.45);
    tarjeta(img.barra,W/2,880,mix(980,700,eo((t-12.25)/.4)),0,1-cl((t-12.25)/.35));
    tarjeta(img.apps,W/2,880,mix(80,980,cl(e)*1+(e-1)*.4),0,cl((t-12.25)/.1));
    etiqueta('Todas tus apps','y la Tienda con Flathub',t,12.4);
  }
  // ---- 9. la ventana se encoge hasta la luna: cierre ----
  else{
    g.fillStyle='#07060f';g.fillRect(0,0,W,H);
    const k=eio((t-13.06)/.5);
    if(k<1){const w=mix(980,300,k),im=img.apps,h=mix(w*im.height/im.width,300,k);
      g.save();rrect(W/2-w/2,mix(880,760,k)-h/2,w,h,mix(34,150,k));g.clip();g.drawImage(im,W/2-w/2,mix(880,760,k)-h/2,w,h);g.restore()}
    const p=golpe(t,14.43,.35);
    logo(W/2,760,150*(1+p*.08),cl((t-13.4)/.15));
    letras('MoonOS',W/2,1130,190,t,13.45,.05,.38);
    revelar('moonoslinux.com',W/2,1260,64,t,13.8,.4,'S','#b9a8ff');
  }
  // viñeta y grano (como en el original)
  const v=g.createRadialGradient(W/2,H/2,H*.3,W/2,H/2,H*.78);v.addColorStop(0,'rgba(0,0,0,0)');v.addColorStop(1,'rgba(0,0,0,.5)');
  g.fillStyle=v;g.fillRect(0,0,W,H);grano();
};
</script></body></html>`;

(async () => {
  const html = path.join(dir, 'showreel.html');
  fs.writeFileSync(html, pagina);
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: W, height: H } });
  await p.goto('file://' + html);
  await p.waitForFunction(() => window.listo(), null, { timeout: 30000 });
  const solo = process.env.CUADROS;   // «CUADROS=1,6,9» saca solo esos segundos como imágenes (para revisar)
  if (solo) {
    for (const s of solo.split(',')) { await p.evaluate(t => window.pintar(t), +s);
      await p.screenshot({ path: path.join(dir, `cuadro-${s}.jpg`), type: 'jpeg', quality: 80 }); }
    await b.close(); return;
  }
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-',
    '-i', audio, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p',
    '-c:a', 'aac', '-b:a', '192k', '-t', String(DUR), salida], { stdio: ['pipe', 'inherit', 'inherit'] });
  const N = Math.round(DUR * FPS);
  for (let i = 0; i < N; i++) {
    await p.evaluate(t => window.pintar(t), i / FPS);
    const jpg = await p.screenshot({ type: 'jpeg', quality: 92 });
    if (!ff.stdin.write(jpg)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await b.close();
  console.log('Listo:', salida);
})();
