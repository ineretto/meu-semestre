#!/bin/bash
# rodar.sh <atalho> <quantas marcar> <passos> [--tabelas]: coloca o atalho no app e roda pela tela
matar() { xcrun simctl terminate "$UDID" com.apple.shortcuts >/dev/null 2>&1; pkill -9 -f 'siriactionsd|BackgroundShortcutRunner|ShortcutsViewService'; sleep 1; }
matar; python3 .sonda/trocar.py "$DADOS/Library/Shortcuts/Shortcuts.sqlite" "$1" "/tmp/pacote/atalhos/$1.plist" $4; matar
date +%T; bash .sonda/tela.sh B_Rodar "$1" "$2" "$3"; date +%T
