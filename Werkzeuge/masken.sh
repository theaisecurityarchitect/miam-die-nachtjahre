#!/bin/bash
# Fotografiert alle Masken wie auf dem Steam Deck:  masken.sh [teil,teil] [breite höhe]   Bilder: /tmp/masken  Bericht: /tmp/masken.txt
export PATH="$HOME/.unity/bin:$PATH"; cd "$(dirname "$0")/.."; r() { unity command script run --file Werkzeuge/Unity/$1.cs --entry $1.$2 --args "$3" --project-path . 2>&1 | grep -iE "rror|xception"; }
unity command editor.playmode stop --project-path . >/dev/null; sleep 2; rm -f /tmp/masken.txt; [ -z "$1" ] && rm -rf /tmp/masken
r Padprobe AlsDeck '[true]'; r Padprobe Schirm "[${2:-1280},${3:-800}]"; unity command editor.playmode start --project-path . >/dev/null; sleep 6; r Maskenprobe Los "[\"$1\"]"
for i in $(seq 1 70); do [ -f /tmp/masken.txt ] && break; sleep 1; done; r Padprobe AlsDeck '[false]'; cat /tmp/masken.txt
