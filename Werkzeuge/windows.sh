#!/bin/bash
# windows.sh packen | schicken | pruefen [dx11] | bild [datei.png] | log | ende
# packen: Zip zum Weitergeben. Der Rest prüft den Windows-Bau ohne Windows-Rechner: Proton auf dem Steam Deck, unsichtbarer Bildschirm (gamescope headless),
# eigener Ordner und eigene Umgebung, die Spielstände des Decks bleiben unberührt. Verbindung wie in deck.sh.
[[ -f Werkzeuge/deck.sh ]] || cd "$(dirname "$0")/.."; eval "$(grep "^Z=" Werkzeuge/deck.sh 2>/dev/null | cut -d";" -f1-3)"; Z=${DECK_ZIEL:-$Z}; P=${DECK_PORT:-${P:-22}}; K=${DECK_SCHLUESSEL:-$K}; S="ssh -i $K -o IdentitiesOnly=yes -o StrictHostKeyChecking=yes -o BatchMode=yes -p $P"; cd "$(dirname "$0")/.."
U='export XDG_RUNTIME_DIR=/run/user/1000 STEAM_COMPAT_CLIENT_INSTALL_PATH=$HOME/.local/share/Steam STEAM_COMPAT_DATA_PATH=$HOME/Games/Nachtjahre-Windows-Umgebung; mkdir -p $STEAM_COMPAT_DATA_PATH; cd ~/Games/Nachtjahre-Windows;'
PROTON='"$HOME/.local/share/Steam/steamapps/common/Proton 11.0/proton"'
case $1 in
  packen) rm -rf Builds/paket Builds/Nachtjahre-Windows.zip; mkdir -p Builds/paket/Nachtjahre; rsync -a --exclude '*_ButDontShip*' --exclude '*_DoNotShip*' Builds/Windows/ Builds/paket/Nachtjahre/; cp Werkzeuge/windows_liesmich.txt Builds/paket/Nachtjahre/LIESMICH.txt
    (cd Builds/paket && zip -qr -6 -X ../Nachtjahre-Windows.zip Nachtjahre); rm -rf Builds/paket; ls -lh Builds/Nachtjahre-Windows.zip;;
  schicken) $S $Z 'mkdir -p ~/Games/Nachtjahre-Windows'; rsync -a --delete --exclude '*_ButDontShip*' --exclude '*_DoNotShip*' -e "$S" Builds/Windows/ $Z:Games/Nachtjahre-Windows/;;
  pruefen) [[ $2 == dx11 ]] && X=-force-d3d11; $S $Z "$U nohup nice -n 10 gamescope --backend headless -W 1280 -H 800 -w 1280 -h 800 -r 30 -- $PROTON run ./Nachtjahre.exe -logFile 'C:\\nachtjahre.log' $X $3 >/tmp/nachtjahre-win.txt 2>&1 </dev/null &";;
  bild) $S $Z "$U D=\$(ls -t /run/user/1000/ | grep -E '^gamescope-[0-9]+\$' | head -1); GAMESCOPE_WAYLAND_DISPLAY=\$D gamescopectl screenshot /tmp/nj-win.png >/dev/null 2>&1; sleep 2; cat /tmp/nj-win.png" > ${2:-/tmp/windows.png};;
  log) $S $Z 'cat ~/Games/Nachtjahre-Windows-Umgebung/pfx/drive_c/nachtjahre.log';;
  ende) $S $Z "$U $PROTON run wineboot -k >/dev/null 2>&1; pkill -TERM -f 'gamescope --backend headless -W 1280'; true";;
esac
