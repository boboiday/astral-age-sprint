#!/usr/bin/env python3
"""Render the eight Astral Age pilot scenes as stills with PIL + numpy.

Every frame is drawn procedurally: layered radial gradients for the nebula,
blurred glows, scattered stars, chrome shapes, sigil rings and one hooded
traveller silhouette who appears in the opening shot and returns in the
bookend. No borrowed imagery, no text anywhere. Stills are rendered small
then upscaled, which gives the soft airbrushed 80s look.
"""

import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 540, 960
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scenes")
os.makedirs(OUT, exist_ok=True)

rng = random.Random(1987)


def vgrad(top, mid, bot):
    """Vertical three-stop gradient as an RGB array."""
    t = np.linspace(0, 1, H)[:, None, None]
    top_a = np.array(top, dtype=float)
    mid_a = np.array(mid, dtype=float)
    bot_a = np.array(bot, dtype=float)
    upper = top_a + (mid_a - top_a) * np.clip(t * 2, 0, 1)
    lower = mid_a + (bot_a - mid_a) * np.clip(t * 2 - 1, 0, 1)
    arr = np.where(t < 0.5, upper, lower)
    return np.repeat(np.repeat(arr, W, axis=1), 1, axis=1).astype(np.uint8)


def blob(arr, cx, cy, r, color, strength=1.0):
    """Add a soft radial glow blob to an RGB array (in place)."""
    yy, xx = np.mgrid[0:H, 0:W]
    d2 = ((xx - cx) ** 2 + (yy - cy) ** 2) / float(r * r)
    fall = np.exp(-d2 * 2.2) * strength
    for c in range(3):
        arr[:, :, c] = np.clip(
            arr[:, :, c].astype(float) + fall * color[c], 0, 255
        ).astype(np.uint8)


def stars(draw, n, ymax=900, size_max=2):
    for _ in range(n):
        x = rng.randint(0, W - 1)
        y = rng.randint(0, ymax)
        s = rng.randint(1, size_max)
        b = rng.randint(150, 255)
        col = (b, b, min(255, b + 20))
        draw.ellipse([x, y, x + s, y + s], fill=col)
        if s == 2 and rng.random() < 0.3:
            draw.line([x - 3, y + 1, x + 5, y + 1], fill=(b, b, b), width=1)
            draw.line([x + 1, y - 3, x + 1, y + 5], fill=(b, b, b), width=1)


def chrome_poly(base, pts, light=(235, 240, 255), mid=(150, 160, 200),
                dark=(60, 70, 110)):
    """Fill a polygon with a diagonal chrome gradient + bright top edge."""
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    md.polygon(pts, fill=255)
    grad = np.zeros((H, W, 3), dtype=np.uint8)
    yy, xx = np.mgrid[0:H, 0:W]
    t = np.clip((xx + yy) / float(W + H), 0, 1)
    for c in range(3):
        grad[:, :, c] = (
            np.array(dark)[c] * (1 - t) + np.array(light)[c] * t
        ).astype(np.uint8)
    band = np.sin(t * math.pi * 3) * 0.5 + 0.5
    for c in range(3):
        grad[:, :, c] = np.clip(
            grad[:, :, c].astype(float) * 0.7 + band * 90, 0, 255
        ).astype(np.uint8)
    gimg = Image.fromarray(grad)
    base.paste(gimg, (0, 0), mask)
    d = ImageDraw.Draw(base)
    d.line(pts + [pts[0]], fill=(255, 255, 255), width=2)
    return base


def traveller(draw, x, y, s=1.0, pose="stand", rim=(190, 160, 255)):
    """Hooded traveller silhouette, s scales height (~150px at s=1)."""
    h = 150 * s
    w = 78 * s
    # rim light: same shape shifted up-left, drawn first in rim colour
    def shape(dx, dy, fill):
        # cloak: wide flared robe with shoulders
        draw.polygon([
            (x - w * 0.34 + dx, y - h * 0.62 + dy),
            (x + w * 0.34 + dx, y - h * 0.62 + dy),
            (x + w * 0.55 + dx, y - h * 0.30 + dy),
            (x + w * 0.66 + dx, y + dy),
            (x - w * 0.66 + dx, y + dy),
            (x - w * 0.55 + dx, y - h * 0.30 + dy),
        ], fill=fill)
        # hood: rounded cowl with a soft point
        draw.ellipse([
            x - w * 0.30 + dx, y - h * 0.88 + dy,
            x + w * 0.30 + dx, y - h * 0.52 + dy,
        ], fill=fill)
        draw.polygon([
            (x - w * 0.26 + dx, y - h * 0.72 + dy),
            (x + w * 0.26 + dx, y - h * 0.72 + dy),
            (x + dx, y - h * 0.98 + dy),
        ], fill=fill)
        # face shadow inside hood
        draw.ellipse([
            x - w * 0.15 + dx, y - h * 0.82 + dy,
            x + w * 0.15 + dx, y - h * 0.60 + dy,
        ], fill=fill)
        if pose == "reach":
            draw.line([x + w * 0.3 + dx, y - h * 0.5 + dy,
                       x + w * 0.85 + dx, y - h * 0.95 + dy],
                      fill=fill, width=max(2, int(7 * s)))
        elif pose == "walk":
            draw.line([x - w * 0.3 + dx, y - h * 0.45 + dy,
                       x - w * 0.7 + dx, y - h * 0.05 + dy],
                      fill=fill, width=max(2, int(6 * s)))
    shape(-2, -2, rim)
    shape(0, 0, (8, 6, 18))
    # two tiny star eyes in the hood shadow
    draw.point([(x - 3, y - h * 0.72), (x + 3, y - h * 0.72)],
               fill=(255, 240, 180))


def ridge(draw, ybase, jag, fill):
    pts = [(0, H)]
    x = 0
    while x < W:
        pts.append((x, ybase + rng.randint(-jag, jag)))
        x += rng.randint(30, 70)
    pts += [(W, H)]
    draw.polygon(pts, fill=fill)


def finish(arr, name, blur=1.2):
    img = Image.fromarray(arr)
    img = img.filter(ImageFilter.GaussianBlur(blur))
    img = img.resize((1080, 1920), Image.LANCZOS)
    img.save(os.path.join(OUT, name))
    print("wrote", name)


def scene1():
    arr = vgrad((12, 6, 40), (58, 20, 96), (16, 8, 34))
    blob(arr, 380, 220, 260, (150, 60, 220), 0.9)
    blob(arr, 120, 420, 200, (60, 40, 160), 0.7)
    blob(arr, 420, 120, 150, (255, 120, 200), 0.5)
    img = Image.fromarray(arr)
    d = ImageDraw.Draw(img)
    stars(d, 220)
    # huge ringed planet, upper right, with a night-side shadow
    d.ellipse([300, 60, 520, 280], fill=(214, 178, 220), outline=(255, 220, 240))
    d.ellipse([330, 90, 490, 250], fill=(178, 120, 190))
    d.ellipse([300, 120, 470, 290], fill=(120, 70, 140))
    d.ellipse([330, 70, 460, 180], fill=(226, 190, 228))
    d.ellipse([250, 130, 570, 230], outline=(240, 200, 255), width=5)
    d.ellipse([235, 120, 585, 240], outline=(200, 160, 230), width=3)
    ridge(d, 780, 26, (10, 5, 24))
    ridge(d, 830, 18, (6, 3, 16))
    traveller(d, 270, 800, s=1.15)
    img = img.filter(ImageFilter.GaussianBlur(0.6))
    img = img.resize((1080, 1920), Image.LANCZOS)
    img.save(os.path.join(OUT, "scene-0.png"))
    print("wrote scene-0.png")


def scene2():
    arr = vgrad((40, 8, 70), (150, 30, 120), (30, 6, 50))
    blob(arr, 270, 700, 320, (255, 60, 160), 0.9)
    blob(arr, 80, 300, 220, (120, 40, 200), 0.8)
    blob(arr, 480, 200, 180, (255, 140, 90), 0.45)
    img = Image.fromarray(arr)
    d = ImageDraw.Draw(img)
    stars(d, 260)
    # chrome pyramid floating over the magenta sea
    chrome_poly(img, [(270, 250), (430, 560), (110, 560)])
    d.line([(270, 250), (270, 560)], fill=(255, 255, 255), width=2)
    # reflection in the sea
    d.polygon([(270, 640), (400, 900), (140, 900)], fill=(90, 30, 90))
    d.line([(140, 900), (400, 900)], fill=(255, 120, 200), width=2)
    # horizon glow
    d.line([(0, 640), (W, 640)], fill=(255, 150, 220), width=3)
    img = img.filter(ImageFilter.GaussianBlur(0.6))
    img = img.resize((1080, 1920), Image.LANCZOS)
    img.save(os.path.join(OUT, "scene-1.png"))
    print("wrote scene-1.png")


def scene3():
    arr = vgrad((8, 20, 60), (30, 60, 130), (10, 8, 40))
    blob(arr, 270, 400, 300, (80, 180, 255), 0.7)
    blob(arr, 100, 150, 180, (140, 80, 255), 0.6)
    img = Image.fromarray(arr)
    d = ImageDraw.Draw(img)
    stars(d, 200)
    cx, cy = 270, 400
    # glowing sigil: concentric rings, ticks, glyph dots
    for r, wd in [(190, 4), (150, 3), (110, 6), (70, 3)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r],
                  outline=(150, 230, 255), width=wd)
    for k in range(24):
        a = k * math.pi / 12
        x0 = cx + 150 * math.cos(a)
        y0 = cy + 150 * math.sin(a)
        x1 = cx + (170 if k % 2 == 0 else 160) * math.cos(a)
        y1 = cy + (170 if k % 2 == 0 else 160) * math.sin(a)
        d.line([x0, y0, x1, y1], fill=(180, 240, 255), width=3)
    for k in range(12):
        a = k * math.pi / 6 + 0.26
        x = cx + 110 * math.cos(a)
        y = cy + 110 * math.sin(a)
        d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(255, 220, 130))
    d.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill=(255, 240, 180))
    ridge(d, 830, 16, (8, 10, 30))
    traveller(d, 270, 845, s=0.7)
    img = img.filter(ImageFilter.GaussianBlur(0.6))
    img = img.resize((1080, 1920), Image.LANCZOS)
    img.save(os.path.join(OUT, "scene-2.png"))
    print("wrote scene-2.png")


def scene4():
    arr = vgrad((20, 6, 60), (90, 30, 140), (12, 6, 30))
    blob(arr, 270, 300, 280, (170, 80, 230), 0.8)
    blob(arr, 270, 700, 240, (60, 120, 255), 0.6)
    img = Image.fromarray(arr)
    d = ImageDraw.Draw(img)
    stars(d, 180)
    # canyon walls left and right
    d.polygon([(0, 0), (150, 0), (110, 960), (0, 960)], fill=(14, 8, 34))
    d.polygon([(W, 0), (400, 0), (440, 960), (W, 960)], fill=(12, 7, 30))
    # star waterfall: dense falling streaks down the middle
    for _ in range(240):
        x = rng.randint(170, 370)
        y = rng.randint(0, 940)
        ln = rng.randint(8, 30)
        b = rng.randint(140, 255)
        d.line([x, y, x, y + ln], fill=(b, b, 255), width=2)
    d.ellipse([200, 120, 340, 260], fill=(220, 200, 255))
    ridge(d, 850, 14, (8, 6, 26))
    traveller(d, 270, 860, s=0.85, pose="walk")
    img = img.filter(ImageFilter.GaussianBlur(0.6))
    img = img.resize((1080, 1920), Image.LANCZOS)
    img.save(os.path.join(OUT, "scene-3.png"))
    print("wrote scene-3.png")


def scene5():
    arr = vgrad((30, 10, 70), (120, 40, 140), (16, 8, 36))
    blob(arr, 90, 250, 200, (255, 90, 180), 0.8)
    blob(arr, 470, 600, 220, (90, 140, 255), 0.7)
    img = Image.fromarray(arr)
    d = ImageDraw.Draw(img)
    stars(d, 220)
    cx, cy, r = 270, 430, 175
    # sigil halo behind the sphere
    d.ellipse([cx - r - 26, cy - r - 26, cx + r + 26, cy + r + 26],
              outline=(255, 210, 140), width=5)
    for k in range(16):
        a = k * math.pi / 8
        x0 = cx + (r + 26) * math.cos(a)
        y0 = cy + (r + 26) * math.sin(a)
        x1 = cx + (r + 44) * math.cos(a)
        y1 = cy + (r + 44) * math.sin(a)
        d.line([x0, y0, x1, y1], fill=(255, 220, 150), width=3)
    # chrome sphere: radial shading via nested circles
    for i in range(40, 0, -1):
        rr = r * i / 40
        shade = int(60 + 180 * (1 - i / 40))
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr],
                  fill=(shade, shade + 10, min(255, shade + 60)))
    # nebula reflection blobs clipped inside the sphere
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    refl = Image.new("RGB", (W, H), (0, 0, 0))
    rd = ImageDraw.Draw(refl)
    rd.ellipse([cx - 120, cy - 140, cx + 20, cy - 20], fill=(255, 90, 190))
    rd.ellipse([cx - 40, cy + 30, cx + 130, cy + 150], fill=(90, 140, 255))
    rd.ellipse([cx - 140, cy + 60, cx - 30, cy + 140], fill=(150, 80, 255))
    img.paste(Image.blend(img, refl, 0.55), (0, 0), mask)
    d = ImageDraw.Draw(img)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 255, 255), width=3)
    d.ellipse([cx - 90, cy - 120, cx - 10, cy - 50], fill=(255, 255, 255))
    ridge(d, 850, 14, (8, 6, 26))
    img = img.filter(ImageFilter.GaussianBlur(0.6))
    img = img.resize((1080, 1920), Image.LANCZOS)
    img.save(os.path.join(OUT, "scene-4.png"))
    print("wrote scene-4.png")


def scene6():
    arr = vgrad((10, 8, 50), (70, 30, 120), (14, 8, 32))
    blob(arr, 140, 250, 200, (255, 170, 120), 0.7)
    blob(arr, 430, 200, 180, (140, 180, 255), 0.7)
    img = Image.fromarray(arr)
    d = ImageDraw.Draw(img)
    stars(d, 240)
    # twin moons
    d.ellipse([70, 130, 190, 250], fill=(255, 230, 190))
    d.ellipse([90, 150, 170, 230], fill=(240, 200, 160))
    d.ellipse([380, 100, 480, 200], fill=(200, 220, 255))
    d.ellipse([395, 115, 465, 185], fill=(170, 195, 240))
    # crystal spire
    chrome_poly(img, [(270, 300), (340, 780), (200, 780)])
    d.line([(270, 300), (270, 780)], fill=(255, 255, 255), width=2)
    ridge(d, 830, 16, (8, 6, 26))
    traveller(d, 150, 845, s=0.9, pose="reach")
    img = img.filter(ImageFilter.GaussianBlur(0.6))
    img = img.resize((1080, 1920), Image.LANCZOS)
    img.save(os.path.join(OUT, "scene-5.png"))
    print("wrote scene-5.png")


def scene7():
    arr = vgrad((40, 8, 80), (140, 40, 130), (20, 8, 40))
    blob(arr, 270, 420, 320, (255, 120, 200), 0.8)
    img = Image.fromarray(arr)
    d = ImageDraw.Draw(img)
    stars(d, 260)
    cx, cy = 270, 430
    # star-gate portal ring, bright core
    for r, wd, col in [(230, 10, (255, 240, 200)), (200, 4, (255, 200, 240)),
                       (165, 3, (180, 220, 255))]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col, width=wd)
    d.ellipse([cx - 160, cy - 160, cx + 160, cy + 160], fill=(255, 225, 200))
    d.ellipse([cx - 120, cy - 120, cx + 120, cy + 120], fill=(255, 245, 230))
    # traveller silhouetted inside the light
    traveller(d, 270, 560, s=1.0)
    ridge(d, 850, 14, (8, 6, 26))
    img = img.filter(ImageFilter.GaussianBlur(0.6))
    img = img.resize((1080, 1920), Image.LANCZOS)
    img.save(os.path.join(OUT, "scene-6.png"))
    print("wrote scene-6.png")


def scene8():
    arr = vgrad((12, 6, 40), (58, 20, 96), (16, 8, 34))
    blob(arr, 380, 220, 260, (150, 60, 220), 0.9)
    blob(arr, 120, 420, 200, (60, 40, 160), 0.7)
    blob(arr, 420, 120, 150, (255, 120, 200), 0.5)
    img = Image.fromarray(arr)
    d = ImageDraw.Draw(img)
    stars(d, 220)
    # smaller ringed planet, same sky as the opening
    d.ellipse([330, 90, 500, 260], fill=(214, 178, 220), outline=(255, 220, 240))
    d.ellipse([355, 115, 475, 235], fill=(178, 120, 190))
    d.ellipse([290, 150, 540, 225], outline=(240, 200, 255), width=4)
    # sigil glowing in the sky
    sx, sy = 150, 260
    for r, wd in [(70, 3), (48, 2), (26, 2)]:
        d.ellipse([sx - r, sy - r, sx + r, sy + r],
                  outline=(255, 220, 140), width=wd)
    d.ellipse([sx - 8, sy - 8, sx + 8, sy + 8], fill=(255, 240, 180))
    ridge(d, 780, 26, (10, 5, 24))
    ridge(d, 830, 18, (6, 3, 16))
    traveller(d, 270, 800, s=1.15)
    # small light held in the traveller's hand
    d.ellipse([300, 690, 330, 720], fill=(255, 240, 170))
    d.ellipse([288, 678, 342, 732], outline=(255, 220, 120), width=3)
    img = img.filter(ImageFilter.GaussianBlur(0.6))
    img = img.resize((1080, 1920), Image.LANCZOS)
    img.save(os.path.join(OUT, "scene-7.png"))
    print("wrote scene-7.png")


if __name__ == "__main__":
    scene1()
    scene2()
    scene3()
    scene4()
    scene5()
    scene6()
    scene7()
    scene8()
    print("all 8 scenes rendered")
