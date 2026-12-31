# Gera JPEGs com tamanhos conhecidos e o número da ordem escrito em cima.
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
rng = np.random.default_rng(1)
lados = [600, 900, 1300, 1700, 2100, 2500, 2900, 3300, 3700, 4100]
for i, l in enumerate(lados, 1):
    base = rng.integers(0, 255, (l*3//4, l, 3), dtype=np.uint8)
    im = Image.fromarray(base).convert("RGB")
    d = ImageDraw.Draw(im); s = l//3
    d.rectangle([l//2-s//2, l*3//8-s//2, l//2+s//2, l*3//8+s//2], fill=((i*25) % 255, 90, 200-(i*15)))
    d.text((l//2-s//4, l*3//8-s//3), str(i), fill="white", font=ImageFont.load_default(size=s//2))
    p = os.path.join(out, f"foto{i:02d}.jpg"); im.save(p, quality=90)
    print(p, round(os.path.getsize(p)/1e6, 2), "MB")
