#!/bin/bash
# Spielt alle sechs Klassen nacheinander an, Bericht je Klasse nach /tmp/serie.txt
cd "$(dirname "$0")"; : > /tmp/serie.txt
for k in "ondion schildwacht" "narendur fackelklinge" "falmandil grenzlaeufer" "nolwen frostsaenger" "laurisse glutwahrerin" "uvanwe fadenheilerin"; do ./bot.sh $k ${1:-4} ${2:-50} >> /tmp/serie.txt; done
export PATH="$HOME/.unity/bin:$PATH"; unity command console get --level error --project-path .. 2>&1 | grep -oE '"message":"[^"]{0,500}' | sort | uniq -c | sort -rn | head -8 >> /tmp/serie.txt; echo fertig >> /tmp/serie.txt
