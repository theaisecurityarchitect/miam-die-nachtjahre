#!/bin/bash
# boss.sh "klasse,klasse" "2,4,6" laeufe tempo naechte  -> jede Klasse gegen jeden Endgegner (Ergebnis /tmp/boss.tsv, Klassen "" = alle)
export PATH="$HOME/.unity/bin:$PATH"; cd "$(dirname "$0")/.."
unity command script run --file Werkzeuge/Unity/Bossprobe.cs --project-path . --entry Bossprobe.Los --args "[\"$1\",\"$2\",${3:-1},${4:-10},\"${5:-1}\"]" | grep -iE 'result|error'
