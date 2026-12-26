#!/bin/bash
# Lässt Beute, Schmiede und alle Mächte ohne Unity laufen (Attrappen statt Editor). Mit "tabelle": Stärke jeder Macht im Probegefecht.
cd "$(dirname "$0")/../.." || exit 2; U=/Applications/Unity/Hub/Editor/6000.7.1f1/Unity.app/Contents/Resources/Scripting/DotNetSdk; CSC=$(ls "$U"/sdk/*/Roslyn/bincore/csc.dll | head -1); RT=$(ls -d "$U"/shared/Microsoft.NETCore.App/* | head -1)
AUS=$(mktemp -d /tmp/nj_beute.XXXXXX); trap 'rm -rf "$AUS"' EXIT; S=Assets/Nachtjahre/Skripte
for d in "$RT"/System*.dll "$RT"/netstandard.dll "$RT"/mscorlib.dll; do case "$d" in *Native*) ;; *) echo "-r:\"$d\"";; esac; done > "$AUS/r.rsp"
"$U/dotnet" "$CSC" /noconfig -nologo -nostdlib -langversion:latest -nowarn:CS0649,CS0169,CS0414,CS8632 -out:"$AUS/probe.dll" "@$AUS/r.rsp" Werkzeuge/beuteprobe/*.cs $S/Ausruestung.cs $S/Maechte.cs $S/Held.cs $S/Daten.cs $S/Koennen.cs $S/Wesen.cs || exit 1
echo "{\"runtimeOptions\":{\"tfm\":\"net10.0\",\"framework\":{\"name\":\"Microsoft.NETCore.App\",\"version\":\"$(basename "$RT")\"}}}" > "$AUS/probe.runtimeconfig.json"; DOTNET_CLI_TELEMETRY_OPTOUT=1 "$U/dotnet" "$AUS/probe.dll" "$@"
