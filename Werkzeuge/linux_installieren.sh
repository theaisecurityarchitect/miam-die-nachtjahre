#!/bin/bash
# Kopiert das Spiel nach ~/Games/Nachtjahre und legt einen Eintrag ins Startmenü. Spielstände bleiben, wo sie sind.
set -e; cd "$(dirname "$0")"; Z="$HOME/Games/Nachtjahre"; mkdir -p "$Z" "$HOME/.local/share/applications"; cp -a . "$Z/"; chmod +x "$Z"/Nachtjahre.*
cat > "$HOME/.local/share/applications/nachtjahre.desktop" <<D
[Desktop Entry]
Type=Application
Name=Nachtjahre
Comment=Miam – Die Nachtjahre
Exec="$Z/Nachtjahre.x86_64"
Path=$Z
Icon=$Z/Nachtjahre_Data/Resources/UnityPlayer.png
Categories=Game;
D
echo "Fertig. Steam Deck: in Steam „Spiel hinzufügen“, „Steam-fremdes Spiel“, dann „Nachtjahre“ wählen."
