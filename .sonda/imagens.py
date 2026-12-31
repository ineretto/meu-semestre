# Gera JPEGs com tamanho em disco conhecido (N MB) e o número N escrito na foto.
import io, os, sys
from PIL import Image, ImageDraw, ImageFont
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
cores = ["#0f766e", "#b45309", "#1d4ed8", "#be123c", "#4d7c0f", "#7c3aed", "#0369a1", "#a16207", "#15803d", "#9f1239"]
for n in range(1, 11):
    im = Image.new("RGB", (1200, 900), cores[n-1]); d = ImageDraw.Draw(im)
    d.text((600, 430), f"{n} MB", fill="white", font=ImageFont.load_default(size=300), anchor="mm")
    b = io.BytesIO(); im.save(b, "JPEG", quality=85); b = b.getvalue()
    falta = n*1_000_000 + 40_000 - len(b); enche = b""
    while falta > 0:                       # segmentos de comentário: o arquivo cresce e a imagem continua válida
        t = min(falta, 65_000); enche += b"\xff\xfe" + (t+2).to_bytes(2, "big") + os.urandom(t).replace(b"\xff", b"\x00"); falta -= t + 4
    with open(f"{out}/foto{n:02d}.jpg", "wb") as f: f.write(b[:2] + enche + b[2:])
print(sorted((f, os.path.getsize(f"{out}/{f}")) for f in os.listdir(out)))
