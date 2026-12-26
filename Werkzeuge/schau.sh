#!/bin/bash
# schau.sh haus klasse taste feinde wartezeit bildname
export PATH="$HOME/.unity/bin:$PATH"; cd "$(dirname "$0")/.."
unity command script run --file Werkzeuge/Unity/Probe.cs --entry Schau.Los --args "[\"$1\",\"$2\",$3,\"$4\"]" --project-path . 2>&1 | grep -E "result|rror"; Werkzeuge/foto.sh $6 "" $5; sips -Z 960 /tmp/$6.png >/dev/null
