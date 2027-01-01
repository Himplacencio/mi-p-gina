#!/bin/bash
# montar.sh <partes.txt> <voz.wav> <musica.wav> <golpes.wav> <salida.mp4> [canción de despedida]: junta la imagen, la voz, la música propia
# muy baja y los golpes de sonido. Con una canción, sus primeros 30 segundos cierran el video: entra suave bajo la voz y sube al final.
# Si la canción es de otra persona, no va en el repositorio.
D=$(python3 -c "import wave;w=wave.open('$3');print(w.getnframes()/w.getframerate())"); V=${VOZ:-304.2}; I=$(python3 -c "print($D-30)"); T=$(python3 -c "print($V-$I)"); A=$(mktemp -d)
if [ -n "$6" ]; then
  ffmpeg -v error -y -t 30 -i "$6" -ar 48000 -ac 2 -af "volume='if(lt(t,$T),0.055*min(1,t/2.5),0.055+0.325*min(1,(t-$T)/2.2))':eval=frame,afade=t=out:st=26.5:d=3.5,adelay=$(python3 -c "print(int($I*1000))"):all=1" $A/c.wav
  F="volume=0.15,afade=t=out:st=$(python3 -c "print($I-2)"):d=3"; H="volume=0.6,afade=t=out:st=$V:d=1.5"
else ffmpeg -v error -y -f lavfi -i anullsrc=r=48000:cl=stereo -t 1 $A/c.wav; F="volume='if(lt(t,$V),0.15,min(0.5,0.15+(t-$V)*0.14))':eval=frame"; H="volume=0.6"; fi
ffmpeg -v error -y -f concat -safe 0 -i "$1" -i "$2" -i "$3" -i "$4" -i $A/c.wav -filter_complex "[1:a]aformat=channel_layouts=stereo,apad,asplit=3[v][k][k2];[2:a]$F[m];[m][k]sidechaincompress=threshold=0.03:ratio=3:attack=60:release=700[b];[3:a]$H[g];[g][k2]sidechaincompress=threshold=0.06:ratio=2:attack=15:release=250[s];[4:a]apad[c];[v][b][s][c]amix=4:normalize=0,aresample=192000,alimiter=limit=0.84:level=disabled,aresample=48000[a]" -map 0:v -map "[a]" -t "$D" -c:v copy -c:a aac -b:a 256k -ar 48000 -movflags +faststart "$5"; rm -r $A
