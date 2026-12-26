#!/bin/bash
# lauf.sh Datei Klasse.Methode '[Argumente]'   -> führt ein Prüfskript aus Werkzeuge/Unity im Editor aus
export PATH="$HOME/.unity/bin:$PATH"; cd "$(dirname "$0")/.."
unity command script run --file Werkzeuge/Unity/$1.cs --entry $2 --args "${3:-[]}" --project-path . --timeout 100 2>&1 | grep -vE "^(diagnostics|loaded|warnings|elapsed)" | head -40
