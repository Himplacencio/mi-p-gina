// Video vertical «Ya puedes apoyar MoonOS» (TikTok, 1080×1920), con la voz que manda el dueño.
// La luna va creciendo a medida que se cuenta; en «puedes apoyar» llena la pantalla. La página es la de verdad (index.html en un celular).
//   node montar.js boceto <carpeta> [t1,t2,…]          fotos sueltas para mirar
//   node montar.js video <audio.wav> <salida.mp4>       FPS=30 o 60. Los segundos de cada frase están en E: con la voz lista, se calzan ahí.
const { chromium } = require('playwright'), { spawn, spawnSync } = require('child_process'), fs = require('fs'), path = require('path');
const [modo, a1, a2] = process.argv.slice(2), W = 1080, H = 1920, FPS = +(process.env.FPS || 30), RAIZ = path.resolve(__dirname, '../../../..');
const E = JSON.parse(fs.readFileSync(path.join(__dirname, 'tiempos.json'), 'utf8')), DUR = E.fin;
const img = f => `data:image/${f.endsWith('png') ? 'png' : 'jpeg'};base64,${fs.readFileSync(path.join(RAIZ, f)).toString('base64')}`;
const CAL = 'moonos/test-results/calamares-', PRUEBAS = [['uefi', 'PC moderno'], ['bios', 'PC antiguo'], ['dual-uefi', 'Junto a Windows'], ['dual-bios', 'Junto a Windows, PC antiguo']];
const p = s => s.split(' ').map(w => `<span class="w${w.includes('*') ? ' c' : ''}">${w.replace(/\*/g, '')}</span>`).join(' ');

async function paginaReal(b) {          // la página tal como se ve en un celular: arriba, y en «Apoya el proyecto»
  const g = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 1.8, isMobile: true, hasTouch: true }); await g.goto('file://' + path.join(RAIZ, 'index.html')); await g.waitForTimeout(1500);
  await g.addStyleTag({ content: '*{scroll-behavior:auto!important}' }); const foto = async () => 'data:image/jpeg;base64,' + (await g.screenshot({ type: 'jpeg', quality: 93 })).toString('base64'); const inicio = await foto(), medio = [];
  for (const y of [1500, 3600, 6200]) { await g.evaluate(y => scrollTo(0, y), y); await g.waitForTimeout(500); medio.push(await foto()); }
  await g.evaluate(() => { const r = document.getElementById('apoyar').getBoundingClientRect(); scrollTo(0, scrollY + r.top - 60); }); await g.waitForTimeout(1200); const apoyar = await foto();
  const bt = await g.evaluate(() => { const r = document.querySelector('[data-donate-label]').closest('a').getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; }); await g.close(); return { fotos: [inicio, ...medio, apoyar], bt };
}

const html = d => `<!doctype html><meta charset="utf8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Unbounded:wght@500;700&family=Manrope:wght@500;600;700&display=block"><style>
*{box-sizing:border-box;margin:0}body{width:${W}px;height:${H}px;overflow:hidden;background:#0b0920;color:#f1edff;font-family:Manrope}canvas,.crema{position:absolute;inset:0}
.crema{background:#f3ecd2;opacity:0}.t{position:absolute;left:78px;width:880px;font:700 104px/1.12 Unbounded;letter-spacing:-.035em}.t .w{display:inline-block;opacity:0;will-change:transform}.t .c{color:#f3ecd2}
.osc{color:#17122e}.osc .c{color:#5a3fe0}.m{font-size:78px}.s{font:600 42px/1.35 Manrope;letter-spacing:-.01em;color:#c9c0ee}
.prueba{position:absolute;left:78px;width:880px;height:150px;display:flex;align-items:center;gap:30px;border-top:2px solid #ffffff1f;opacity:0}.prueba img{width:190px;height:112px;object-fit:cover;border-radius:12px}.prueba b{font:600 40px Manrope;flex:1}.prueba i{width:54px;height:54px;border-radius:50%;background:#f3ecd2;display:grid;place-items:center}.prueba svg{width:30px}
#tel{position:absolute;left:260px;top:560px;width:560px;height:1179px;border-radius:78px;background:#0a0818;padding:14px;box-shadow:0 0 0 3px #17122e22,0 60px 120px #3c2f7a66;opacity:0}#pan{width:532px;height:1151px;border-radius:64px;overflow:hidden;position:relative;background:#0b0920}#cinta{position:absolute;left:0;top:0;width:532px}#cinta img{display:block;width:532px;height:1151px}
#dedo{position:absolute;width:110px;height:110px;margin:-55px;border-radius:50%;background:#ffffff55;border:4px solid #fff;opacity:0}#onda{position:absolute;border-radius:60px;border:5px solid #f3ecd2;opacity:0}
#dir{position:absolute;left:260px;width:560px;top:452px;height:74px;border-radius:40px;background:#17122e;color:#fff;font:600 34px/74px Manrope;text-align:center;opacity:0}
.fila{position:absolute;left:250px;width:720px;font:700 62px/1.15 Unbounded;letter-spacing:-.03em;opacity:0}
.fin{position:absolute;left:0;width:${W}px;text-align:center;opacity:0}
</style><canvas id="k" width="${W}" height="${H}"></canvas><div class="crema"></div>
<div class="t" id="a1" style="top:980px">${p('MoonOS es *gratis.*')}</div><div class="t m" id="a2" style="top:1262px;color:#c9c0ee">${p('Y lo va a seguir siendo.')}</div>
<div class="t m" id="b1" style="top:500px">${p('Hacerlo lleva *tiempo…*')}</div><div class="t m" id="b2" style="top:1390px">${p('y hacen falta *herramientas.*')}</div>
<div class="s" id="bs" style="position:absolute;left:78px;top:700px;opacity:0">Cada versión se prueba en PC virtuales:</div>${PRUEBAS.map(([c, n], i) => `<div class="prueba" style="top:${770 + i * 150}px"><img src="${img(CAL + c + '/2-calamares-instalando.png')}"><b>${n}</b><i><svg viewBox="0 0 24 24" fill="none" stroke="#17122e" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg></i></div>`).join('')}
<div class="t osc" id="c1" style="top:760px">${p('Ya puedes *apoyar* el proyecto.')}</div>
<div class="t osc m" id="d1" style="top:232px;font-size:66px">${p('Busca *«Apoya* *el* *proyecto»*')}</div><div id="dir">moonoslinux.com</div>
<div id="tel"><div id="pan"><div id="cinta">${d.fotos.map(f => `<img src="${f}">`).join('')}</div><div id="onda"></div><div id="dedo"></div></div></div>
<div class="t m" id="e1" style="top:470px">${p('Con eso *vamos* *a:*')}</div><div class="fila" style="top:760px">Comprar mejores herramientas</div><div class="fila" style="top:990px">Probar MoonOS en más equipos</div><div class="fila" style="top:1220px">Sacar más mejoras</div>
<div class="t m" id="f1" style="top:560px">${p('¿No puedes donar?')}</div><div class="t" id="f2" style="top:760px">${p('*No* *pasa* *nada.*')}</div><div class="s" id="f3" style="position:absolute;left:78px;width:860px;top:1100px;font-size:50px;color:#f1edff"><p>Úsalo.</p><p>Cuéntanos qué falla.</p><p>Compártelo.</p></div>
<div class="fin" id="g1" style="top:1120px;font:700 150px Unbounded;letter-spacing:-.04em">Gracias</div><div class="fin s" id="g2" style="top:1330px;font-size:46px">moonoslinux.com</div>
<script>
const E=${JSON.stringify(E)},W=${W},H=${H},BT=${JSON.stringify(d.bt)};const $=i=>document.getElementById(i),lim=x=>x<0?0:x>1?1:x,sal=x=>1-Math.pow(1-lim(x),4),sua=x=>{x=lim(x);return x*x*(3-2*x)},tr=(t,a,d)=>lim((t-a)/d),mez=(a,b,x)=>a+(b-a)*x;
// --- la luna: una esfera con cráteres propios, iluminada según la fase
const R=300,N=R*2;let sem=11;const az=()=>(sem=(sem*16807)%2147483647)/2147483647,cr=[];for(let i=0;i<150;i++){let x,y,z,l;do{x=az()*2-1;y=az()*2-1;z=az()}while((l=Math.hypot(x,y,z))>1||l<.2);const r=.018+Math.pow(az(),5)*.2;cr.push([x/l,y/l,z/l,r,.35+az()*.65])}
const mar=[];for(const m of [[-.42,-.38,.34],[-.12,-.52,.24],[.22,-.30,.27],[.46,-.12,.20],[-.55,.05,.30],[-.22,.02,.18],[.62,.16,.15],[-.38,.40,.16]])mar.push(m)
const nx=new Float32Array(N*N),ny=new Float32Array(N*N),nz=new Float32Array(N*N),al=new Float32Array(N*N),bo=new Float32Array(N*N);
const gr=new Float32Array(65*65).map(()=>az()),ru=(x,y)=>{const f=(a)=>((a%64)+64)%64,i=Math.floor(x),j=Math.floor(y),u=x-i,v=y-j,s=u*u*(3-2*u),q=v*v*(3-2*v),g=(a,b)=>gr[f(b)*65+f(a)];return mez(mez(g(i,j),g(i+1,j),s),mez(g(i,j+1),g(i+1,j+1),s),q)};
for(let j=0;j<N;j++)for(let i=0;i<N;i++){const k=j*N+i,x=(i+.5-R)/(R-2),y=(j+.5-R)/(R-2),d=x*x+y*y;if(d>1.02)continue;const z=Math.sqrt(Math.max(0,1-d));let px=x,py=y,pz=z,oc=0,a=.86+.10*ru(x*7+20,y*7+20)+.08*ru(x*22+9,y*22+4)+.05*ru(x*60,y*60);
 for(const m of mar){const q=Math.hypot(x-m[0],y-m[1])/m[2]+.75*(ru(x*7+m[2]*50,y*7)-.5)+.3*(ru(x*19,y*19+m[2]*30)-.5);if(q<1)oc=Math.max(oc,sua((1-q)*2.2))}a-=.27*oc;
 px+=(ru(x*40+3,y*40)-.5)*.10;py+=(ru(x*40,y*40+31)-.5)*.10;
 for(const c of cr){const ex=x-c[0],ey=y-c[1],ez=z-c[2],q=Math.sqrt(ex*ex+ey*ey+ez*ez)/c[3];if(q<1.35){const s=q<1?Math.sin(q*Math.PI*.98)*-.55*q:.42*(1.35-q)/.35;px+=ex/c[3]*s*c[4]*.8;py+=ey/c[3]*s*c[4]*.8;if(q>.86&&q<1.12)a+=.05*c[4]}}
 const l=Math.hypot(px,py,pz);nx[k]=px/l;ny[k]=py/l;nz[k]=pz/l;al[k]=a;bo[k]=lim((1-Math.sqrt(d))*(R-2)+.5)}
const lc=document.createElement('canvas');lc.width=lc.height=N;const lx=lc.getContext('2d'),im=lx.createImageData(N,N);
function luna(f){const g=Math.PI*(1-f),sx=Math.sin(g)*.96,sy=-Math.sin(g)*.28,sz=Math.cos(g),D=im.data;for(let k=0;k<N*N;k++){if(!bo[k]){D[k*4+3]=0;continue}let b=nx[k]*sx+ny[k]*sy+nz[k]*sz;b=b>0?Math.pow(b,.62)*1.12:0;const v=al[k]*b,q=k*4;D[q]=Math.min(255,13+246*v);D[q+1]=Math.min(255,12+238*v);D[q+2]=Math.min(255,34+196*v);D[q+3]=255*bo[k]}lx.putImageData(im,0,0)}
const est=[];for(let i=0;i<150;i++)est.push([az()*W,az()*H,.6+az()*1.7,az()*6.28,.2+az()*.6]);const c=$('k').getContext('2d');c.imageSmoothingQuality='high';
function cielo(t,x,y,r,f,v){const g=c.createLinearGradient(0,0,0,H);g.addColorStop(0,'#0b0920');g.addColorStop(.55,'#120d33');g.addColorStop(1,'#1d1450');c.fillStyle=g;c.fillRect(0,0,W,H);for(const s of est){c.globalAlpha=s[4]*(.65+.35*Math.sin(t*1.3+s[3]));c.fillStyle='#fff';c.beginPath();c.arc(s[0],(s[1]-t*5+H)%H,s[2],0,7);c.fill()}c.globalAlpha=1;
 if(v<=0||r<2)return;const h=c.createRadialGradient(x,y,r*.6,x,y,r*2.3);h.addColorStop(0,'rgba(243,236,210,'+(.10+.24*f)*v+')');h.addColorStop(1,'rgba(243,236,210,0)');c.fillStyle=h;c.fillRect(0,0,W,H);luna(f);c.globalAlpha=v;c.drawImage(lc,x-r,y-r,r*2,r*2);c.globalAlpha=1}
// las palabras entran una por una y el bloque entero se va hacia arriba
function txt(id,t,a,z,paso=.085){const e=$(id),v=t>=a-.05&&t<z+.35;e.style.display=v?'':'none';if(!v)return;const s=sua(tr(t,z,.32));e.style.transform='translateY('+(-70*s)+'px)';e.style.opacity=1-s;[...e.children].forEach((w,i)=>{const x=sal(tr(t,a+i*paso,.5));w.style.opacity=x;w.style.transform='translateY('+(1-x)*56+'px)'})}
function pinta(t){
 // fase y lugar de la luna
 const f=mez(.10,.20,sua(tr(t,0,E.b1)))+.12*sua(tr(t,E.b1,E.c1-E.b1))+.30*sua(tr(t,E.e1,E.f1-E.e1))+.38*sua(tr(t,E.f1,E.g1-E.f1));
 let x=540,y=560,r=300;const m=sua(tr(t,E.b1-.35,.8));x=mez(x,800,m);y=mez(y,330,m);r=mez(r,120,m);const ll=Math.pow(tr(t,E.c1-.55,.62),2.2);x=mez(x,540,ll);y=mez(y,960,ll);r=mez(r,1500,ll);let v=1;
 if(t>E.e1-.7){x=800;y=330;r=120}if(t>E.g1-.5){const q=sua(tr(t,E.g1-.5,1));x=mez(800,540,q);y=mez(330,640,q);r=mez(120,330,q)}
 const cre=Math.min(sua(tr(t,E.c1-.16,.2)),1-sua(tr(t,E.e1-.45,.4)));if(cre<1)cielo(t,x,y,r,t>E.e1-.7?f:f+.68*ll,v);document.querySelector('.crema').style.opacity=cre;
 txt('a1',t,E.a1,E.b1-.35);txt('a2',t,E.a2,E.b1-.35);txt('b1',t,E.b1,E.c1-.6);txt('b2',t,E.b2,E.c1-.6);txt('c1',t,E.c1,E.d1-.3);txt('d1',t,E.d2,E.e1-.45);txt('e1',t,E.e1,E.f1-.35);txt('f1',t,E.f1,E.g1-.45);txt('f2',t,E.f2,E.g1-.45);
 const sb=sua(tr(t,E.c1-.6,.3));$('bs').style.opacity=sua(tr(t,E.b1+.45,.35))*(1-sb);document.querySelectorAll('.prueba').forEach((e,i)=>{const a=E.b1+.6+i*.22,q=sal(tr(t,a,.5));e.style.opacity=q*(1-sb);e.style.transform='translateY('+((1-q)*40-70*sb)+'px)';const k=sal(tr(t,a+.35,.4));e.querySelector('i').style.transform='scale('+k+')'});
 // el celular con la página
 const en=sal(tr(t,E.d1-.1,.8)),sa=sua(tr(t,E.e1-.45,.35));$('tel').style.opacity=lim(en*3)*(1-sa);$('tel').style.transform='translateY('+((1-en)*900+sa*200)+'px)';$('dir').style.opacity=sal(tr(t,E.d1+.15,.4))*(1-sa);
 const ba=sua(tr(t,E.d2-.15,1.5)),yy=ba*4*1151,ve=Math.abs(sua(tr(t+.02,E.d2-.15,1.5))-ba)*4*1151;$('cinta').style.transform='translateY('+(-yy)+'px)';$('cinta').style.filter=ve>12?'blur('+Math.min(7,ve/26)+'px)':'none';
 const z=532/390,cx=(BT[0]+BT[2]/2)*z,cy=(BT[1]+BT[3]/2)*z,to=E.toca,da=sua(tr(t,to-.55,.4))*(1-sua(tr(t,to+.35,.3))),ap=1-.16*Math.sin(Math.PI*tr(t,to-.05,.3)),d=$('dedo');d.style.left=mez(cx+130,cx,sua(tr(t,to-.55,.5)))+'px';d.style.top=mez(cy+240,cy,sua(tr(t,to-.55,.5)))+'px';d.style.opacity=da;d.style.transform='scale('+ap+')';
 const on=tr(t,to+.1,.7),o=$('onda'),gx=on*26;o.style.opacity=on>0&&on<1?1-on:0;Object.assign(o.style,{left:BT[0]*z-gx+'px',top:BT[1]*z-gx+'px',width:BT[2]*z+2*gx+'px',height:BT[3]*z+2*gx+'px'});
 // la lista: cada línea se enciende cuando se dice; a su lado, la luna creciendo
 const se=sua(tr(t,E.f1-.35,.32));document.querySelectorAll('.fila').forEach((e,i)=>{const a=E['l'+(i+1)],q=sal(tr(t,a-.1,.5)),n=E['l'+(i+2)]||E.f1;const ap=i<2?sua(tr(t,n-.1,.35)):0;e.style.opacity=q*(1-.55*ap)*(1-se);e.style.transform='translateY('+((1-q)*50-70*se)+'px)';if(q>0&&se<1){luna([.28,.56,.94][i]);c.globalAlpha=q*(1-.45*ap)*(1-se);const u=76+(1-q)*-20;c.drawImage(lc,150-u,parseFloat(e.style.top)+72-u-70*se,u*2,u*2);c.globalAlpha=1}});
 const sf=sua(tr(t,E.g1-.45,.32));[...$('f3').children].forEach((e,i)=>{const q=sal(tr(t,E['m'+(i+1)]-.08,.45));e.style.opacity=q*(1-sf);e.style.transform='translateX('+(1-q)*-40+'px)';e.style.marginTop='22px'});
 const q1=sal(tr(t,E.g1,.7)),q2=sal(tr(t,E.g1+.7,.6));$('g1').style.opacity=q1;$('g1').style.transform='translateY('+(1-q1)*60+'px)';$('g2').style.opacity=q2;
}
</script>`;

(async () => {
  const b = await chromium.launch(); const d = await paginaReal(b); const doc = html(d);
  const abre = async () => { const g = await b.newPage({ viewport: { width: W, height: H } }); g.on('pageerror', e => { console.error('error en la página:', e.message); process.exit(1); }); await g.setContent(doc, { waitUntil: 'networkidle' }); await g.evaluate(async () => { await Promise.all(['700 80px Unbounded', '600 40px Manrope'].map(f => document.fonts.load(f))); if (!document.fonts.check('700 80px Unbounded')) throw Error('sin letra'); }); return g; };
  if (modo === 'boceto') { fs.mkdirSync(a1, { recursive: true }); const g = await abre(); for (const t of (a2 || '1,3').split(',').map(Number)) { await g.evaluate(t => pinta(t), t); await g.screenshot({ path: path.join(a1, t.toFixed(2).padStart(5, '0') + '.jpg'), type: 'jpeg', quality: 88 }); } await b.close(); return; }
  const n = Math.round(DUR * FPS), P = 4, T = fs.mkdtempSync(path.join(path.dirname(path.resolve(a2)), 'partes-'));
  await Promise.all([...Array(P)].map(async (_, k) => { const g = await abre(), i0 = Math.floor(n * k / P), i1 = Math.floor(n * (k + 1) / P), ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', '' + FPS, '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '12', '-pix_fmt', 'yuv420p', `${T}/${k}.mp4`], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let i = i0; i < i1; i++) { await g.evaluate(t => pinta(t), i / FPS); const f = await g.screenshot({ type: 'jpeg', quality: 95 }); if (!ff.stdin.write(f)) await new Promise(r => ff.stdin.once('drain', r)); } ff.stdin.end(); await new Promise(r => ff.on('close', r)); await g.close(); }));
  await b.close(); fs.writeFileSync(`${T}/l.txt`, [...Array(P)].map((_, k) => `file '${k}.mp4'`).join('\n'));
  const r = spawnSync('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', `${T}/l.txt`, '-i', a1, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-t', '' + DUR, '-movflags', '+faststart', a2], { stdio: 'inherit' }); fs.rmSync(T, { recursive: true }); process.exit(r.status);
})();
