#!/bin/bash
# Imprime as telas (reduzidas) no log: mostrar.sh <trecho do nome>...   Decodificar com ver_telas.py.
for p in "$@"; do for f in "$SAIDA"/*$p*.png; do
  [ -f "$f" ] || continue
  sips -Z 760 -s format jpeg -s formatOptions 45 "$f" --out /tmp/m.jpg >/dev/null 2>&1 || continue
  n=$(basename "$f" .png | tr ' ' '_'); base64 -i /tmp/m.jpg | tr -d '\n' | fold -w 900 | while read -r l || [ -n "$l" ]; do echo "IMG:$n:$l"; done
done; done
