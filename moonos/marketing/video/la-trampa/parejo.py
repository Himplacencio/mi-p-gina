import wave,numpy as np
# sigue el volumen de la voz (2,5 s alrededor, sin contar los silencios) y lo lleva siempre al mismo nivel
w=wave.open("cortado.wav");sr=w.getframerate();A=np.frombuffer(w.readframes(10**9),np.int16)/32768
n=sr//50;k=len(A)//n;e=(A[:k*n].reshape(-1,n)**2).mean(1)
habla=(10*np.log10(e+1e-9)>-48).astype(float);v=np.hanning(127);num=np.convolve(e*habla,v,'same');den=np.convolve(habla,v,'same')
L=10*np.log10(num/np.maximum(den,1e-3)+1e-9);L=np.where(den>4,L,np.nan);i=np.arange(k);ok=~np.isnan(L);L=np.interp(i,i[ok],L[ok])
g=np.clip(-33-L,-9,7);g=np.convolve(np.pad(g,25,'edge'),np.ones(51)/51,'valid')
G=np.interp(np.arange(len(A)),(i+.5)*n,g);B=np.clip(A*10**(G/20),-1,1);print("ganancia",g.min().round(1),g.max().round(1))
o=wave.open("parejo.wav","wb");o.setnchannels(1);o.setsampwidth(2);o.setframerate(sr);o.writeframes((B*32767).astype(np.int16).tobytes())
