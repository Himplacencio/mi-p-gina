#!/bin/bash
# montar.sh <imagen.mp4> <voz.wav> <salida.mp4> [canción de despedida]: junta la imagen con la voz y una música propia muy baja.
# Con una canción, sus primeros 30 segundos cierran el video: entra suave bajo la voz y sube al final. Si es de otra persona, no va en el repositorio.
A=$(mktemp -d); D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$1"); I=$(python3 -c "print($D-30)"); V=413.6; python3 "$(dirname "$0")/musica.py" "$D" $A/m.wav
S=$(python3 -c "print($V-$I)")      # segundos de canción mientras todavía habla
if [ -n "$4" ]; then ffmpeg -v error -y -t 30 -i "$4" -ar 48000 -ac 2 -af "volume='if(lt(t,$S),0.055*min(1,t/2.5),0.055+0.325*min(1,(t-$S)/2.2))':eval=frame,afade=t=out:st=26.5:d=3.5,adelay=$(python3 -c "print(int($I*1000))"):all=1" $A/c.wav; F="volume=-17dB,afade=t=out:st=$(python3 -c "print($I-2)"):d=3"
else ffmpeg -v error -y -f lavfi -i anullsrc=r=48000:cl=stereo -t 1 $A/c.wav; F="volume='if(lt(t,$V),0.14,min(0.45,0.14+(t-$V)*0.12))':eval=frame"; fi
ffmpeg -v error -y -i "$1" -i "$2" -i $A/m.wav -i $A/c.wav -filter_complex "[1:a]aformat=channel_layouts=stereo,apad,asplit[v][k];[2:a]$F[m];[m][k]sidechaincompress=threshold=0.03:ratio=3:attack=60:release=700[b];[3:a]apad[c];[v][b][c]amix=3:normalize=0,alimiter=limit=0.87:level=disabled[a]" -map 0:v -map "[a]" -t "$D" -c:v copy -c:a aac -b:a 256k -ar 48000 -movflags +faststart "$3"; rm -r $A
