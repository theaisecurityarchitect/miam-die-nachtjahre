#!/bin/bash
# Bilder aller Tafeln nach /tmp/t_*.png (Spiel muss laufen)
export PATH="$HOME/.unity/bin:$PATH"; cd "$(dirname "$0")/.."
t() { unity command script eval --project-path . "$1" 2>&1 | grep -iE "rror" ; }
unity command script run --file Werkzeuge/Unity/Bot.cs --entry Bot.Los --args '["tinwen","glutwahrerin",1,2,9]' --project-path . 2>&1 | grep rror
t 'UnityEditor.SessionState.SetString("bot",""); for(int i=0;i<14;i++) Nachtjahre.Spiel.I.held.rucksack.Add(Nachtjahre.Beute.Wuerfle(4,1.5f,i%4)); Nachtjahre.Spiel.I.held.glut=900;'
for n in Weg Können Rucksack Schmiede Sterne Menü Einstellungen Gefallen; do t "Nachtjahre.Spiel.I.ui.Oeffne(\"$n\");"; unity command capture game_view --output-path /tmp/t_$n.png --max-resolution 1200 --project-path . >/dev/null 2>&1; done
t 'Nachtjahre.Spiel.I.ui.Schliesse();'
cd /tmp; ffmpeg -v error -y -i t_Können.png -i t_Rucksack.png -i t_Schmiede.png -i t_Sterne.png -i t_Menü.png -i t_Einstellungen.png -i t_Gefallen.png -filter_complex "[0][1]hstack[a];[2][3]hstack[b];[4][5]hstack[c];[6]pad=2*iw:ih[d];[a][b][c][d]vstack=inputs=4,scale=1900:-1" bogen.png; ls -la t_*.png bogen.png
