# Draws the Turjuman icon (speech bubble with the letter ت) -> assets/icon.ico + assets/logo.png
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(os.path.dirname(HERE), "assets")
S = 1024


def draw(size):
    k = 4  # supersample
    W = size * k
    img = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    # vertical gradient blue -> violet
    grad = Image.new("RGBA", (W, W))
    gd = ImageDraw.Draw(grad)
    top, bot = (61, 123, 224), (106, 76, 230)
    for y in range(W):
        t = y / (W - 1)
        gd.line([(0, y), (W, y)], fill=tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)) + (255,))
    mask = Image.new("L", (W, W), 0)
    md = ImageDraw.Draw(mask)
    pad = int(W * 0.06)
    md.rounded_rectangle([pad, pad, W - pad, W - pad], radius=int(W * 0.22), fill=255)
    img.paste(grad, (0, 0), mask)
    d = ImageDraw.Draw(img)
    # white speech bubble
    bx0, by0, bx1, by1 = int(W * 0.20), int(W * 0.20), int(W * 0.80), int(W * 0.70)
    d.rounded_rectangle([bx0, by0, bx1, by1], radius=int(W * 0.13), fill=(255, 255, 255, 255))
    d.polygon([(int(W * 0.30), by1 - 2), (int(W * 0.28), int(W * 0.84)), (int(W * 0.47), by1 - 2)],
              fill=(255, 255, 255, 255))
    # the letter ت in the bubble
    font = None
    for f in ("segoeuib.ttf", "arialbd.ttf", "tahomabd.ttf", "arial.ttf"):
        p = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts", f)
        if os.path.isfile(p):
            font = ImageFont.truetype(p, int(W * 0.40))
            break
    txt = "ت"
    l, t, r, b = d.textbbox((0, 0), txt, font=font)
    cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2
    d.text((cx - (l + r) / 2, cy - (t + b) / 2), txt, font=font, fill=(78, 92, 228, 255))
    return img.resize((size, size), Image.LANCZOS)


big = draw(512)
big.save(os.path.join(ASSETS, "logo.png"))
big.save(os.path.join(ASSETS, "icon.ico"), sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
print("icon ok")
