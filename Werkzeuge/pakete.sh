#!/bin/bash
# pakete.sh  -> packt Mac (dmg), Linux (tar.gz) und Windows (zip) nach Builds/Veroeffentlichung. Vorher: bau.sh Mac Linux Windows
cd "$(dirname "$0")/.."; Z=Builds/Veroeffentlichung; mkdir -p $Z
M=Builds/macOS/Nachtjahre.app; [[ Builds/macOS-neu/Nachtjahre.app/Contents/Info.plist -nt $M/Contents/Info.plist ]] && M=Builds/macOS-neu/Nachtjahre.app
( T=$(mktemp -d); cp -Rc "$M" "$T/Nachtjahre.app"; xattr -cr "$T/Nachtjahre.app"; plutil -replace NSLocalNetworkUsageDescription -string "Damit findest du im Heimnetz die Hallen deiner Mitspieler." "$T/Nachtjahre.app/Contents/Info.plist"; codesign --force --deep -s - "$T/Nachtjahre.app" 2>/dev/null; codesign --verify --deep --strict "$T/Nachtjahre.app" && echo "Signatur in Ordnung ($M)"; ln -s /Applications "$T/Programme"; rm -f $Z/Nachtjahre-Mac.dmg; hdiutil create -quiet -volname "Miam – Die Nachtjahre" -srcfolder "$T" -format ULFO $Z/Nachtjahre-Mac.dmg; rm -rf "$T" ) &
( T=$(mktemp -d); mkdir $T/Nachtjahre; rsync -a --exclude '*_ButDontShip*' --exclude '*_DoNotShip*' Builds/Linux/ $T/Nachtjahre/; cp Werkzeuge/linux_installieren.sh $T/Nachtjahre/installieren.sh; COPYFILE_DISABLE=1 tar --uid 0 --gid 0 --uname root --gname root -czf $Z/Nachtjahre-Linux.tar.gz -C $T Nachtjahre; rm -rf $T ) &
( Werkzeuge/windows.sh packen >/dev/null; mv Builds/Nachtjahre-Windows.zip $Z/ ) &
wait; ls -lh $Z
