#!/bin/bash
# Prüft den ganzen Weg nur mit Controller, auf Wunsch als Steam Deck in 1280x800:  pad.sh [deck]
export PATH="$HOME/.unity/bin:$PATH"; cd "$(dirname "$0")/.."; r() { unity command script run --file Werkzeuge/Unity/Padprobe.cs --entry Padprobe.$1 --args "${2:-[]}" --project-path . 2>&1 | grep -iE "rror|xception"; }
rm -f /tmp/pad.txt; if [ "$1" = deck ]; then unity command editor.playmode stop --project-path . >/dev/null; sleep 2; r AlsDeck '[true]'; r Schirm '[1280,800]'; unity command editor.playmode start --project-path . >/dev/null; sleep 5; fi
r Los; for i in $(seq 1 110); do [ -f /tmp/pad.txt ] && break; sleep 1; done; cat /tmp/pad.txt
