#!/bin/bash
# Lädt Änderungen in den offenen Editor, wartet aufs Kompilieren, zeigt nur Fehler.
export PATH="$HOME/.unity/bin:$PATH"; cd "$(dirname "$0")/.."
unity command editor.playmode stop --project-path . >/dev/null 2>&1
unity command asset refresh --project-path . >/dev/null 2>&1; sleep 1
for i in $(seq 1 60); do s=$(unity command script recompile_status --project-path . 2>&1); echo "$s" | grep -qE "status: *(completed|up_to_date|idle)" && [ $i -gt 1 ] && break; sleep 1.5; done
unity status --until-ready --project-path . >/dev/null 2>&1
echo "$s" | grep -E "status|failed|error|message" | head -${1:-14}
