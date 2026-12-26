#!/bin/bash
# bau.sh [Mac] [Linux] [Windows]  -> hält das Spiel an, lädt den Editor frisch (sonst merkt sich Unity zerstörte Bildeinstellungen vom Spielen) und baut
export PATH="$HOME/.unity/bin:$PATH"; cd "$(dirname "$0")/.."; unity command editor.playmode stop --project-path . >/dev/null 2>&1; sleep 3
unity command script eval 'UnityEditor.EditorUtility.RequestScriptReload(); return 1;' --project-path . >/dev/null 2>&1; sleep 4; unity status --until-ready --project-path . >/dev/null 2>&1; sleep 2
for b in ${@:-Mac Linux}; do unity command script run --file Werkzeuge/Unity/Bau.cs --entry Bau.$b --project-path . --timeout 570 2>&1 | grep -E "Fehler|FEHL|rror"; done
