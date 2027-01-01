# voz.sh <cortado.wav> <salida.wav>: este audio se grabó más bajo y más brillante que el anterior: más cuerpo, menos chillido, y parejo
V=$(mktemp -d)
ffmpeg -v error -y -i $1 -af "volume=14dB,highpass=f=75,afftdn=nr=10:nf=-54:tn=1,equalizer=f=125:t=q:w=1:g=3.5,equalizer=f=240:t=q:w=1:g=3.5,equalizer=f=700:t=q:w=1:g=-2,equalizer=f=1700:t=q:w=.9:g=-4,equalizer=f=3000:t=q:w=1.2:g=-1.5,highshelf=f=9000:g=1.5,deesser=i=0.35:m=0.5:f=0.5,acompressor=threshold=-22dB:ratio=2.8:attack=12:release=180:makeup=3" -ar 48000 $V/p1.wav
G=$(ffmpeg -hide_banner -i $V/p1.wav -af ebur128 -f null - 2>&1 | grep "I:" | tail -1 | grep -oE "\-[0-9.]+")
ffmpeg -v error -y -i $V/p1.wav -af "volume=$(python3 -c "print(-13.6-($G))")dB,aresample=192000,alimiter=limit=0.82:level=disabled:attack=3:release=60,aresample=48000" -ar 48000 $2
rm -r "$V"
