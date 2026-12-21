"""Compose the app icon from a Godot render of the cab on the road.

    xvfb-run -a godot --path . --rendering-driver opengl3 --resolution 1024x1024 \
        --script res://tools/render_icon.gd -- RENDER.png -112 -17 road
    python3 tools/make_icon.py RENDER.png

Writes assets/icon.png (1024) and assets/icon.ico (16-256). Needs Pillow.
"""
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

F = "assets/fonts/BarlowCondensed-Bold.ttf"
scene = Image.open(sys.argv[1]).convert("RGBA")


def grad(n, top, bot):
    g = Image.new("RGBA", (n, n))
    d = ImageDraw.Draw(g)
    for y in range(n):
        t = y / (n - 1)
        d.line([(0, y), (n, y)], fill=tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)) + (255,))
    return g


def gold_one(h):
    """A big gold numeral 1: banded gold fill, dark rim, bevel highlight and drop shadow."""
    f = ImageFont.truetype(F, int(h))
    m = Image.new("L", (int(h), int(h * 1.3)), 0)
    ImageDraw.Draw(m).text((m.size[0] // 2, m.size[1] // 2), "1", font=f, fill=255, anchor="mm")
    m = m.crop(m.getbbox())
    pad = int(h * 0.08)
    big = Image.new("L", (m.size[0] + pad * 2, m.size[1] + pad * 2), 0)
    big.paste(m, (pad, pad))
    rim = big.filter(ImageFilter.MaxFilter(int(h * 0.045) // 2 * 2 + 1))
    out = Image.new("RGBA", big.size, (0, 0, 0, 0))
    out.paste(Image.new("RGBA", big.size, (40, 20, 5, 170)), (int(pad * 0.6), int(pad * 0.8)),
              rim.filter(ImageFilter.GaussianBlur(h * 0.02)))
    out.paste(Image.new("RGBA", big.size, (92, 52, 8, 255)), (0, 0), rim)
    gold = Image.new("RGBA", big.size)
    gd = ImageDraw.Draw(gold)
    stops = [(0, (255, 246, 190)), (0.35, (255, 206, 72)), (0.62, (214, 140, 24)), (0.78, (246, 190, 70)), (1, (170, 98, 14))]
    for y in range(big.size[1]):
        t = y / big.size[1]
        for (a, ca), (b, cb) in zip(stops, stops[1:]):
            if a <= t <= b:
                u = (t - a) / (b - a)
                c = tuple(int(ca[i] + (cb[i] - ca[i]) * u) for i in range(3))
                break
        gd.line([(0, y), (big.size[0], y)], fill=c + (255,))
    out.paste(gold, (0, 0), big)
    hl = ImageChops.subtract(big, ImageChops.offset(big, int(h * 0.02), int(h * 0.02)))
    out.paste(Image.new("RGBA", big.size, (255, 252, 230, 255)), (0, 0), hl.filter(ImageFilter.GaussianBlur(1)))
    return out


def star(d, cx, cy, r):
    k = r * 0.28
    d.polygon([(cx, cy - r), (cx + k, cy - k), (cx + r, cy), (cx + k, cy + k), (cx, cy + r), (cx - k, cy + k),
               (cx - r, cy), (cx - k, cy - k)], fill=(255, 250, 215, 255))


def icon(n=1024, badge=True):
    mask = Image.new("L", (n, n), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, n - 1, n - 1], radius=int(n * 0.215), fill=255)
    im = Image.alpha_composite(grad(n, (252, 196, 82), (214, 120, 30)), scene.resize((n, n), Image.LANCZOS))
    if badge:
        one = gold_one(n * 0.44)
        im.alpha_composite(one, (int(n * 0.79) - one.size[0] // 2, int(n * 0.03)))
        d = ImageDraw.Draw(im)
        for cx, cy, r in [(0.93, 0.08, 0.035), (0.62, 0.12, 0.024), (0.95, 0.36, 0.02)]:
            star(d, cx * n, cy * n, r * n)
    res = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    res.paste(im, (0, 0), mask)
    return res


icon(1024).save("assets/icon.png")
sizes = [16, 24, 32, 48, 64, 128, 256]
imgs = [icon(512, badge=s >= 32).resize((s, s), Image.LANCZOS) for s in sizes]
imgs[-1].save("assets/icon.ico", format="ICO", sizes=[(s, s) for s in sizes], append_images=imgs[:-1])
print("wrote assets/icon.png and assets/icon.ico")
