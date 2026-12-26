#!/bin/bash
# Prüft den ganzen Weg mit gestellten Maus- und Tastenereignissen (Spiel muss laufen)
export PATH="$HOME/.unity/bin:$PATH"; cd "$(dirname "$0")/.."; rm -f /tmp/eingabe.txt
unity command script run --file Werkzeuge/Unity/Eingabeprobe.cs --entry Eingabeprobe.Los --project-path . 2>&1 | grep -iE "rror CS|xception"
for i in $(seq 1 30); do [ -f /tmp/eingabe.txt ] && break; sleep 1; done; cat /tmp/eingabe.txt
