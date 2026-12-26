#!/bin/bash
# Prüft Held und Können ohne Unity-Editor: übersetzt die Skripte wie pruefe.sh und rechnet dann echte Helden durch.
HIER="$(cd "$(dirname "$0")/.." && pwd)"; HAUPT="${NACHTJAHRE_HAUPT:-$HOME/Projekte/Miam-Nachtjahre}"; T=$(mktemp -d /tmp/nj_held.XXXXXX)
U=/Applications/Unity/Hub/Editor/6000.7.1f1/Unity.app/Contents/Resources/Scripting/DotNetSdk; CSC=$(ls "$U"/sdk/*/Roslyn/bincore/csc.dll | head -1)
sed "s#^HIER=.*; HAUPT=#HIER=\"$HIER\"; HAUPT=#; s#^AUS=.*EXIT;#AUS=\"$T\";#" "$HIER/Werkzeuge/pruefe.sh" > "$T/bau.sh"; bash "$T/bau.sh" || { rm -rf "$T"; exit 1; }
cd "$HAUPT" || exit 2; D=$(ls -td Library/Bee/artifacts/*E.dag/Assembly-CSharp.rsp | head -1); grep -E '^-r' "$D" | sed 's/-r://;s/"//g' > "$T/refs"
{ ls "$U"/packs/Microsoft.NETCore.App.Ref/*/ref/net10.0/*.dll | sed 's/.*/-r:"&"/'; echo "-r:\"$T/Assembly-CSharp.dll\""; grep -E 'UnityEngine|InputSystem' "$T/refs" | sed "s#^\([^/].*\)#$HAUPT/\1#;s/.*/-r:\"&\"/"; } > "$T/r.rsp"
"$U/dotnet" "$CSC" /noconfig /nologo /nowarn:1701,1702 -langversion:latest -out:"$T/P.dll" "@$T/r.rsp" "$HIER/Werkzeuge/pruefe_held.cs" 2>&1 | grep error
echo '{"runtimeOptions":{"framework":{"name":"Microsoft.NETCore.App","version":"10.0.0"}}}' > "$T/P.runtimeconfig.json"
"$U/dotnet" "$T/P.dll" "$HIER/Assets/Nachtjahre/Resources/Daten/Spieldaten.json" "$HAUPT" "$T/refs"; E=$?; rm -rf "$T"; exit $E
