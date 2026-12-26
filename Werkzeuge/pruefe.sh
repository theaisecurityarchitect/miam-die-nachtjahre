#!/bin/bash
# Prüft den Spielcode ohne Unity-Editor: übersetzt Skripte und Editorteile dieser Arbeitskopie. Für Subagenten in eigenen Arbeitskopien.
# Nutzt nur die Verweise aus dem Hauptordner (dort muss Unity einmal übersetzt haben). Ausgabe: Fehler oder "sauber".
HIER="$(cd "$(dirname "$0")/.." && pwd)"; HAUPT="${NACHTJAHRE_HAUPT:-$HOME/Projekte/Miam-Nachtjahre}"
U=/Applications/Unity/Hub/Editor/6000.7.1f1/Unity.app/Contents/Resources/Scripting/DotNetSdk; CSC=$(ls "$U"/sdk/*/Roslyn/bincore/csc.dll | head -1)
AUS=$(mktemp -d /tmp/nj_pruefe.XXXXXX); trap 'rm -rf "$AUS"' EXIT; cd "$HAUPT" || exit 2; DAG=$(ls -td Library/Bee/artifacts/*E.dag/Assembly-CSharp.rsp | head -1 | xargs dirname)
bau() { # Name, Quellordner, Zusatzverweis
  grep -vE '^-(out|refout|analyzer):|^"Assets/|^/additionalfile' "$DAG/$1.rsp" | { [ -n "$3" ] && grep -v 'Assembly-CSharp.ref.dll' || cat; } > "$AUS/$1.rsp"
  find "$2" -name '*.cs' | sed 's/.*/"&"/' >> "$AUS/$1.rsp"; [ -n "$3" ] && echo "-r:\"$3\"" >> "$AUS/$1.rsp"
  echo "-out:\"$AUS/$1.dll\"" >> "$AUS/$1.rsp"; "$U/dotnet" "$CSC" /noconfig "@$AUS/$1.rsp" 2>&1 | grep -E 'error|warning CS(0168|0219|0162|0414)' | sed "s|$HIER/||" | sort -u; [ -f "$AUS/$1.dll" ]; }
bau Assembly-CSharp "$HIER/Assets/Nachtjahre/Skripte" && bau Assembly-CSharp-Editor "$HIER/Assets/Nachtjahre/Editor" "$AUS/Assembly-CSharp.dll" && echo sauber || { echo FEHLER; exit 1; }
