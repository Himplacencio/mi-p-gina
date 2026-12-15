// Video «tres cabezas»: el meme de los tres gatos rehecho con personas cuya cabeza es un logo
// (Quantum Linux, el planeta y MoonOS). Mismo ritmo que el original (los cortes calzan con su música).
// Uso: node montar-cabezas.js <carpeta con quantum.png planeta.png moonos.png> <musica.wav> <salida.mp4>
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');

const [dir, musica, salida] = process.argv.slice(2);
const W = 1080, H = 1920, FPS = 30, DUR = 17.0;

const pagina = `<!DOCTYPE html><html><body style="margin:0;background:#000">
<canvas id="c" width="${W}" height="${H}"></canvas>
<script>
const W=${W},H=${H},c=document.getElementById('c'),g=c.getContext('2d');
const img={};let listas=0;
for(const n of ['quantum','planeta','moonos']){const i=new Image();i.onload=()=>listas++;i.src='file://${dir}/'+n+'.png';img[n]=i}
window.listo=()=>listas===3;
const ease=x=>1-Math.pow(1-Math.max(0,Math.min(1,x)),3);
// destello: sube de golpe en t0 y se apaga en d segundos
const flash=(t,t0,d)=>t<t0?0:Math.max(0,1-(t-t0)/d);
// mov: cuánto mueve la cabeza (0 = quieta, 1 = como el gato del centro del original); giro: inclinación de toda la persona
// pose: {dx,dy,rot,s} de la cabeza, sacada a mano de los cuadros del original (se suma a un temblor chico)
function persona(cx,base,esc,cabeza,t,fase,mov=0.35,giro=0,pose=null){
  g.save();g.translate(cx,base);g.rotate(giro);g.scale(esc,esc);
  // cuerpo de persona: chaqueta con hombros, brazos y cierre, en grises (como el blanco y negro del original)
  const gr=g.createLinearGradient(0,-380,0,420);gr.addColorStop(0,'#6a6a70');gr.addColorStop(1,'#18181b');
  g.fillStyle='#2e2e33';g.fillRect(-62,-400,124,110);                                  // cuello
  g.fillStyle=gr;g.beginPath();                                                        // torso y brazos
  g.moveTo(-90,-330);g.quadraticCurveTo(-250,-320,-300,-240);g.quadraticCurveTo(-345,-170,-350,40);
  g.lineTo(-360,420);g.lineTo(-250,420);g.lineTo(-245,60);g.lineTo(-235,420);g.lineTo(235,420);g.lineTo(245,60);
  g.lineTo(250,420);g.lineTo(360,420);g.lineTo(350,40);g.quadraticCurveTo(345,-170,300,-240);
  g.quadraticCurveTo(250,-320,90,-330);g.quadraticCurveTo(0,-290,-90,-330);g.closePath();g.fill();
  g.strokeStyle='rgba(0,0,0,.45)';g.lineWidth=6;                                      // costuras de las mangas
  g.beginPath();g.moveTo(-245,60);g.quadraticCurveTo(-255,-120,-290,-235);g.moveTo(245,60);g.quadraticCurveTo(255,-120,290,-235);g.stroke();
  g.fillStyle='#d9d9dc';g.beginPath();g.moveTo(-90,-330);g.lineTo(0,-200);g.lineTo(90,-330);g.quadraticCurveTo(0,-295,-90,-330);g.fill(); // polera
  g.fillStyle='#3a3a40';g.beginPath();g.moveTo(-90,-330);g.lineTo(-20,-150);g.lineTo(-40,420);g.lineTo(-150,420);g.lineTo(-170,-300);g.closePath();g.fill(); // solapas
  g.beginPath();g.moveTo(90,-330);g.lineTo(20,-150);g.lineTo(40,420);g.lineTo(150,420);g.lineTo(170,-300);g.closePath();g.fill();
  // cabeza: el logo, con un balanceo suave (como los gatos que mueven la cabeza)
  // la cabeza se acerca a la cámara y se aleja, se mece de lado a lado y se inclina (como los gatos)
  const p=t*4.2+fase, acerca=Math.pow(Math.sin(p),2);
  let dx=Math.sin(p*.5)*70*mov, dy=(Math.sin(p)*28-acerca*40)*mov, rot=Math.sin(p*.5+.6)*0.22*mov, zs=1+0.22*acerca*mov;
  if(pose){dx=pose.dx+Math.sin(p)*6;dy=pose.dy+Math.sin(p*1.3)*5;rot=pose.rot;zs=pose.s}
  g.translate(dx,-590+dy);g.rotate(rot);g.scale(zs,zs);
  g.shadowColor='rgba(0,0,0,.7)';g.shadowBlur=60;g.shadowOffsetY=20;
  g.beginPath();g.arc(0,0,215,0,Math.PI*2);g.fillStyle='#000';g.fill();g.shadowColor='transparent';
  g.save();g.beginPath();g.arc(0,0,215,0,Math.PI*2);g.clip();g.drawImage(img[cabeza],-215,-215,430,430);g.restore();
  g.strokeStyle='rgba(255,255,255,.18)';g.lineWidth=3;g.beginPath();g.arc(0,0,215,0,Math.PI*2);g.stroke();
  g.restore();
}
function fondo(luz){
  const r=g.createRadialGradient(W/2,H*.45,50,W/2,H*.45,H*.75);
  r.addColorStop(0,'rgb('+(28+luz*40)+','+(28+luz*40)+','+(32+luz*40)+')');r.addColorStop(1,'#050505');
  g.fillStyle=r;g.fillRect(0,0,W,H);
}
// ---- curvas: valores clave (segundo, valor) con interpolación suave, como en un editor de video ----
function curva(t,claves){if(t<=claves[0][0])return claves[0][1];
  for(let i=1;i<claves.length;i++){const[a,va]=claves[i-1],[b,vb]=claves[i];
    if(t<=b){const x=(t-a)/(b-a),e=x*x*(3-2*x);return va+(vb-va)*e}}return claves[claves.length-1][1]}
function camara(z,x,y,r){g.translate(W/2+x,H*.55+y);g.rotate(r);g.scale(z,z);g.translate(-W/2,-H*.55)}
// fotos del grupo (selfie): dos caras grandes arriba y una abajo inclinada; la segunda foto cambia de lugar
function grupo(t,cual){
  const t0=cual?2.4:0.3, z=curva(t,[[t0,1.08],[t0+.9,1.0]]);
  g.save();camara(z,0,0,cual?-.03:.03);
  if(!cual){persona(W*.27,H*.80,1.55,'quantum',t,0,.15,.08);persona(W*.76,H*.84,1.65,'planeta',t,2,.15,-.06);
            persona(W*.85,H*1.17,1.75,'moonos',t,4,.2,-.42);}
  else{persona(W*.25,H*.84,1.7,'planeta',t,0,.15,.05);persona(W*.78,H*.80,1.5,'quantum',t,2,.15,-.08);
       persona(W*.2,H*1.15,1.6,'moonos',t,4,.2,.38);}
  g.restore();
}
// primeros planos: cámara y cabeza del centro con sus valores clave (sacados del original)
const PLANOS={
  a:{t0:4.9,c:'planeta',i:'quantum',d:'moonos',   // se inclina hacia la cámara cada vez más y al final se echa atrás
     zoom:[[4.9,1.0],[6.4,1.28],[7.4,1.18]], cy:[[4.9,0],[6.4,-40],[7.4,-20]], cr:[[4.9,0],[7.4,0]],
     hs:[[4.9,1.0],[5.6,1.08],[6.4,1.3],[7.0,1.32],[7.4,1.18]], hy:[[4.9,0],[6.4,-90],[7.4,-50]],
     hr:[[4.9,-.10],[5.6,.06],[6.2,-.04],[6.9,.10],[7.4,.0]], hx:[[4.9,-30],[6.0,20],[7.4,-10]],
     izq:[[4.9,-.10],[5.5,.10],[7.4,.12]], der:[[4.9,.90],[7.4,.90]]},
  b:{t0:7.4,c:'quantum',i:'planeta',d:'moonos',   // sube y baja la cabeza (como el gato que mueve las orejas), cámara que entra despacio
     zoom:[[7.4,1.0],[9.6,1.12]], cy:[[7.4,0],[9.6,-20]], cr:[[7.4,0],[9.6,0]],
     hs:[[7.4,1.0],[9.6,1.06]], hy:[[7.4,0],[7.9,-35],[8.3,0],[8.8,-40],[9.2,-5],[9.6,-30]],
     hr:[[7.4,0],[8.1,-.06],[8.8,.05],[9.6,-.03]], hx:[[7.4,0],[9.6,0]],
     izq:[[7.4,.08],[9.6,.10]], der:[[7.4,.92],[9.6,.90]]},
  c:{t0:10.1,c:'moonos',i:'planeta',d:'quantum',  // se mece a la derecha, ladea la cabeza y al final la cámara se le acerca fuerte
     zoom:[[10.1,1.0],[11.4,1.06],[12.4,1.5]], cy:[[10.1,0],[12.4,-70]], cr:[[10.1,0],[11.4,.02],[12.4,.06]],
     hs:[[10.1,1.0],[11.0,1.06],[12.4,1.2]], hy:[[10.1,0],[10.8,-30],[11.5,10],[12.4,-60]],
     hr:[[10.1,0],[10.7,.14],[11.3,.04],[11.9,.16],[12.4,.08]], hx:[[10.1,0],[10.8,60],[11.5,20],[12.4,40]],
     izq:[[10.1,.10],[12.4,.06]], der:[[10.1,.88],[11.3,.95],[12.4,.92]]}};
function heroe(t,q){
  const P=PLANOS[q];g.save();
  camara(curva(t,P.zoom),Math.sin(t*9)*3,curva(t,P.cy),curva(t,P.cr));
  persona(W*curva(t,P.izq),H*.74,.95,P.i,t,1,.35);persona(W*curva(t,P.der),H*.74,.95,P.d,t,3,.35);
  persona(W*.5,H*.90,1.55,P.c,t,5,1,0,{dx:curva(t,P.hx),dy:curva(t,P.hy),rot:curva(t,P.hr),s:curva(t,P.hs)});
  g.restore();
}
// muro de «MoonOS» como una pared curva que gira (en el original es «Risa»), con la luna flotando al medio
function muro(t){
  g.fillStyle='#000';g.fillRect(0,0,W,H);const u=t-4.2;
  g.save();g.translate(W/2,H/2);g.rotate(-0.55+u*.35);
  g.font='900 118px Inter, Arial Black, sans-serif';g.textAlign='center';g.textBaseline='middle';
  for(let fila=-14;fila<=14;fila++){const y=fila*140, k=1+0.35*Math.pow(Math.abs(y)/1100,2);   // las orillas se ven más cerca (pared curva)
    const dx=((fila%2)?1:-1)*u*380;
    g.save();g.translate(0,y*k);g.scale(k*(1+u*.4),k*(1+u*.4));
    for(let col=-6;col<=6;col++){g.fillStyle=(fila+col)%3?'#ececec':'#e8d3a0';g.fillText('MoonOS',col*460+dx+(fila%2)*230,0)}
    g.restore()}
  g.restore();
  if(u>.25){const a=ease((u-.25)/.2),x=W/2+Math.sin(u*6)*40,y=H*.5-u*60;   // la luna flota como la cámara de fotos del original
    g.save();g.globalAlpha=a;g.shadowColor='#000';g.shadowBlur=40;g.beginPath();g.arc(x,y,120,0,Math.PI*2);g.clip();
    g.drawImage(img.moonos,x-120,y-120,240,240);g.restore()}
}
// final con la luz: dos letras que se turnan (gruesa con rayos de lado y una alta y rayada) y apagones
function letrero(t){
  g.fillStyle='#0a0a0c';g.fillRect(0,0,W,H);
  const u=t-12.4, paso=Math.floor(u/.14)%4;   // 0 gruesa con rayos, 1 apagada, 2 alta, 3 apagada
  const fin=curva(t,[[13.7,1],[14.0,0]]);
  g.save();g.translate(W/2,H/2);g.globalAlpha=fin;
  if(paso===0){for(let i=0;i<14;i++){const lado=i%2?1:-1,ang=(i-7)*.04+Math.sin(u*5)*.05;
      g.save();g.rotate(ang);const gr=g.createLinearGradient(0,0,lado*W,0);gr.addColorStop(0,'rgba(255,255,255,.35)');gr.addColorStop(1,'rgba(255,255,255,0)');
      g.fillStyle=gr;g.fillRect(lado>0?0:-W,-14-i*2,W,28+i*4);g.restore()}
    g.shadowColor='#fff';g.shadowBlur=60;g.font='italic 900 170px Inter, Arial Black, sans-serif';g.textAlign='center';g.textBaseline='middle';
    g.fillStyle='#f2f2f2';g.fillText('MoonOS',0,0)}
  else if(paso===2){for(let i=0;i<40;i++){g.rotate(Math.PI*2/40);g.fillStyle='rgba(255,255,255,.06)';g.beginPath();g.moveTo(0,0);g.lineTo(H,-30);g.lineTo(H,30);g.fill()}
    g.save();g.scale(.55,2.2);g.shadowColor='#fff';g.shadowBlur=30;g.font='400 150px "Times New Roman", serif';g.textAlign='center';g.textBaseline='middle';
    g.fillStyle='#fff';g.fillText('MoonOS',0,0);g.restore()}
  else{g.font='900 170px Inter, Arial Black, sans-serif';g.textAlign='center';g.textBaseline='middle';
    g.strokeStyle='rgba(255,255,255,.18)';g.lineWidth=3;g.strokeText('MoonOS',0,0)}
  g.restore();g.globalAlpha=1;
}
// tarjeta final, como la del original: el logo y una barra que se abre con un efecto de falla (rojo y celeste)
function cierre(t){
  g.fillStyle='#0f0f1a';g.fillRect(0,0,W,H);const u=t-14.0;
  g.globalAlpha=ease(u/.3);
  g.save();g.beginPath();g.arc(W/2,H*.40,170,0,Math.PI*2);g.clip();g.drawImage(img.moonos,W/2-170,H*.40-170,340,340);g.restore();
  g.font='800 96px Inter, Arial, sans-serif';g.textAlign='center';g.fillStyle='#fff';g.fillText('MoonOS',W/2,H*.40+270);
  const y=H*.40+360,w=640*ease((u-.15)/.5),fal=Math.max(0,1-(u-.15)/.6)*40;
  if(w>4){g.fillStyle='#ff2d55';g.fillRect(W/2-w/2-fal,y-fal*.6,w,90);g.fillStyle='#25f4ee';g.fillRect(W/2-w/2+fal,y+fal*.6,w,90);
    g.fillStyle='#fff';g.beginPath();g.roundRect(W/2-w/2-8,y-8,w+16,106,22);g.fill();
    g.fillStyle='#14141f';g.beginPath();g.roundRect(W/2-w/2,y,w,90,16);g.fill()}
  if(u>.8){g.font='500 42px Inter, Arial, sans-serif';g.fillStyle='#e8d3a0';g.fillText('🔍  moonoslinux.com',W/2,y+60)}
  g.globalAlpha=1;
}
// barrido: paneles blancos que pasan de derecha a izquierda (como la transición del original)
function barrido(t){const u=(t-9.6)/.6;if(u<0||u>1)return;
  for(let i=0;i<3;i++){const x=W*1.2-ease(u*1.2-i*.1)*W*1.9;const gr=g.createLinearGradient(x,0,x+300,0);
    gr.addColorStop(0,'rgba(250,250,250,.98)');gr.addColorStop(1,'rgba(170,170,170,.9)');g.fillStyle=gr;g.fillRect(x+i*120,0,300,H)}}
function grano(){g.fillStyle='rgba(255,255,255,.025)';for(let i=0;i<500;i++)g.fillRect(Math.random()*W,Math.random()*H,2,2)}
window.pintar=(t)=>{
  g.globalAlpha=1;
  if(t<4.2){fondo(0);grupo(t,t>=2.4?1:0);const b=Math.max(flash(t,.3,.95),flash(t,2.4,.95));
    g.fillStyle='rgba(0,0,0,'+(1-b*0.92)+')';g.fillRect(0,0,W,H);}
  else if(t<4.9){muro(t)}
  else if(t<7.4){fondo(.3);heroe(t,'a');
    if(t<5.6){const a=1-(t-4.9)/.7;g.save();g.globalAlpha=a;g.beginPath();g.arc(W/2,H*.55-(t-4.9)*150,120,0,Math.PI*2);g.clip();
      g.drawImage(img.moonos,W/2-120,H*.55-(t-4.9)*150-120,240,240);g.restore()}}
  else if(t<10.1){fondo(.3);if(t<9.95)heroe(t,'b');else heroe(t,'c');barrido(t)}
  else if(t<12.4){fondo(.35);heroe(t,'c')}
  else if(t<14.0){letrero(t)}
  else cierre(t);
  const f=Math.max(flash(t,4.9,.7),flash(t,7.4,.7),flash(t,12.4,.45));
  if(f>0&&t>=4.9){g.fillStyle='rgba(255,255,255,'+f+')';g.fillRect(0,0,W,H)}
  // viñeta
  const v=g.createRadialGradient(W/2,H/2,H*.3,W/2,H/2,H*.75);v.addColorStop(0,'rgba(0,0,0,0)');v.addColorStop(1,'rgba(0,0,0,.6)');
  g.fillStyle=v;g.fillRect(0,0,W,H);grano();
};
</script></body></html>`;

(async () => {
  const fs = require('fs');
  const html = path.join(dir, 'cabezas.html');
  fs.writeFileSync(html, pagina);
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: W, height: H } });
  await p.goto('file://' + html);
  await p.waitForFunction(() => window.listo());
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-',
    '-i', musica, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p',
    '-c:a', 'aac', '-b:a', '192k', '-af', 'apad', '-t', String(DUR), salida], { stdio: ['pipe', 'inherit', 'inherit'] });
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
