#!/bin/bash
# bot.sh haus klasse tempo sekunden [halle stufe]   -> spielt und berichtet
export PATH="$HOME/.unity/bin:$PATH"; cd "$(dirname "$0")/.."; R="unity command script run --file Werkzeuge/Unity/Bot.cs --project-path ."
$R --entry Bot.Los --args "[\"$1\",\"$2\",$3,${5:-1},${6:-1}]" 2>&1 | grep -iE "rror|exception"; sleep $4; cat /tmp/bot.txt; echo
