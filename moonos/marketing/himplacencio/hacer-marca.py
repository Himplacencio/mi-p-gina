# Logo de Himplacencio: el dueño eligió «1-horizonte» (la luna de MoonOS sobre las curvas de PlanckOS); las otras dos ideas quedan de referencia.
# Escribe el .svg, el perfil (p-*.html) y el banner (b-*.html, 2560×1440; lo importante cabe en 1546×423 al centro).
import math
A=('#1a2c48','#0a1220'); PL=('#f7f9fc','#c3cfe0'); OR=('#b98a4a','#f0d9ac'); AZ=('#5f86b8','#bcd3ee'); T='#f4f6fa'; S='#a9bcd6'
D=f'''<defs><linearGradient id="pl" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{PL[0]}"/><stop offset="1" stop-color="{PL[1]}"/></linearGradient><linearGradient id="or" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="{OR[0]}"/><stop offset="1" stop-color="{OR[1]}"/></linearGradient><linearGradient id="az" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{AZ[1]}"/><stop offset="1" stop-color="{AZ[0]}"/></linearGradient><radialGradient id="fo" cx=".5" cy=".3" r=".85"><stop offset="0" stop-color="{A[0]}"/><stop offset="1" stop-color="{A[1]}"/></radialGradient></defs>'''
FO='<rect width="1000" height="1000" fill="url(#fo)"/>'
def luna(cx,cy,r,d=.42,giro=-35,rr=.86,rel='pl'):   # creciente: círculo menos otro corrido, con puntas exactas
    dd=r*d; r2=r*rr; x=(dd*dd+r*r-r2*r2)/(2*dd); y=math.sqrt(r*r-x*x)
    return f'<path transform="translate({cx} {cy}) rotate({giro})" fill="url(#{rel})" d="M{x:.1f} {-y:.1f}A{r} {r} 0 1 0 {x:.1f} {y:.1f}A{r2:.1f} {r2:.1f} 0 {1 if x<dd else 0} 1 {x:.1f} {-y:.1f}Z"/>'
def planck(x0,x1,base,alto,u1=11):
    f=lambda u:0 if u<=0 else u**3/(math.exp(u)-1)
    return [(x0+(x1-x0)*i/80, base-alto*f(u1*i/80)/1.4214) for i in range(81)]
P=lambda ps:'M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in ps)
# 1 Horizonte: la luna (MoonOS) sale detrás de la curva de Planck (PlanckOS)
c=planck(215,785,720,350); c2=planck(385,785,720,205,11)
MA=lambda i,d,w:f'<mask id="{i}" maskUnits="userSpaceOnUse" x="0" y="0" width="1000" height="1000"><rect width="1000" height="1000" fill="#fff"/><path d="{d}" fill="#000" stroke="#000" stroke-width="{w}" stroke-linejoin="round"/></mask>'
k1=MA('m1',P(planck(357,800,722,232,11))+'L800 800L357 800Z',0)+luna(612,352,128)+f'<path mask="url(#m1)" d="{P([p for p in c if p[0]<560])}L560 722L215 722Z" fill="url(#or)"/><path d="{P(c2)}L785 722L385 722Z" fill="url(#pl)"/>'
# 2 Terminal: el «>» de Linux y, en vez del cursor, la luna
k2='<path d="M250 335L415 500L250 665" fill="none" stroke="url(#or)" stroke-width="76" stroke-linecap="round" stroke-linejoin="round"/>'+luna(634,500,160)
# 3 Capas: varios sistemas, una misma base; la de arriba lleva la luna
pl=lambda y,r,o=1:f'<path opacity="{o}" fill="url(#{r})" stroke="url(#{r})" stroke-width="26" stroke-linejoin="round" d="M500 {y-150}L770 {y}L500 {y+150}L230 {y}Z"/>'
ro=lambda y:f'M500 {y-150}L770 {y}L500 {y+150}L230 {y}Z'
k3=MA('m2',ro(515),80)+MA('m3',ro(400),80)+'<g mask="url(#m2)">'+pl(630,'or')+'</g><g mask="url(#m3)">'+pl(515,'az')+'</g>'+'<mask id="m4" maskUnits="userSpaceOnUse" x="0" y="0" width="1000" height="1000"><rect width="1000" height="1000" fill="#fff"/><g transform="translate(500 400) scale(1 .56)">'+luna(0,0,132,giro=-45).replace('url(#pl)','#000')+'</g></mask><g mask="url(#m4)">'+pl(400,'pl')+'</g>'
K={'1-horizonte':k1,'2-terminal':k2,'3-capas':k3}
CAJA={'1-horizonte':'200 215 600 520','2-terminal':'205 280 625 440','3-capas':'205 235 590 560'}

def banner(n):
    raya=''.join(f'<path d="M{x} 1440L{x+1440*1.9} 0" stroke="{S}" stroke-width="1.5" opacity="{o}"/>' for x,o in ((-1500,.10),(-1440,.16),(-1380,.10),(1190,.10),(1250,.16),(1310,.10)))
    x,y,w,h=map(int,CAJA[n].split()); H=270; W=H*w/h
    if W>330: W=330; H=W*h/w
    k=K[n]
    return f"""<meta charset=utf8><style>body{{margin:0;width:2560px;height:1440px;overflow:hidden;position:relative;font-family:"Inter Display";color:{T};background:radial-gradient(1500px 900px at 50% 48%,{A[0]},{A[1]})}}</style><svg style="position:absolute;inset:0" width=2560 height=1440>{raya}</svg>
<div style="position:absolute;left:507px;width:1546px;top:508px;height:423px;display:flex;align-items:center;justify-content:center;gap:56px"><svg width={W:.0f} height={H:.0f} viewBox="{CAJA[n]}">{D}{k}</svg><div style="width:2px;height:236px;background:linear-gradient({S}00,{S},{S}00)"></div>
<div><div style="font-size:146px;font-weight:600;letter-spacing:-4px;line-height:1">Himplacencio</div><div style="font-size:34px;font-weight:500;color:#dcc08c;margin-top:30px;letter-spacing:8.5px">LINUX&ensp;·&ensp;JUEGOS&ensp;·&ensp;TECNOLOGÍA</div><div style="font-size:32px;font-weight:400;opacity:.72;margin-top:20px">Creadores de sistemas y software</div></div></div>"""
if __name__=='__main__':
    for n,k in K.items():
        open(n+'.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000" width="1000" height="1000">{D}{FO}{k}</svg>')
        open('b-'+n+'.html','w').write(banner(n)); open('p-'+n+'.html','w').write(f'<body style="margin:0"><img src="{n}.svg" width="1024" style="display:block">')
    N={'1-horizonte':'1','2-terminal':'2','3-capas':'3'}
    open('hoja.html','w').write('<meta charset=utf8><body style="margin:0;background:#e9ebef;padding:40px;width:1520px;font-family:Inter Display;color:#101a2c">'+''.join(f'<div style="display:flex;align-items:center;gap:30px;margin-bottom:34px"><b style="font-size:64px;width:50px">{N[n]}</b><img src={n}.svg style="width:270px;border-radius:50%"><img src={n}.svg style="width:72px;border-radius:50%"><div style="width:1040px;height:285px;overflow:hidden;border-radius:18px;position:relative"><img src="banner-{n}.png" style="position:absolute;width:1722px;left:-341px;top:-342px"></div></div>' for n in K))
