#!/bin/bash
# update_probe.sh  -> prüft am Mac, ob sich das Spiel selbst erneuert. Braucht Builds/Veroeffentlichung/Nachtjahre-Mac.dmg.
# Eine Kopie des Spiels liest eine nachgemachte Release-Angabe (Fassung 99), lädt das echte Paket, tauscht sich aus und startet neu.
cd "$(dirname "$0")/.."; W=$PWD; D="$W/Builds/Veroeffentlichung/Nachtjahre-Mac.dmg"; O=/tmp/nj-update; rm -rf $O; mkdir -p "$O/mit Leerzeichen" $O/bild; A="$O/mit Leerzeichen/Nachtjahre.app"
hdiutil attach -quiet -nobrowse -readonly -mountpoint $O/bild "$D"; ditto $O/bild/Nachtjahre.app "$A"; hdiutil detach -quiet $O/bild; echo alt > "$A/Contents/marke"
summe=$(shasum -a 256 "$D" | cut -d' ' -f1); [[ $1 == kaputt ]] && summe=${summe/[0-9]/x}
echo "{\"tag_name\":\"v99.0.0\",\"assets\":[{\"name\":\"Nachtjahre-Mac.dmg\",\"size\":$(stat -f%z "$D"),\"digest\":\"sha256:$summe\",\"browser_download_url\":\"file://$D\"}]}" > $O/ausgabe.json
"$A"/Contents/MacOS/* -batchmode -nographics -updatequelle file://$O/ausgabe.json -updatejetzt -logFile $O/log.txt & P=$!; for i in {1..60}; do sleep 1; kill -0 $P 2>/dev/null || break; done; sleep 6
[[ -f "$A/Contents/marke" ]] && echo "NICHT ausgetauscht" || echo "ausgetauscht"; codesign --verify --deep "$A" && echo "Signatur in Ordnung"; N=$(pgrep -f "$A/Contents/MacOS"); echo "neu gestartet: ${N:-nein}"; ls -A "$O/mit Leerzeichen"; grep -aiE "Aktualisierung:|exception" $O/log.txt | head -5; [[ -n $N ]] && kill $N; kill $P 2>/dev/null; true
