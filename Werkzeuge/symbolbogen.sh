#!/bin/bash
# Übersichtsbogen aus Symbolen: symbolbogen.sh aus.jpg spalten kante muster [ausschluss]   (Muster als Regex auf Ordner/Name; D=Ordner)
D=${D:-$(cd "$(dirname "$0")/.." && pwd)/Assets/Nachtjahre/Resources/Symbole}; T=$(mktemp -d); trap 'rm -rf $T' EXIT; i=0
for f in $(cd "$D"; find . -name '*.png' | sort | grep -E "$4" | grep -vE "${5:-XXX}"); do ffmpeg -v error -i "$D/$f" -vf "scale=$3:$3:flags=area,format=rgba" "$T/$(printf %03d $i).png"; echo -n "$(basename "$f" .png) "; i=$((i+1)); done; echo
ffmpeg -v error -y -framerate 1 -i "$T/%03d.png" -vf "split[a][b];[a]drawbox=c=0x25232a:t=fill:replace=1[bg];[bg][b]overlay=format=rgb,tile=$2x$(( (i+$2-1)/$2 )):padding=4:color=0x25232a" -frames:v 1 -q:v 4 "$1"
