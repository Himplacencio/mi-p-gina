// Video «showreel» de MoonOS (TikTok, 1080×1920, 15 s) al ritmo del sonido chariots, con el escritorio Noche.
//
// Pedido del dueño (16 de diciembre de 2026), con un showreel de motion design como referencia: texto que se
// revela desde una máscara, movimientos encadenados (un elemento entra y empuja al siguiente), una cámara que
// sigue lo importante y objetos que se transforman para abrir la escena siguiente. Después pidió «más diseño»,
// como los videos de Eclipse, Cenit y Estilo Noche: fondos con luz que se mueve, tarjetas de vidrio en 3D,
// brillos, botones y textos con estilo. Nada se copia de la referencia: todo está dibujado aquí y las ventanas
// son capturas reales de la máquina virtual de MoonOS.
//
// Uso: node montar-showreel.js <carpeta con escritorio.png isla.png eclipse.png barra.png apps.png moonos.png> <audio> <salida.mp4>
//      CUADROS=1,6.5 node montar-showreel.js <carpeta> - -      (solo saca esos segundos como imágenes)
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');

const [dir, audio, salida] = process.argv.slice(2);
const W = 1080, H = 1920, FPS = +(process.env.FPS || 60), DUR = 15.0;

const pagina = `<!DOCTYPE html><html><head><style>
@font-face{font-family:Black;src:url(file:///usr/share/fonts/opentype/inter/Inter-Black.otf)}
@font-face{font-family:Bold;src:url(file:///usr/share/fonts/opentype/inter/Inter-Bold.otf)}
@font-face{font-family:Semi;src:url(file:///usr/share/fonts/opentype/inter/Inter-SemiBold.otf)}
@font-face{font-family:Mono;src:url(file:///usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf)}
*{box-sizing:border-box}
body{margin:0;width:${W}px;height:${H}px;overflow:hidden;background:#05040b;font-family:Bold;color:#fff}
#cielo{position:absolute;inset:0}
.capa{position:absolute;left:0;top:0;width:${W}px;height:${H}px;transform-style:preserve-3d;perspective:1600px}
.ab{position:absolute;left:50%;top:50%;will-change:transform,opacity,filter}
.mascara{overflow:hidden;display:inline-block;padding:0 .005em .08em;margin:0 -.012em;vertical-align:bottom}
.mascara>span{display:inline-block;will-change:transform}
.titulo{font-family:Black;letter-spacing:-.045em;line-height:1;white-space:nowrap;text-align:center;transform:translate(-50%,-50%)}
.contorno{-webkit-text-stroke:3px rgba(255,255,255,.55);color:transparent}
.brillo{color:#fff;text-shadow:0 0 40px rgba(170,140,255,.75),0 0 120px rgba(120,80,255,.45)}
.brillo .mascara>span{transition:none}
.chip{display:flex;align-items:center;gap:22px;padding:26px 44px 26px 30px;border-radius:999px;white-space:nowrap;
  background:linear-gradient(180deg,rgba(255,255,255,.16),rgba(255,255,255,.05));border:2px solid rgba(255,255,255,.22);
  box-shadow:0 30px 80px rgba(0,0,0,.55),inset 0 2px 0 rgba(255,255,255,.25);backdrop-filter:blur(30px);transform:translate(-50%,-50%)}
.chip .ic{width:74px;height:74px;border-radius:50%;display:grid;place-items:center;font-family:Black;font-size:40px;
  background:radial-gradient(circle at 35% 30%,#cdb8ff,#7a52ff 60%,#3b1d9e);box-shadow:0 0 40px rgba(150,110,255,.8)}
.chip .tx{display:flex;flex-direction:column;gap:4px}.chip b{font-family:Black;font-size:56px;letter-spacing:-.03em}
.chip i{font-style:normal;font-family:Semi;font-size:34px;color:#cfc6ea}
.tarjeta{border-radius:40px;overflow:hidden;transform:translate(-50%,-50%);
  box-shadow:0 60px 140px rgba(0,0,0,.7),0 0 0 2px rgba(255,255,255,.12),0 0 120px rgba(140,100,255,.25)}
.tarjeta img{display:block;width:100%}
.tarjeta .reflejo{position:absolute;inset:-20%;background:linear-gradient(115deg,transparent 40%,rgba(255,255,255,.22) 50%,transparent 60%);}
#escritorio{position:absolute;left:0;top:0;transform-origin:0 0}
#escritorio img{display:block}
.terminal{width:900px;height:500px;border-radius:36px;background:linear-gradient(180deg,#17171c,#0c0c10);transform:translate(-50%,-50%);
  border:2px solid rgba(255,255,255,.1);box-shadow:0 60px 140px rgba(0,0,0,.7);padding:96px 52px 0;font-family:Mono;font-size:40px;line-height:1.75;overflow:hidden}
.terminal .pts{position:absolute;left:40px;top:34px;display:flex;gap:18px}.terminal .pts b{width:24px;height:24px;border-radius:50%}
.prog{width:620px;height:22px;border-radius:99px;background:rgba(255,255,255,.12);overflow:hidden;transform:translate(-50%,-50%)}
.prog b{display:block;height:100%;background:linear-gradient(90deg,#4aa3ff,#9ed0ff);border-radius:99px}
#luna{width:300px;height:300px;border-radius:50%;transform:translate(-50%,-50%);
  box-shadow:0 0 120px rgba(160,120,255,.9),0 0 300px rgba(120,80,255,.5)}
#luna img{width:100%;height:100%;border-radius:50%}
.anillo{border-radius:50%;border:3px solid rgba(190,160,255,.55);transform:translate(-50%,-50%);box-shadow:0 0 40px rgba(170,130,255,.6)}
.buscador{display:flex;align-items:center;gap:22px;width:760px;height:120px;padding:0 40px;border-radius:999px;transform:translate(-50%,-50%);
  background:rgba(255,255,255,.1);border:2px solid rgba(255,255,255,.25);box-shadow:0 30px 90px rgba(0,0,0,.5),0 0 60px rgba(150,110,255,.35);
  font-family:Semi;font-size:54px;color:#fff}
.cursor{width:56px;height:56px;transform:translate(-8px,-6px)}
.onda{border-radius:50%;border:4px solid #fff;transform:translate(-50%,-50%)}
#flash{position:absolute;inset:0;background:#fff;opacity:0;mix-blend-mode:screen}
#vineta{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 45%,transparent 45%,rgba(0,0,0,.55) 100%)}
</style></head><body>
<canvas id="cielo" width="${W}" height="${H}"></canvas>
<div class="capa" id="capa"></div>
<div id="flash"></div><div id="vineta"></div>
<script>
const W=${W},H=${H},DIR=${JSON.stringify(dir)};
const capa=document.getElementById('capa'),cielo=document.getElementById('cielo'),cx=cielo.getContext('2d');
const cl=x=>Math.max(0,Math.min(1,x)),pr=(t,a,b)=>cl((t-a)/(b-a)),mix=(a,b,p)=>a+(b-a)*p;
const sale=p=>1-Math.pow(1-cl(p),4),entra=p=>Math.pow(cl(p),3);
const suave=p=>{p=cl(p);return p<.5?8*p*p*p*p:1-Math.pow(-2*p+2,4)/2};
const rebote=p=>{p=cl(p);const c=1.6;return 1+(c+1)*Math.pow(p-1,3)+c*Math.pow(p-1,2)};
const golpe=(t,t0,d=.3)=>t<t0?0:Math.max(0,1-(t-t0)/d);
function el(html,cls='',padre=capa){const d=document.createElement('div');d.className='ab '+cls;d.innerHTML=html;padre.appendChild(d);return d}
// pone un elemento: x,y en px desde el centro de la pantalla; s escala; rx/ry/rz giros en grados; b desenfoque (movimiento)
function poner(e,o){const{x=0,y=0,s=1,rx=0,ry=0,rz=0,a=1,b=0,z=0}=o;e.style.opacity=a;e.style.visibility=a>.003?'visible':'hidden';
  e.style.transform='translate3d('+x+'px,'+y+'px,'+z+'px) translate(-50%,-50%) rotateX('+rx+'deg) rotateY('+ry+'deg) rotateZ('+rz+'deg) scale('+s+')';
  e.style.filter=b>.4?'blur('+b.toFixed(1)+'px)':'none'}
// título con máscara: cada letra sube desde atrás de una línea invisible
function mkTitulo(txt,tam,cls=''){const e=el([...txt].map(c=>'<span class="mascara"><span>'+(c===' '?'&nbsp;':c)+'</span></span>').join(''),'titulo '+cls);
  e.style.fontSize=tam+'px';e.style.transform='none';e._l=[...e.querySelectorAll('.mascara>span')];return e}
function revelar(e,t,t0,paso=.04,d=.45,sal=null){const n=e._l.length,luz=(t-t0-.35)/.7*(n+4)-2;
  e._l.forEach((s,i)=>{const k=sale((t-t0-i*paso)/d);let y=(1-k)*115;
  if(sal!==null){const q=entra((t-sal-i*paso*.6)/.3);y-=q*115}s.style.transform='translateY('+y+'%)';
  if(e.classList.contains('brillo')){const q=Math.max(0,1-Math.abs(i-luz)/1.6);s.style.color='rgb('+mix(255,215,q)+','+mix(255,200,q)+',255)';
    s.style.textShadow='0 0 '+(40+q*60)+'px rgba(190,160,255,'+(.6+q*.4)+')'}})}
function chip(ic,b,i){return el('<div class="ic">'+ic+'</div><div class="tx"><b>'+b+'</b>'+(i?'<i>'+i+'</i>':'')+'</div>','chip')}
function tarjeta(src,w){const e=el('<img src="file://'+DIR+'/'+src+'.png"><div class="reflejo"></div>','tarjeta');e.style.width=w+'px';e._r=e.querySelector('.reflejo');return e}
function reflejo(e,t,t0){e._r.style.transform='translateX('+mix(-80,80,suave(pr(t,t0,t0+.9)))+'%)'}

// ---- el cielo: luz que se mueve (nebulosa), estrellas y grano ----
const est=[...Array(160)].map((_,i)=>({x:Math.random()*W,y:Math.random()*H,r:Math.random()*2.2+.4,f:Math.random()*6}));
function pintarCielo(t,tono,fuerza=1){
  cx.fillStyle='#05040b';cx.fillRect(0,0,W,H);
  const manchas=[[.25,.3,tono[0]],[.8,.55,tono[1]],[.45,.85,tono[2]]];
  manchas.forEach(([fx,fy,col],i)=>{const x=W*(fx+.12*Math.sin(t*.5+i*2)),y=H*(fy+.06*Math.cos(t*.4+i));
    const r=cx.createRadialGradient(x,y,0,x,y,H*.55);r.addColorStop(0,col.replace('A',(.55*fuerza).toFixed(2)));r.addColorStop(1,'rgba(0,0,0,0)');
    cx.fillStyle=r;cx.fillRect(0,0,W,H)});
  est.forEach(s=>{cx.globalAlpha=(.35+.65*Math.abs(Math.sin(t*1.5+s.f)))*fuerza;cx.fillStyle='#fff';cx.beginPath();cx.arc(s.x,(s.y-t*12)%H+(s.y-t*12<0?H:0),s.r,0,7);cx.fill()});
  cx.globalAlpha=.06;for(let i=0;i<1400;i++){cx.fillStyle=Math.random()<.5?'#fff':'#000';cx.fillRect(Math.random()*W,Math.random()*H,2,2)}cx.globalAlpha=1;
}
const AZUL=['rgba(40,110,255,A)','rgba(20,60,200,A)','rgba(90,160,255,A)'],GRIS=['rgba(80,80,95,A)','rgba(50,50,60,A)','rgba(120,40,40,A)'],
      LILA=['rgba(120,70,255,A)','rgba(220,90,255,A)','rgba(60,90,255,A)'];

// ---- elementos ----
const esc=el('<img src="file://'+DIR+'/escritorio.png" width="3840" height="2160">','');esc.id='escritorio';esc.className='';
const winT=mkTitulo("Windows",175,'brillo'),winC=[0,1,2].map(()=>mkTitulo("Windows",175,'contorno'));
const winBar=el('<b></b>','prog'),winTxt=el('Actualizando… no apagues tu PC','');winTxt.style.cssText+='font-family:Semi;font-size:44px;color:#bcd4ff;white-space:nowrap';
const barra=el('','');barra.style.cssText+='background:linear-gradient(90deg,#1d1d23,#26262e);border-radius:999px;box-shadow:0 0 80px rgba(255,255,255,.25)';
const linT=mkTitulo('Linux',210,'brillo');
const term=el('<div class="pts"><b style="background:#ff5f57"></b><b style="background:#febc2e"></b><b style="background:#28c840"></b></div><div id="tl"></div>','terminal');
const tl=term.querySelector('#tl');
const luna=el('<img src="file://'+DIR+'/moonos.png">','');luna.id='luna';
const anillos=[0,1,2].map(i=>{const a=el('','anillo');a.style.width=a.style.height=(420+i*170)+'px';return a});
const moonT=mkTitulo('MoonOS',200,'brillo'),moonC=[0,1,2,3].map(()=>mkTitulo('MoonOS',200,'contorno'));
const lema=chip('✦','Para jugar. Gratis.','Basada en Arch Linux');
const cursor=el('<svg class="cursor" viewBox="0 0 24 24"><path d="M3 2l17 9-7 2-3 7z" fill="#fff" stroke="#000" stroke-width="1.4"/></svg>','');
const ondas=[0,1].map(()=>el('','onda'));
const cDock=chip('▦','El dock','crece al pasar el mouse');
const tIsla=tarjeta('isla',920),cIsla=chip('♪','Tu música','con la letra en pantalla');
const tEcl=tarjeta('eclipse',900),cEcl=chip('◐','Eclipse','la IA de MoonOS · Super + J');
const tBar=tarjeta('barra',1000),cBar=chip('▶','Barra de juego','Super + G · FPS y clips');
const tApp=tarjeta('apps',960),cApp=chip('⌘','Todas tus apps','y la Tienda con Flathub');
const finT=mkTitulo('MoonOS',190,'brillo'),busca=el('<span style="opacity:.7">⌕</span><span id="url"></span><span id="caret" style="width:4px;height:60px;background:#fff"></span>','buscador');
const url=busca.querySelector('#url'),caret=busca.querySelector('#caret');
const flash=document.getElementById('flash');
const fuera={a:0};
window.listo=()=>[...document.images].every(i=>i.complete&&i.naturalWidth)&&document.fonts.check('80px Black');
['80px Black','40px Semi','40px Mono','40px Bold'].forEach(f=>document.fonts.load(f));

// el escritorio visto por la cámara: (fx,fy) del escritorio al centro, z acercamiento (1 = alto completo)
function camara(fx,fy,z,a=1,b=0,clip=null){const s=H/2160*z,w=3840*s,h=2160*s;
  const x=Math.min(0,Math.max(W-w,W/2-fx*w)),y=Math.min(0,Math.max(H-h,H/2-fy*h));
  esc.style.transform='translate('+x+'px,'+y+'px) scale('+s+')';esc.style.opacity=a;esc.style.visibility=a>0?'visible':'hidden';
  esc.style.filter=b>.4?'blur('+(b/s).toFixed(1)+'px)':'none';esc.style.clipPath=clip?'circle('+(clip/s)+'px at '+((W/2-x)/s)+'px '+((760-y)/s)+'px)':'none';
  return {x,y,s}}

window.pintar=function(t){
  // todo escondido; cada escena muestra lo suyo
  [...capa.children].forEach(c=>{c.style.visibility='hidden';c.style.opacity=0});flash.style.opacity=0;

  if(t<1.75){                                    // ---- 1. Windows ----
    pintarCielo(t,AZUL,.9);
    const emp=entra(pr(t,1.15,1.45));             // la barra lo empuja a la izquierda (con estela de movimiento)
    const dx=-emp*W*1.2,b=emp*22;
    winC.forEach((c,i)=>{revelar(c,t,.05+i*.07);poner(c,{x:dx*(1-.12*i),y:-120+(i+1)*58,a:.35-.1*i,b})});
    revelar(winT,t,0);poner(winT,{x:dx,y:-120,s:1+.03*t,b});
    poner(winTxt,{x:dx,y:60,a:pr(t,.35,.6),b});poner(winBar,{x:dx,y:140,a:pr(t,.35,.6),b});
    winBar.firstChild.style.width=(12+pr(t,.4,1.6)*15)+'%';
    if(t>1.0){const llega=sale(pr(t,1.0,1.3)),crece=suave(pr(t,1.42,1.75));
      poner(barra,{x:mix(W,0,llega),a:1});barra.style.width=mix(560,W+40,crece)+'px';barra.style.height=mix(30,H+40,crece)+'px';
      barra.style.borderRadius=mix(30,0,crece)+'px';barra.style.boxShadow='0 0 '+mix(80,0,crece)+'px rgba(255,255,255,.3)'}
  }
  else if(t<3.45){                               // ---- 2. Linux: la terminal sube y empuja el título ----
    pintarCielo(t,GRIS,.7);
    term.style.width='900px';term.style.height='500px';term.style.borderRadius='36px';tl.style.opacity=1;
    const sube=sale(pr(t,2.15,2.6));
    revelar(linT,t,1.78);poner(linT,{y:mix(-140,-520,sube),s:mix(1,.78,sube)});
    const tiembla=golpe(t,2.95,.4)*Math.sin(t*95)*16;
    poner(term,{x:tiembla,y:mix(1100,140,sube),rx:mix(38,0,sube),b:mix(12,0,sube),a:pr(t,2.1,2.25)});
    const L=[['$ sudo pacman -S nvidia',2.35,'#e3e3e8'],['error: conflicto de',2.95,'#ff6b6b'],['       dependencias',3.0,'#ff6b6b'],['$ ¿y ahora qué?',3.18,'#e3e3e8']];
    tl.innerHTML=L.map(([s,t0,c])=>'<div style="color:'+c+';'+(c[1]==='f'?'text-shadow:0 0 22px rgba(255,80,80,.8)':'')+'">'+s.slice(0,Math.floor(pr(t,t0,t0+.3)*s.length))+'&nbsp;</div>').join('');
  }
  else if(t<5.4){                                // ---- 3. la terminal se vuelve la luna; MoonOS ----
    pintarCielo(t,LILA,pr(t,3.45,4.2));
    const k=suave(pr(t,3.45,3.9));
    if(k<1){poner(term,{y:mix(140,-200,k),a:1});term.style.width=mix(900,300,k)+'px';term.style.height=mix(500,300,k)+'px';
      term.style.borderRadius=mix(36,150,k)+'px';tl.style.opacity=1-k*3}
    const zoom=entra(pr(t,4.95,5.4));
    poner(luna,{y:-200,s:(1+golpe(t,4.0,.4)*.06)*mix(1,9,zoom),a:pr(t,3.75,3.9)});
    anillos.forEach((a,i)=>poner(a,{y:-200,s:mix(.6,1,sale(pr(t,3.9+i*.1,4.6+i*.1)))*mix(1,6,zoom),rz:t*30*(i%2?-1:1),a:pr(t,3.9+i*.1,4.2+i*.1)*.8*(1-zoom)}));
    moonC.forEach((c,i)=>{revelar(c,t,4.05+i*.06,.05);poner(c,{y:230+(i+1)*70,a:(.4-.09*i)*(1-zoom)})});
    revelar(moonT,t,3.95,.06);poner(moonT,{y:230,a:1-zoom,s:1+zoom*.3});
    poner(lema,{y:mix(560,470,sale(pr(t,4.45,4.85))),a:pr(t,4.45,4.7)*(1-zoom)});
    if(zoom>0)camara(.5,.5,mix(1.6,1,zoom),1,0,mix(0,1400,zoom));
  }
  else if(t<7.45){                               // ---- 4. el escritorio: la cámara sigue al mouse hasta el dock ----
    pintarCielo(t,LILA,.3);
    const k=suave(pr(t,5.75,6.35)),c=camara(.5,mix(.5,.94,k),mix(1,1.9,k)+golpe(t,6.66,.25)*.05+golpe(t,6.86,.25)*.05);
    flash.style.opacity=golpe(t,5.4,.35)*.7;
    // el mouse va al dock (en coordenadas del escritorio) y hace clic en los golpes
    const px=mix(1920,1700,pr(t,5.6,6.4))+Math.sin(t*3)*20,py=mix(1100,2080,suave(pr(t,5.6,6.3)));
    poner(cursor,{x:c.x+px*c.s-W/2+20,y:c.y+py*c.s-H/2+20,a:1,s:1.3});
    ondas.forEach((o,i)=>{const t0=[6.66,6.86][i],q=pr(t,t0,t0+.5);o.style.width=o.style.height='120px';
      poner(o,{x:c.x+px*c.s-W/2,y:c.y+py*c.s-H/2,s:.3+q*1.6,a:(t>t0?1-q:0)})});
    poner(cDock,{y:mix(-330,-420,sale(pr(t,6.03,6.4))),a:pr(t,6.03,6.25),rx:mix(-60,0,sale(pr(t,6.03,6.45)))});
  }
  else if(t<9.6){                                // ---- 5. latigazo a la isla; la isla se abre en la música ----
    pintarCielo(t,LILA,.6);
    const s=suave(pr(t,7.45,7.9)),ab=pr(t,8.05,8.6),vel=Math.sin(Math.PI*s);
    camara(.5,mix(.94,.02,s),mix(1.9,2.8,s),1-pr(t,8.1,8.5)*.6,vel*30+pr(t,8.05,8.4)*20);
    flash.style.opacity=golpe(t,8.05,.3)*.5;
    poner(tIsla,{y:mix(-860,-80,sale(ab)),s:mix(.22,1,rebote(ab)),rx:mix(-50,0,sale(ab)),a:pr(t,8.02,8.1)});
    tIsla.style.borderRadius=mix(200,40,sale(ab))+'px';reflejo(tIsla,t,8.4);
    poner(cIsla,{y:mix(720,640,sale(pr(t,8.3,8.7))),a:pr(t,8.3,8.5)});
  }
  else if(t<11.06){                              // ---- 6. Eclipse entra y empuja a la música ----
    pintarCielo(t,LILA,.8);camara(.5,.5,1.25,.35,26);
    const e=sale(pr(t,9.6,10.05)),sal=entra(pr(t,9.6,9.9));
    poner(tIsla,{x:mix(0,-1250,sal),y:-80,ry:mix(0,-40,sal),b:sal*16});reflejo(tIsla,t,8.4);
    poner(tEcl,{x:mix(1300,0,e),y:-60,ry:mix(45,0,e),s:1+golpe(t,10.14,.35)*.05,b:(1-e)*16});reflejo(tEcl,t,10.0);
    poner(cEcl,{x:mix(900,0,sale(pr(t,9.75,10.2))),y:640,a:1});poner(cIsla,{x:mix(0,-1100,sal),y:640,a:1-sal});
  }
  else if(t<12.25){                              // ---- 7. la barra de juego cae y empuja a Eclipse ----
    pintarCielo(t,LILA,.8);camara(.5,.5,1.25,.35,26);
    const e=rebote(pr(t,11.06,11.6)),f=entra(pr(t,11.06,11.4));
    poner(tEcl,{y:mix(-60,1500,f),rx:mix(0,-35,f),b:f*16});
    poner(tBar,{y:mix(-1400,-80,cl(e))+(e-1)*-200,rx:mix(50,0,sale(pr(t,11.06,11.6))),b:(1-cl(e))*16});reflejo(tBar,t,11.5);
    poner(cEcl,{y:mix(640,1500,f),a:1});poner(cBar,{y:mix(-1300,640,sale(pr(t,11.2,11.65))),a:1});
  }
  else if(t<13.06){                              // ---- 8. todas las apps salen del centro; la barra queda atrás ----
    pintarCielo(t,LILA,.9);camara(.5,.5,1.25,.35,26);
    const e=pr(t,12.25,12.7);
    poner(tBar,{y:-80,s:mix(1,.7,sale(e)),z:-300*e,a:1-pr(t,12.3,12.6),b:e*10});
    poner(tApp,{y:-60,s:mix(.08,1,rebote(e)),rz:mix(-8,0,sale(e)),a:pr(t,12.25,12.32)});reflejo(tApp,t,12.6);
    poner(cBar,{y:640,a:1-pr(t,12.25,12.45)});poner(cApp,{y:mix(760,640,sale(pr(t,12.4,12.8))),a:pr(t,12.4,12.6)});
  }
  else{                                          // ---- 9. la ventana se vuelve la luna; cierre ----
    pintarCielo(t,LILA,1);
    const k=suave(pr(t,13.06,13.55));
    if(k<1){poner(tApp,{y:mix(-60,-200,k),a:1});tApp.style.width=mix(960,300,k)+'px';tApp.style.height=mix(960*1560/2640,300,k)+'px';
      tApp.style.borderRadius=mix(40,150,k)+'px';tApp.querySelector('img').style.cssText='width:100%;height:100%;object-fit:cover'}
    const p=golpe(t,14.43,.45);
    poner(luna,{y:-200,s:1+p*.1,a:pr(t,13.45,13.6)});
    anillos.forEach((a,i)=>poner(a,{y:-200,s:sale(pr(t,13.5+i*.1,14.1+i*.1))*(1+p*.15*(i+1)),rz:t*30*(i%2?-1:1),a:pr(t,13.5+i*.1,13.8+i*.1)*.8}));
    revelar(finT,t,13.5,.05);poner(finT,{y:200});
    const u='moonoslinux.com';url.textContent=u.slice(0,Math.floor(pr(t,13.85,14.4)*u.length));caret.style.opacity=Math.sin(t*12)>0?1:0;
    poner(busca,{y:mix(520,430,sale(pr(t,13.8,14.15))),a:pr(t,13.8,14.0),s:1+p*.04});
    flash.style.opacity=p*.35;
  }
};
</script></body></html>`;

(async () => {
  const html = path.join(dir, 'showreel.html');
  fs.writeFileSync(html, pagina);
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: W, height: H } });
  p.on('pageerror', e => console.error('Error en la página:', e.message));
  await p.goto('file://' + html);
  await p.waitForFunction(() => window.listo(), null, { timeout: 30000 });
  if (process.env.CUADROS) {
    for (const s of process.env.CUADROS.split(',')) { await p.evaluate(t => window.pintar(t), +s);
      await p.screenshot({ path: path.join(dir, `cuadro-${s}.jpg`), type: 'jpeg', quality: 80 }); }
    await b.close(); return;
  }
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-',
    '-i', audio, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-pix_fmt', 'yuv420p',
    '-c:a', 'aac', '-b:a', '192k', '-t', String(DUR), salida], { stdio: ['pipe', 'inherit', 'inherit'] });
  const N = Math.round(DUR * FPS);
  for (let i = 0; i < N; i++) {
    await p.evaluate(t => window.pintar(t), i / FPS);
    const jpg = await p.screenshot({ type: 'jpeg', quality: 93 });
    if (!ff.stdin.write(jpg)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await b.close();
  console.log('Listo:', salida);
})();
