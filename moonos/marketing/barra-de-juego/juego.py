# Escena «de juego» propia para poner detrás de la barra (python3 juego.py juego.png)
# Escena tipo juego (propia): valle al atardecer con montañas en capas, niebla y un lago.
import numpy as np, sys
from PIL import Image, ImageFilter
W,H=1920,1080
y,x=np.mgrid[0:H,0:W].astype(np.float32); u=x/W; v=y/H
def C(h): return np.array([int(h[i:i+2],16) for i in (1,3,5)],np.float32)
def mix(a,b,t): t=np.clip(t,0,1)[...,None]; return a*(1-t)+b*t
img=mix(C('#ffb27a'),C('#2b3a78'),(0.62-v)/0.62)       # cielo
img=mix(img,C('#ffd9a0'),np.exp(-(((u-0.62)/0.18)**2+((v-0.5)/0.12)**2)))  # brillo del sol
sol=np.sqrt(((u-0.62)*W)**2+((v-0.47)*H)**2)<70
img[sol]=C('#fff2d6')
rng=np.random.default_rng(4)
def ruido(n,f):
    s=np.zeros(W,np.float32)
    for k in range(1,6): s+=np.sin(u[0]*f*k*np.pi*2+rng.uniform(0,6))/k
    return s
capas=[(0.50,0.07,1.3,'#8a6aa0',0.55),(0.56,0.08,1.0,'#5d4a86',0.4),(0.63,0.09,0.8,'#3a3166',0.25),(0.72,0.07,0.6,'#211d44',0.1)]
for base,amp,f,col,niebla in capas:
    borde=base-amp*np.abs(ruido(5,f))
    dentro=v>borde[None,:]
    c=mix(C(col),C('#ffc89a'),np.full(v.shape,niebla)*np.exp(-(v-borde[None,:])/0.05))
    img=np.where(dentro[...,None],c,img)
# lago con reflejo
lago=v>0.80
ref=img[np.clip((2*0.80*H-y).astype(int),0,H-1),x.astype(int)]
img=np.where(lago[...,None],mix(ref,C('#1a1838'),np.full(v.shape,0.45)+0.3*(v-0.8)),img)
img=img+rng.normal(0,1.5,img.shape[:2])[...,None]
im=Image.fromarray(np.clip(img,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
im.save(sys.argv[1]); print('ok')
