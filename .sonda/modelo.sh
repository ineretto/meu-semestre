#!/bin/bash
# Abre o Atalhos até existir uma linha no banco que sirva de modelo; bem mais rápido que passar por um teste de tela.
linhas() { DB="$(find "$DADOS" -name 'Shortcuts.sqlite' 2>/dev/null | head -1)"; [ -n "$DB" ] && sqlite3 "$DB" "select count(*) from ZSHORTCUT where ZACTIONS is not null" 2>/dev/null || echo 0; }
date +%T; xcrun simctl launch "$UDID" com.apple.shortcuts
for i in $(seq 1 40); do
  n=$(linhas); [ "${n:-0}" -gt 0 ] && break
  [ "$i" = 6 ] && xcrun simctl openurl "$UDID" "shortcuts://create-shortcut"
  sleep 3
done
date +%T; echo "linhas no banco: $n"; xcrun simctl io "$UDID" screenshot "$SAIDA/modelo.png" >/dev/null 2>&1
xcrun simctl terminate "$UDID" com.apple.shortcuts 2>/dev/null
[ "${n:-0}" -gt 0 ]
