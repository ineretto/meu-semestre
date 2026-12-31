#!/bin/bash
# Abre o Atalhos até existir uma linha no banco que sirva de modelo; mais rápido que passar por um teste de tela.
DB="$DADOS/Library/Shortcuts/Shortcuts.sqlite"; n=0; inicio=$(date +%s)
date +%T; perl -e 'alarm 60; exec @ARGV' xcrun simctl launch "$UDID" com.apple.shortcuts
pediu=0
while [ $(($(date +%s) - inicio)) -lt 150 ]; do
  n=$(sqlite3 "$DB" "select count(*) from ZSHORTCUT where ZACTIONS is not null" 2>/dev/null || echo 0)
  [ "${n:-0}" -gt 0 ] && break
  if [ $pediu = 0 ] && [ $(($(date +%s) - inicio)) -gt 25 ]; then pediu=1; perl -e 'alarm 30; exec @ARGV' xcrun simctl openurl "$UDID" "shortcuts://create-shortcut"; fi
  sleep 3
done
date +%T; echo "linhas no banco: $n"; xcrun simctl io "$UDID" screenshot "$SAIDA/modelo.png" >/dev/null 2>&1
xcrun simctl terminate "$UDID" com.apple.shortcuts 2>/dev/null
[ "${n:-0}" -gt 0 ]
