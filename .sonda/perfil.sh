#!/bin/bash
# Enquanto o atalho roda: qual processo trabalha, o que ele faz (amostras de pilha) e se está copiando fotos.
touch /tmp/marca; n=0
for i in $(seq 1 70); do
  sleep 8
  echo "$(date +%T) $(ps -Ao pid,pcpu,time,comm -r | grep -iE 'Shortcut|photolibraryd|assetsd|siriactionsd|photoanalysisd|mediaanalysisd' | head -5 | sed 's#/.*/##' | tr '\n' ';')"
  P=$(ps -Ao pid,pcpu,comm -r | grep -E 'BackgroundShortcutRunner|/Shortcuts$|ShortcutsViewService' | awk '$2>20{print $1; exit}')
  if [ -n "$P" ] && [ $n -lt 4 ]; then
    n=$((n+1)); sudo sample "$P" 4 -mayDie -file /tmp/amostra$n.txt >/dev/null 2>&1
    echo "copias: $(find "$DADOS" -newer /tmp/marca -type f -name '*.j*g' 2>/dev/null | grep -v '/Media/' | wc -l) jpg fora da galeria"
  fi
done > /tmp/perfil.log 2>&1
