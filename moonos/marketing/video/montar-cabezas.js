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
function persona(cx,base,esc,cabeza,t,fase,mov=0.35,giro=0){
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
  const dx=Math.sin(p*.5)*70*mov, dy=(Math.sin(p)*28-acerca*40)*mov, rot=Math.sin(p*.5+.6)*0.22*mov, zs=1+0.22*acerca*mov;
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
function grupo(t,zoom){
  g.save();g.translate(W/2,H*.62);g.scale(zoom,zoom);g.translate(-W/2,-H*.62);
  // como la foto del principio del original: dos caras grandes arriba y una abajo al medio, inclinada, todos muy cerca
  persona(W*.27,H*.80,1.55,'quantum',t,0,.25,.08);persona(W*.76,H*.84,1.65,'planeta',t,2,.25,-.06);
  persona(W*.85,H*1.17,1.75,'moonos',t,4,.3,-.42);
  g.restore();
}
function heroe(t,t0,centro,izq,der){
  const z=1+0.06*(t-t0)+0.03*Math.pow(Math.sin(t*4.2),2);
  g.save();g.translate(W/2+Math.sin(t*13)*4,H*.6+Math.cos(t*11)*4);g.scale(z,z);g.translate(-W/2,-H*.6);
  // los de los lados se asoman y se esconden detrás del del centro
  const asoma=Math.sin(t*2.1)*60;
  persona(W*.12+asoma,H*.74,.95,izq,t,1,.5);persona(W*.88-asoma,H*.74,.95,der,t,3,.5);
  persona(W*.5,H*.90,1.55,centro,t,5,1);
  g.restore();
}
function muro(t){ // «MoonOS» repetido en diagonal, como el muro de texto del original
  g.fillStyle='#000';g.fillRect(0,0,W,H);
  g.save();g.translate(W/2,H/2);g.rotate(-0.5);g.scale(1+(t-4.2)*.5,1+(t-4.2)*.5);
  g.font='900 120px Inter, Arial Black, sans-serif';g.textAlign='center';g.textBaseline='middle';
  for(let fila=-12;fila<=12;fila++){const dx=((fila%2)?1:-1)*(t-4.2)*420;
    for(let col=-5;col<=5;col++){g.fillStyle=(fila+col)%3?'#e9e9e9':'#e8d3a0';g.fillText('MoonOS',col*470+dx+(fila%2)*235,fila*150)}}
  g.restore();
}
function rayos(t){ // luz que sale de atrás del nombre, con parpadeos a oscuras
  g.fillStyle='#0b0b0d';g.fillRect(0,0,W,H);
  g.save();g.translate(W/2,H/2);
  for(let i=0;i<48;i++){const a=i/48*Math.PI*2+t*.25;g.rotate(Math.PI*2/48);
    g.fillStyle='rgba(255,255,255,'+(0.05+0.05*Math.sin(i*1.7+t*3))+')';g.beginPath();g.moveTo(0,0);g.lineTo(H,-50);g.lineTo(H,50);g.fill()}
  g.restore();
  const s=1+.08*Math.sin((t-12.4)*2);g.save();g.translate(W/2,H/2);g.scale(s,s);
  g.shadowColor='#fff';g.shadowBlur=80;g.font='900 190px Inter, Arial Black, sans-serif';g.textAlign='center';g.textBaseline='middle';
  g.fillStyle='#f4f4f4';g.fillText('MoonOS',0,0);g.restore();
}
function cierre(t){ // final: el logo y la página, como la tarjeta del final del original
  g.fillStyle='#0f0f1a';g.fillRect(0,0,W,H);
  const a=ease((t-15)/.5);g.globalAlpha=a;
  g.save();g.beginPath();g.arc(W/2,H*.40,170,0,Math.PI*2);g.clip();g.drawImage(img.moonos,W/2-170,H*.40-170,340,340);g.restore();
  g.font='800 96px Inter, Arial, sans-serif';g.textAlign='center';g.fillStyle='#fff';g.fillText('MoonOS',W/2,H*.40+270);
  const y=H*.40+360,w=640*ease((t-15.3)/.6);
  g.fillStyle='#fff';g.beginPath();g.roundRect(W/2-w/2-8,y-8,w+16,96,22);g.fill();
  g.fillStyle='#14141f';g.beginPath();g.roundRect(W/2-w/2,y,w,80,16);g.fill();
  if(t>15.9){g.font='500 40px Inter, Arial, sans-serif';g.fillStyle='#e8d3a0';g.fillText('🔍  moonoslinux.com',W/2,y+54)}
  g.globalAlpha=1;
}
function grano(){g.fillStyle='rgba(255,255,255,.025)';for(let i=0;i<500;i++)g.fillRect(Math.random()*W,Math.random()*H,2,2)}
window.pintar=(t)=>{
  g.globalAlpha=1;
  if(t<4.2){fondo(0);grupo(t,1+t*.015);const b=Math.max(flash(t,.3,.9),flash(t,2.4,.9));
    g.fillStyle='rgba(0,0,0,'+(1-b*0.9)+')';g.fillRect(0,0,W,H);}
  else if(t<4.9){muro(t)}
  else if(t<7.4){fondo(.3);heroe(t,4.9,'planeta','quantum','moonos')}
  else if(t<10.1){fondo(.3);heroe(t,7.4,'quantum','planeta','moonos');
    if(t>9.6){const x=ease((t-9.6)/.5)*W*1.6-W*.3;g.fillStyle='rgba(235,235,235,.95)';g.fillRect(x-160,0,320,H)}}
  else if(t<12.4){fondo(.35);heroe(t,10.1,'moonos','quantum','planeta')}
  else if(t<15){rayos(t);if([13.0,13.4,13.8].some(s=>t>=s&&t<s+.12)){g.fillStyle='#000';g.fillRect(0,0,W,H)}}
  else cierre(t);
  const f=Math.max(flash(t,4.9,.6),flash(t,7.4,.6),flash(t,12.4,.5),flash(t,9.95,.3)*.6);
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
