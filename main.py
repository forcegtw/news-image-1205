#!/usr/bin/env python3
"""make.fun news-image entry for 5 December 2026.

Renders a 1024x1024 newspaper front page (newsphoto composite) for the world
news of 5 December 2026 using PIL only, saves it as entry.png next to this
file, then copies it to /output/entry.png (creating the directory if needed).
No network access is used. Self-check: prints the output dimensions and size
and asserts 1024x1024 and <= 1 MiB.
"""
import os
import random
import shutil
import math

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps, ImageEnhance

W = H = 1024
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


def vgrad(w, h, top, bottom):
    g = Image.new("RGB", (1, h))
    px = []
    for y in range(h):
        t = y / max(1, h - 1)
        px.append(tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    g.putdata(px)
    return g.resize((w, h))


def radial_vignette(w, h, strength=140, softness=3):
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    cx, cy = w / 2, h / 2
    maxr = math.hypot(cx, cy)
    steps = 64
    for i in range(steps, 0, -1):
        r = maxr * i / steps
        v = int(strength * (1 - i / steps) ** 1.4)
        d.ellipse([cx - r, cy - r * softness / 3, cx + r, cy + r * softness / 3], fill=v)
    return m.filter(ImageFilter.GaussianBlur(18))


def add_grain(img, amount=18, seed=7):
    rng = random.Random(seed)
    w, h = img.size
    n = Image.new("L", (w // 2, h // 2))
    n.putdata([128 + rng.randint(-amount, amount) for _ in range((w // 2) * (h // 2))])
    n = n.resize((w, h)).filter(ImageFilter.GaussianBlur(0.6))
    return Image.composite(ImageEnhance.Brightness(img).enhance(1.12), img, n.point(lambda v: 60 if v > 128 else 0))


def paper_texture(img, seed=11):
    rng = random.Random(seed)
    w, h = img.size
    t = Image.new("L", (w // 4, h // 4))
    t.putdata([rng.randint(0, 255) for _ in range((w // 4) * (h // 4))])
    t = t.resize((w, h)).filter(ImageFilter.GaussianBlur(1.2))
    return Image.blend(img, Image.merge("RGB", (t, t, t)), 0.045)


def duotone(img, shadow=(14, 20, 28), highlight=(255, 176, 96), mix=(38, 96, 110)):
    g = ImageOps.grayscale(img)
    g = ImageOps.autocontrast(g, cutoff=1)
    out = Image.new("RGB", g.size)
    po, pg = out.load(), g.load()
    for y in range(g.size[1]):
        for x in range(g.size[0]):
            t = pg[x, y] / 255
            if t < 0.6:
                u = t / 0.6
                c = tuple(int(shadow[i] + (mix[i] - shadow[i]) * u) for i in range(3))
            else:
                u = (t - 0.6) / 0.4
                c = tuple(int(mix[i] + (highlight[i] - mix[i]) * u) for i in range(3))
            po[x, y] = c
    return out


def halftone_shade(img, strength=40, seed=3):
    """Subtle diagonal halftone dot pattern darkening the lower part."""
    w, h = img.size
    p = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(p)
    step = 6
    for y in range(0, h, step):
        for x in range(0, w, step):
            ox = (y // step % 2) * (step // 2)
            if (x + ox) // step % 2 == 0:
                d.ellipse([x + ox, y, x + ox + 2, y + 2], fill=strength)
    p = p.filter(ImageFilter.GaussianBlur(0.8))
    dark = Image.new("RGB", (w, h), (0, 0, 0))
    return Image.composite(dark, img, p)


# ---------------------------------------------------------------- lead photo
def lead_tanker_fire(w, h, seed=1):
    """Night sea, burning tankers on the horizon, flames and heavy smoke."""
    rng = random.Random(seed)
    img = vgrad(w, h, (8, 14, 24), (20, 34, 44))
    d = ImageDraw.Draw(img)
    # teal sea with horizontal light streaks
    sea_top = int(h * 0.66)
    for y in range(sea_top, h):
        t = (y - sea_top) / (h - sea_top)
        base = (int(6 + 10 * t), int(20 + 24 * t), int(30 + 28 * t))
        d.line([(0, y), (w, y)], fill=base)
    for _ in range(60):
        y = rng.randint(sea_top + 4, h - 2)
        x = rng.randint(0, w - 80)
        ln = rng.randint(14, 70)
        c = (rng.randint(40, 90), rng.randint(90, 150), rng.randint(110, 160))
        d.line([(x, y), (x + ln, y)], fill=c)
    # horizon glow from the fires
    glow = Image.new("RGB", (w, h), (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for cx, r, col in [(0.28 * w, 200, (255, 110, 20)), (0.55 * w, 150, (255, 70, 12)), (0.78 * w, 170, (255, 90, 24))]:
        gd.ellipse([cx - r, sea_top - r * 0.9, cx + r, sea_top + r * 0.5], fill=col)
    glow = glow.filter(ImageFilter.GaussianBlur(46))
    img = Image.blend(img, Image.blend(img, glow, 0.0), 1.0)
    img = ImageChops_add(img, glow, 0.55)

    # tanker silhouettes on the horizon with flames
    flame_layer = Image.new("RGB", (w, h), (0, 0, 0))
    fd = ImageDraw.Draw(flame_layer)
    for cx, sc in [(0.28 * w, 1.0), (0.55 * w, 0.8), (0.78 * w, 0.9)]:
        bw = 90 * sc
        d.polygon([(cx - bw, sea_top), (cx - bw, sea_top - 16 * sc), (cx - bw * 0.5, sea_top - 24 * sc),
                   (cx + bw * 0.5, sea_top - 24 * sc), (cx + bw, sea_top - 16 * sc), (cx + bw, sea_top)], fill=(10, 8, 6))
        d.rectangle([cx - 8 * sc, sea_top - 62 * sc, cx + 8 * sc, sea_top - 22 * sc], fill=(12, 10, 8))  # superstructure
        # flames: layered orange/yellow blobs
        for _ in range(26):
            fx = cx + rng.uniform(-bw * 0.8, bw * 0.8)
            fh = rng.uniform(18, 66) * sc
            fw = rng.uniform(4, 14)
            col = rng.choice([(255, 168, 40), (255, 120, 20), (255, 210, 90), (240, 80, 10)])
            fd.polygon([(fx - fw, sea_top - 16 * sc), (fx + fw, sea_top - 16 * sc), (fx, sea_top - 16 * sc - fh)], fill=col)
    flame_layer = flame_layer.filter(ImageFilter.GaussianBlur(1.4))
    img = ImageChops_add(img, flame_layer, 0.9)

    # smoke plumes rising and drifting
    smoke = Image.new("L", (w, h), 0)
    sd = ImageDraw.Draw(smoke)
    for cx, sc in [(0.28 * w, 1.0), (0.55 * w, 0.8), (0.78 * w, 0.9)]:
        for i in range(90):
            t = i / 90
            r = (14 + 70 * t) * sc
            sx = cx + t * 120 * sc + rng.uniform(-r * 0.5, r * 0.5)
            sy = sea_top - 30 * sc - t * (h * 0.62)
            sd.ellipse([sx - r, sy - r * 0.7, sx + r, sy + r * 0.7], fill=int(120 * (1 - t * 0.6)))
    smoke = smoke.filter(ImageFilter.GaussianBlur(24))
    dark = ImageEnhance.Brightness(img).enhance(0.35)
    img = Image.composite(dark, img, smoke)
    return img


def ImageChops_add(a, b, factor):
    from PIL import ImageChops
    return Image.blend(a, ImageChops.add(a, b), factor)


# ------------------------------------------------------------ story photos
def skyline_missiles(w, h, seed=2):
    """Kyiv night skyline under missile streaks and air-defence tracers."""
    rng = random.Random(seed)
    img = vgrad(w, h, (16, 22, 34), (34, 30, 40))
    d = ImageDraw.Draw(img)
    d.rectangle([0, int(h * 0.82), w, h], fill=(10, 12, 16))
    rng2 = random.Random(seed + 5)
    x = 0
    while x < w:
        bw = rng2.randint(14, 46)
        bh = rng2.randint(20, int(h * 0.34))
        d.rectangle([x, h - bh, x + bw, h], fill=(6, 8, 12))
        for wx in range(x + 3, x + bw - 3, 6):
            for wy in range(h - bh + 4, h - 4, 9):
                if rng2.random() < 0.35:
                    d.rectangle([wx, wy, wx + 2, wy + 3], fill=(255, 190, 90))
        x += bw + rng2.randint(2, 8)
    # missile streaks
    streak = Image.new("RGB", (w, h), (0, 0, 0))
    sd = ImageDraw.Draw(streak)
    for _ in range(6):
        x0 = rng.randint(40, w - 40); y0 = rng.randint(0, int(h * 0.35))
        x1 = x0 + rng.randint(-60, 60); y1 = y0 + rng.randint(int(h * 0.3), int(h * 0.55))
        for k in range(10):
            a = int(60 + k * 16)
            sd.line([(x0, y0), (x1, y1)], fill=(a, int(a * 0.8), int(a * 0.3)), width=4)
        sd.ellipse([x1 - 5, y1 - 5, x1 + 5, y1 + 5], fill=(255, 190, 80))
    streak = streak.filter(ImageFilter.GaussianBlur(2.2))
    img = ImageChops_add(img, streak, 0.9)
    # searchlight cones
    cone = Image.new("L", (w, h), 0)
    cd = ImageDraw.Draw(cone)
    cd.polygon([(w * 0.2, h), (w * 0.05, 0), (w * 0.45, 0)], fill=46)
    cone = cone.filter(ImageFilter.GaussianBlur(30))
    img = Image.composite(ImageEnhance.Brightness(img).enhance(1.25), img, cone)
    return img


def chart_downturn(w, h, seed=3):
    """Falling market: dark trading screen, red line and bars dropping."""
    rng = random.Random(seed)
    img = vgrad(w, h, (10, 12, 18), (26, 14, 16))
    d = ImageDraw.Draw(img)
    pts = []
    y = h * 0.28
    for i in range(1, 15):
        x = w * i / 15
        y = min(h * 0.92, y + rng.uniform(6, 34) - (6 if i % 4 else 0))
        pts.append((x, y))
    for i in range(len(pts) - 1):
        d.line([pts[i], pts[i + 1]], fill=(255, 60, 60), width=4)
    # area under curve
    poly = [(0, pts[0][1])] + pts + [(w, pts[-1][1]), (w, h), (0, h)]
    shade = Image.new("RGB", (w, h), (120, 10, 10))
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).polygon(poly, fill=70)
    mask = mask.filter(ImageFilter.GaussianBlur(4))
    img = Image.composite(shade, img, mask)
    for i in range(0, w, 40):
        d.line([(i, 0), (i, h)], fill=(255, 255, 255, 8), width=1)
    return img


def super_storm(w, h, seed=4):
    """Satellite-style giant storm spiral over ocean."""
    rng = random.Random(seed)
    img = vgrad(w, h, (6, 14, 22), (10, 26, 34))
    cx, cy = w * 0.5, h * 0.52
    swirl = Image.new("L", (w, h), 0)
    sd = ImageDraw.Draw(swirl)
    for arm in range(3):
        for i in range(140):
            t = i / 140
            ang = arm * 2 * math.pi / 3 + t * 4.2
            r = 12 + t * w * 0.42
            x = cx + math.cos(ang) * r * 1.05
            y = cy + math.sin(ang) * r * 0.82
            rr = 8 + t * 26
            sd.ellipse([x - rr, y - rr * 0.7, x + rr, y + rr * 0.7], fill=int(200 * (1 - t * 0.7)))
    for i in range(60):
        r = rng.uniform(0, w * 0.36)
        ang = rng.uniform(0, 6.3)
        sd.ellipse([cx + math.cos(ang) * r - 30, cy + math.sin(ang) * r * 0.8 - 20,
                    cx + math.cos(ang) * r + 30, cy + math.sin(ang) * r * 0.8 + 20],
                   fill=rng.randint(60, 140))
    swirl = swirl.filter(ImageFilter.GaussianBlur(10))
    bright = Image.new("RGB", (w, h), (150, 190, 205))
    img = Image.composite(bright, img, swirl)
    # eye
    d = ImageDraw.Draw(img)
    d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=(4, 10, 14))
    return img


def gaza_patrol(w, h, seed=5):
    """Dusk skyline of rubble with silhouette figures and a helmeted patrol."""
    rng = random.Random(seed)
    img = vgrad(w, h, (60, 46, 40), (28, 22, 20))
    d = ImageDraw.Draw(img)
    # sun disc, dusty
    d.ellipse([w * 0.62, h * 0.12, w * 0.62 + 90, h * 0.12 + 90], fill=(255, 120, 30))
    glow = Image.new("RGB", (w, h), (0, 0, 0))
    ImageDraw.Draw(glow).ellipse([w * 0.55, h * 0.05, w * 0.55 + 240, h * 0.05 + 240], fill=(120, 50, 10))
    img = ImageChops_add(img, glow.filter(ImageFilter.GaussianBlur(40)), 0.5)
    rng2 = random.Random(seed + 9)
    # rubble skyline
    x = 0
    while x < w:
        bw = rng2.randint(24, 70)
        bh = rng2.randint(16, int(h * 0.45))
        d.rectangle([x, h - bh, x + bw, h], fill=(14, 11, 10))
        x += bw + rng2.randint(0, 6)
    # figures
    for fx in (w * 0.3, w * 0.38, w * 0.62):
        fh = h * 0.16
        fy = h - fh
        d.rectangle([fx - 6, fy + fh * 0.35, fx + 6, fy + fh], fill=(4, 4, 4))
        d.ellipse([fx - 8, fy + fh * 0.12, fx + 8, fy + fh * 0.42], fill=(4, 4, 4))
        d.rectangle([fx - 10, fy + fh * 0.18, fx + 10, fy + fh * 0.3], fill=(6, 6, 6))
    return img


# ------------------------------------------------------------------ layout
def draw_wrapped(d, xy, text, f, fill, max_w, leading=1.18, align_right_x=None):
    x, y = xy
    words = text.split()
    line = ""
    lines = []
    for wd in words:
        t = (line + " " + wd).strip()
        if d.textlength(t, font=f) <= max_w:
            line = t
        else:
            lines.append(line)
            line = wd
    if line:
        lines.append(line)
    for ln in lines:
        lx = x if align_right_x is None else align_right_x - d.textlength(ln, font=f)
        d.text((lx, y), ln, font=f, fill=fill)
        y += int(f.size * leading)
    return y


def panel(img, box, photo, head, kicker, accent):
    x0, y0, x1, y1 = box
    pw, ph = x1 - x0, y1 - y0
    ph_img = photo(pw, ph) if callable(photo) else photo.resize((pw, ph))
    ph_img = duotone(ph_img)
    ph_img = halftone_shade(ph_img, strength=34)
    vm = radial_vignette(pw, ph, strength=120, softness=2)
    dark = Image.new("RGB", (pw, ph), (0, 0, 0))
    ph_img = Image.composite(dark, ph_img, vm)
    ph_img = add_grain(ph_img, 14, seed=int(x0 + y0))
    img.paste(ph_img, (x0, y0))
    d = ImageDraw.Draw(img)
    # gradient scrim at bottom for text
    scrim = vgrad(pw, int(ph * 0.55), (0, 0, 0), (0, 0, 0))
    mask = Image.new("L", (pw, int(ph * 0.55)), 0)
    md = ImageDraw.Draw(mask)
    for yy in range(int(ph * 0.55)):
        a = int(200 * (yy / max(1, int(ph * 0.55) - 1)) ** 1.6)
        md.line([(0, yy), (pw, yy)], fill=a)
    img.paste(Image.new("RGB", (pw, int(ph * 0.55)), (0, 0, 0)), (x0, y1 - int(ph * 0.55)), mask)
    d = ImageDraw.Draw(img)
    # kicker bar
    d.rectangle([x0, y0, x0 + 4, y0 + 22], fill=accent)
    kf = font(SANS_BOLD, 11)
    d.text((x0 + 10, y0 + 5), kicker, font=kf, fill=accent)
    hf = font(SERIF_BOLD, 21)
    draw_wrapped(d, (x0 + 10, y1 - int(ph * 0.44)), head, hf, (245, 240, 232), pw - 22)
    return img


def main():
    img = Image.new("RGB", (W, H), (24, 22, 20))
    # paper base with subtle texture
    rng = random.Random(42)
    tex = Image.new("L", (W // 2, H // 2))
    tex.putdata([rng.randint(120, 135) for _ in range((W // 2) * (H // 2))])
    tex = tex.resize((W, H)).filter(ImageFilter.GaussianBlur(0.8))
    base = Image.merge("RGB", (tex.point(lambda v: int(v * 0.10)), tex.point(lambda v: int(v * 0.10)),
                               tex.point(lambda v: int(v * 0.095))))
    img = ImageChops_add(img, base, 1.0)

    d = ImageDraw.Draw(img)
    # masthead
    d.rectangle([0, 0, W, 118], fill=(16, 15, 14))
    mf = font(SERIF_BOLD, 52)
    d.text((W / 2 - d.textlength("THE DAILY SIGNAL", font=mf) / 2, 16), "THE DAILY SIGNAL", font=mf, fill=(238, 232, 222))
    df = font(SANS_BOLD, 20)
    dateline = "5 DECEMBER 2026"
    d.text((W / 2 - d.textlength(dateline, font=df) / 2, 82), dateline, font=df, fill=(255, 150, 50))
    d.rectangle([0, 118, W, 122], fill=(200, 160, 90))

    # ---- LEAD: full-width photo
    lead_h = 430
    lead = lead_tanker_fire(W, lead_h)
    lead = halftone_shade(lead, strength=26)
    vm = radial_vignette(W, lead_h, strength=150, softness=2)
    lead = Image.composite(Image.new("RGB", (W, lead_h), (0, 0, 0)), lead, vm)
    lead = add_grain(lead, 22, seed=5)
    img.paste(lead, (0, 122))
    d = ImageDraw.Draw(img)
    # lead headline on scrim
    scrim = Image.new("L", (W, 150), 0)
    sd = ImageDraw.Draw(scrim)
    for yy in range(150):
        sd.line([(0, yy), (W, yy)], fill=int(230 * (yy / 149) ** 1.7))
    img.paste(Image.new("RGB", (W, 150), (5, 5, 5)), (0, lead_h + 122 - 150), scrim)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 130, 6, 190], fill=(255, 90, 20))
    kf = font(SANS_BOLD, 12)
    d.text((18, 134), "MIDDLE EAST - STRAIT OF HORMUZ", font=kf, fill=(255, 120, 30))
    hf = font(SERIF_BOLD, 44)
    y = draw_wrapped(d, (18, 158), "FIVE TANKERS ablaze", hf, (250, 246, 240), W - 36)
    hf2 = font(SERIF_BOLD, 26)
    draw_wrapped(d, (18, y + 4), "in the Strait of Hormuz; IRGC blames illicit crude, unauthorised routes",
                 hf2, (255, 170, 90), W - 300)

    # ---- 4 story panels in 2x2 grid
    gx, gy = 8, 122 + lead_h + 6
    gap = 8
    gw = (W - 3 * gx) // 2
    gh = (H - gy - 30 - gap) // 2
    panels = [
        (skyline_missiles, "WORLD - KYIV", "RUSSIA UNLEASHES 'MASSIVE ATTACK'; 2 dead, nuclear plant 'threat to the entire world' - IAEA", (140, 180, 255)),
        (chart_downturn, "ECONOMY - WASHINGTON", "US PAYROLLS FALL 6,000; jobless at 4% as AI selloff and Nvidia 10-Q delay rattle markets", (255, 90, 90)),
        (super_storm, "CLIMATE - GENEVA", "SUPER EL NINO, strongest on record, to grip the globe into 2027: droughts and floods - WMO", (120, 220, 200)),
        (gaza_patrol, "MIDDLE EAST - GAZA", "PEACEKEEPERS TO READY TECHNOCRATS TO DISARM; IDF strikes kill 2 Hamas operatives", (255, 170, 80)),
    ]
    for i, (ph, kick, head, acc) in enumerate(panels):
        col, row = i % 2, i // 2
        box = (gx + col * (gw + gap), gy + row * (gh + gap), gx + col * (gw + gap) + gw, gy + row * (gh + gap) + gh)
        panel(img, box, ph, head, kick, acc)

    # ---- bottom ticker bar
    d = ImageDraw.Draw(img)
    d.rectangle([0, H - 30, W, H], fill=(14, 13, 12))
    tf = font(SANS_BOLD, 13)
    d.text((14, H - 25), "TANKER FIRES  |  KYIV STRUCK  |  PAYROLLS -6,000  |  SUPER EL NINO  |  GAZA FORCE",
           font=tf, fill=(230, 190, 120))

    # global finish: grain + vignette
    img = add_grain(img, 12, seed=99)
    vm = radial_vignette(W, H, strength=90, softness=2)
    img = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), img, vm)
    img = paper_texture(img)
    img = ImageEnhance.Contrast(img).enhance(1.05)

    img = img.convert("RGB").quantize(colors=256, method=Image.MEDIANCUT, dither=Image.FLOYDSTEINBERG).convert("RGB")
    img.save(OUT, "PNG", optimize=True)
    size = os.path.getsize(OUT)
    assert img.size == (W, H), img.size
    assert size <= 1024 * 1024, size
    print(f"entry.png {img.size[0]}x{img.size[1]} {size} bytes")

    # deliver: copy committed render to /output/entry.png
    try:
        os.makedirs("/output", exist_ok=True)
        shutil.copyfile(OUT, "/output/entry.png")
        print("copied to /output/entry.png")
    except PermissionError:
        print("/output not writable in this environment")


if __name__ == "__main__":
    main()
