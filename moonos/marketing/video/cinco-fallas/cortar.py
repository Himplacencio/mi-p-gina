# cortar.py <voz.wav en mono> <carpeta> <cortes [[desde,hasta],…]> <inicios de cada parte [s,…]>: corta los errores y acorta los silencios; deja el mapa de tiempos
import wave,json,sys,numpy as np
from scipy.signal import welch
W=sys.argv[1]; D=sys.argv[2]
w=wave.open(W);sr=w.getframerate();A=np.frombuffer(w.readframes(10**9),np.int16).reshape(-1,w.getnchannels()).astype(np.float64).mean(1)/32768
CORTES=[tuple(x) for x in json.loads(sys.argv[3])]
n=sr//100;E=20*np.log10(np.sqrt((A[:len(A)//n*n].reshape(-1,n)**2).mean(1))+1e-6);E=np.convolve(E,np.ones(5)/5,'same')
habla=E>-53
SEC=json.loads(sys.argv[4])   # donde empieza cada parte
i=0;N=len(habla)
while i<N:      # silencios
    if habla[i]: i+=1; continue
    j=i
    while j<N and not habla[j]: j+=1
    a,b=i/100,j/100
    if any(c<b and d>a for c,d in CORTES): i=j; continue
    deja=.85 if any(abs(s-b)<.7 for s in SEC) else .52
    if j>=N: CORTES.append((a+.5,len(A)/sr))
    elif i==0: CORTES.append((0,max(0,b-.15)))
    elif b-a>deja+.08: CORTES.append((a+deja*.45,b-deja*.55))
    i=j
CORTES.sort();q=[];t=0
for a,b in CORTES:
    if a>t: q.append((t,a))
    t=max(t,b)
if t<len(A)/sr: q.append((t,len(A)/sr))
f=int(sr*.012);sal=np.zeros(0);mapa=[]
r=np.sin(np.linspace(0,np.pi/2,f))**2
for a,b in q:
    x=A[int(a*sr):int(b*sr)].copy()
    if len(x)<3*f: continue
    x[:f]*=r;x[-f:]*=r[::-1]
    if len(sal): sal[-f:]+=x[:f]; o=len(sal)-f; sal=np.concatenate([sal,x[f:]])
    else: o=0; sal=x
    mapa.append((a,b,o/sr))
fr,P=welch(sal,sr,nperseg=8192);T=dict(zip([80,100,125,160,200,250,315,400,500,630,800,1000,1250,1600,2000,2500,3150,4000,5000,6300,8000,10000,12500,16000],[43.5,54.4,57.7,56.8,60.2,60.3,59,62.1,62.1,60.5,56.8,53.7,53,52,48.7,48.1,46.8,45.6,44.5,44.3,43.7,43.4,41.3,40.7]))
L={c:10*np.log10(P[(fr>c/1.12)&(fr<c*1.12)].sum()) for c in T};k=np.mean([T[c]-L[c] for c in (200,250,315,400,500,630,800)])
print("falta por banda:"," ".join(f"{c}:{T[c]-L[c]-k:+.1f}" for c in T))
o=wave.open(D+"/cortado.wav","wb");o.setnchannels(1);o.setsampwidth(2);o.setframerate(sr);o.writeframes((np.clip(sal,-1,1)*32767).astype(np.int16).tobytes());o.close()
json.dump(mapa,open(D+"/mapa.json","w"));print("dura",len(sal)/sr,"trozos",len(mapa))
