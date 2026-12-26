#!/bin/bash
# foto.sh name "C#-Ausdruck davor" wartezeit  -> /tmp/<name>.png in 1920x1080
export PATH="$HOME/.unity/bin:$PATH"; cd "$(dirname "$0")/.."
[ -n "$2" ] && unity command script eval "$2" --project-path . 2>&1 | head -6
sleep ${3:-1}; unity command capture game_view --output-path /tmp/$1.png --max-resolution 1600 --project-path . 2>&1 | grep -iE "error|fail"
