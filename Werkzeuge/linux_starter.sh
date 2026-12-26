#!/bin/sh
# Wird beim Linux-Bau zu Nachtjahre.x86_64, das Spiel selbst heißt Nachtjahre.spiel.
# Mit dieser Variable von Steam findet Unity Steams virtuellen Controller nicht (docs/16-Steam-Deck.md).
unset SteamVirtualGamepadInfo
cd "$(dirname "$0")" || exit 1
exec ./Nachtjahre.spiel "$@"
