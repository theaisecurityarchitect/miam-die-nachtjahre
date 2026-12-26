#!/bin/bash
# akt.sh "7 8" [tempo sekunden]  -> alle sechs Klassen durch die genannten Hallen, Bericht nach /tmp/akt.txt
cd "$(dirname "$0")"; : > /tmp/akt.txt
for h in $1; do for k in "ondion schildwacht" "narendur fackelklinge" "falmandil grenzlaeufer" "nolwen frostsaenger" "laurisse glutwahrerin" "uvanwe fadenheilerin"; do ./bot.sh $k ${2:-5} ${3:-48} $h $((h * 2 + 1)) >> /tmp/akt.txt 2>&1; done; done; echo SERIENENDE >> /tmp/akt.txt
