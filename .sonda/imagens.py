# Aumenta as imagens-base até um tamanho em disco conhecido: foto N fica com N MB + 40.004 bytes.
import os, sys
base = os.path.dirname(os.path.abspath(__file__)) + "/base"; out = sys.argv[1]; os.makedirs(out, exist_ok=True)
for f in sorted(os.listdir(base)):
    b = open(f"{base}/{f}", "rb").read(); falta = int(f[4:6])*1_000_000 + 40_004 - len(b); enche = b""
    while falta > 0:                       # segmentos de comentário do JPEG: o arquivo cresce e a imagem continua válida
        t = min(falta, 65_000)
        if 0 < falta - t < 4: t -= 4
        enche += b"\xff\xfe" + (t-2).to_bytes(2, "big") + b"\x20"*(t-4); falta -= t
    with open(f"{out}/{f}", "wb") as h: h.write(b[:2] + enche + b[2:])
print(sorted((f, os.path.getsize(f"{out}/{f}")) for f in os.listdir(out)))
