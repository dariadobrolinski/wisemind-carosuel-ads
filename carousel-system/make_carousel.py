"""Render a WiseMind TikTok carousel (3:4, 1080x1440) from a JSON spec, following BRAND_STYLE.md.

Usage: python3 make_carousel.py spec.json out_dir logo.png lexend.ttf cta.png
Slide types: hook, text, takeaway, cta (open layouts, warm blooms, no cards)
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1440
MARGIN = 96

# Base palette (BRAND_STYLE.md)
CREAM_GRAIN = "#F4EDE1"
CARD = "#FFFDF9"
CHARCOAL = "#3D3A35"
SECONDARY = "#6F6961"
TERTIARY = "#8A8177"
BORDER = "#D8D0C4"

MODULES = {
    "mindfulness": {"name": "Mindfulness", "main": "#D9C8F0", "pair": "#CFE2C3", "third": "#F2CFDD", "strong": "#675879", "soft": "#EEE8F2"},
    "distress": {"name": "Distress Tolerance", "main": "#C6DDB5", "pair": "#F3E3A2", "third": "#BFE3D2", "strong": "#526A4A", "soft": "#E6EDE2"},
    "emotion": {"name": "Emotion Regulation", "main": "#F7C9A2", "pair": "#F3C3D3", "third": "#F5E1A4", "strong": "#9A573F", "soft": "#F4E2DA"},
    "interpersonal": {"name": "Interpersonal Effectiveness", "main": "#BED6F2", "pair": "#D8C9F0", "third": "#BCE6E1", "strong": "#5F718A", "soft": "#E4EAF0"},
}

_FONT_PATH = None


def rgb(hex_):
    hex_ = hex_.lstrip("#")
    return tuple(int(hex_[i:i + 2], 16) for i in (0, 2, 4))


def mix(c1, c2, t):
    a, b = rgb(c1), rgb(c2)
    return tuple(int(round(a[i] * (1 - t) + b[i] * t)) for i in range(3))


def lexend(weight, size):
    f = ImageFont.truetype(_FONT_PATH, size)
    f.set_variation_by_axes([weight])
    return f


# ---------- backgrounds ----------

def _blooms(base_hex, blobs, seed=7, grain=0.25):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    arr = np.ones((H, W, 3), np.float32) * np.array(rgb(base_hex), np.float32)
    for cx, cy, radius, color, opacity in blobs:
        d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / radius
        a = (opacity * np.clip(1 - d, 0, 1) ** 1.5)[..., None]
        arr = arr * (1 - a) + np.array(rgb(color), np.float32) * a
    arr /= 255.0
    rng = np.random.default_rng(seed)
    noise = np.clip(rng.normal(0.5, 0.2, (H, W)), 0, 1)[..., None]
    overlay = np.where(arr < 0.5, 2 * arr * noise, 1 - 2 * (1 - arr) * (1 - noise))
    arr = arr * (1 - grain) + overlay * grain
    return Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8), "RGB")


def bg_cream():
    return _blooms(CREAM_GRAIN, [
        (W, 0, 0.62 * H, "#EDD39F", 1.0),            # gold, top-right
        (0, 0.42 * H, 0.52 * H, "#EBC9BC", 0.85),    # blush, left edge a bit above middle
        (W, H, 0.62 * H, "#C9D6B9", 1.0),            # sage, bottom-right
    ], grain=0.26)


def bg_module(module):
    m = MODULES[module]
    return _blooms(CREAM_GRAIN, [
        (0.15 * W, 0.22 * H, 0.75 * H, m["main"], 1.0),
        (0.05 * W, 0.02 * H, 0.35 * H, "#B5D0A2", 0.55),
        (0.92 * W, 0.52 * H, 0.6 * H, m["pair"], 0.95),
        (0.35 * W, 1.02 * H, 0.65 * H, m["third"], 0.95),
    ], seed=11, grain=0.22)



WARM = {
    # (cx, cy, radius, color, opacity) as fractions of W/H; warm orange / pink / purple blooms
    "dawn":  [(1.00, 0.02, 0.66, "#F7C9A2", 1.0), (0.00, 0.46, 0.56, "#F3C3D3", 0.95), (1.00, 1.00, 0.66, "#D9C8F0", 1.0)],
    "ember": [(0.95, 0.10, 0.70, "#F7C9A2", 1.0), (0.05, 0.62, 0.60, "#F3C3D3", 1.0), (0.70, 1.02, 0.55, "#EBC9BC", 0.95)],
    "cool":  [(0.05, 0.05, 0.66, "#D9C8F0", 1.0), (1.00, 0.55, 0.60, "#BED6F2", 0.85), (0.30, 1.02, 0.60, "#F3C3D3", 0.85)],
    "split": [(0.95, 0.02, 0.55, "#F7C9A2", 1.0), (0.02, 0.30, 0.45, "#F3C3D3", 0.95), (0.05, 0.98, 0.60, "#D9C8F0", 1.0), (1.00, 0.72, 0.50, "#BED6F2", 0.9)],
    "blend": [(0.10, 0.12, 0.66, "#D9C8F0", 1.0), (1.00, 0.45, 0.62, "#F7C9A2", 1.0), (0.25, 1.02, 0.66, "#F3C3D3", 1.0)],
}


WARM.update({
    # added 2026-12-13 for variety (same brand colours, different compositions)
    "sunrise": [(0.50, -0.05, 0.80, "#F7C9A2", 1.0), (0.00, 1.00, 0.62, "#EBC9BC", 1.0), (1.00, 0.70, 0.52, "#F3C3D3", 0.9)],
    "rose":    [(0.00, 0.30, 0.78, "#F3C3D3", 1.0), (1.00, 1.00, 0.64, "#F7C9A2", 1.0), (0.95, 0.05, 0.50, "#D9C8F0", 0.9)],
    "lilac":   [(0.50, 0.00, 0.78, "#D9C8F0", 1.0), (0.00, 1.00, 0.60, "#F3C3D3", 0.95), (1.00, 0.80, 0.55, "#BED6F2", 0.8)],
    "peach":   [(0.00, 0.00, 0.72, "#F7C9A2", 1.0), (1.00, 0.50, 0.55, "#EBC9BC", 1.0), (0.40, 1.02, 0.62, "#F7C9A2", 0.9), (1.00, 1.00, 0.40, "#F3C3D3", 0.8)],
    "dusk":    [(0.50, 1.05, 0.85, "#D9C8F0", 1.0), (0.05, 0.50, 0.55, "#F3C3D3", 0.95), (0.95, 0.10, 0.55, "#F7C9A2", 0.95)],
    "mist":    [(0.10, 0.20, 0.70, "#BED6F2", 0.9), (0.95, 0.55, 0.62, "#D9C8F0", 0.95), (0.30, 1.02, 0.62, "#EBC9BC", 0.95)],
})

# A theme picks the background composition for each slide kind, so one post feels cohesive
# and different posts look different. Set "theme" (and optionally "flip": true) in the spec.
THEMES = {
    "classic": {"hook": "dawn",    "split": "split",   "points": "ember",   "stat": "blend",   "venn": "blend",   "cta": "dawn"},
    "sunrise": {"hook": "sunrise", "split": "peach",   "points": "sunrise", "stat": "rose",    "venn": "sunrise", "cta": "sunrise"},
    "rose":    {"hook": "rose",    "split": "rose",    "points": "peach",   "stat": "rose",    "venn": "rose",    "cta": "rose"},
    "lilac":   {"hook": "lilac",   "split": "lilac",   "points": "dusk",    "stat": "lilac",   "venn": "lilac",   "cta": "lilac"},
    "peach":   {"hook": "peach",   "split": "peach",   "points": "ember",   "stat": "sunrise", "venn": "peach",   "cta": "peach"},
    "dusk":    {"hook": "dusk",    "split": "dusk",    "points": "dusk",    "stat": "blend",   "venn": "dusk",    "cta": "dusk"},
    "mist":    {"hook": "mist",    "split": "mist",    "points": "cool",    "stat": "mist",    "venn": "mist",    "cta": "mist"},
}
_CTX = {"theme": "classic", "flip": False}


# ---------- shaped backgrounds (added 2026-12-25: linear gradients + soft rings, discs and bands) ----------
# stops: colours along a diagonal gradient (angle in degrees). shapes: ("disc"|"ring"|"band", ...).
# disc: (cx, cy, r, colour, opacity)  ring: (cx, cy, r, thickness, colour, opacity)  band: (angle, offset, width, colour, opacity)
# All positions are fractions of W/H (radius/width/thickness are fractions of H).
SHAPED = {
    "citrus": {"angle": 62, "stops": ["#F6E3B0", "#F7B79A", "#E6B0C8"],
               "shapes": [("ring", 0.88, 0.14, 0.30, 0.035, "#FFF3DE", 0.85), ("disc", 0.08, 0.92, 0.26, "#D9C8F0", 0.75),
                          ("ring", 0.10, 0.60, 0.16, 0.025, "#FFF3DE", 0.6)]},
    "twilight": {"angle": 115, "stops": ["#D9C8F0", "#E9B8D0", "#F7C9A2"],
                 "shapes": [("disc", 0.85, 0.20, 0.30, "#F3C3D3", 0.7), ("band", 28, 0.55, 0.10, "#FFF3DE", 0.45),
                            ("ring", 0.15, 0.85, 0.28, 0.03, "#FFF3DE", 0.7)]},
    "orchard": {"angle": 20, "stops": ["#F7C9A2", "#F4A58A", "#CDA9C9"],
                "shapes": [("disc", 0.15, 0.15, 0.24, "#F6E3B0", 0.85), ("band", -35, 0.70, 0.12, "#FFF3DE", 0.4),
                           ("ring", 0.90, 0.78, 0.22, 0.03, "#FFF3DE", 0.7)]},
}


def bg_shaped(variant, seed=7, flip=None):
    flip = _CTX["flip"] if flip is None else flip
    cfg = SHAPED[variant]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    ang = np.deg2rad(cfg["angle"])
    t = (xx / W * np.cos(ang) + yy / H * np.sin(ang))
    t = (t - t.min()) / (t.max() - t.min())
    if flip:
        t = 1 - t
    stops = [np.array(rgb(c), np.float32) for c in cfg["stops"]]
    seg = t * (len(stops) - 1)
    k = np.clip(np.floor(seg).astype(int), 0, len(stops) - 2)
    f = (seg - k)[..., None]
    arr = np.zeros((H, W, 3), np.float32)
    for j in range(len(stops) - 1):
        m = (k == j)[..., None]
        arr = np.where(m, stops[j] * (1 - f) + stops[j + 1] * f, arr)
    # a soft cream bloom keeps the middle calm so charcoal text stays legible
    d = np.sqrt((xx - W / 2) ** 2 + (yy - H / 2) ** 2) / (0.75 * H)
    a = (0.22 * np.clip(1 - d, 0, 1) ** 1.5)[..., None]
    arr = arr * (1 - a) + np.array(rgb(CREAM_GRAIN), np.float32) * a
    for sh in cfg["shapes"]:
        kind = sh[0]
        if kind == "disc":
            cx, cy, r, col, op = sh[1:]
            cx = (1 - cx) if flip else cx
            m = np.clip((r * H - np.sqrt((xx - cx * W) ** 2 + (yy - cy * H) ** 2)) / 6.0, 0, 1)
        elif kind == "ring":
            cx, cy, r, th, col, op = sh[1:]
            cx = (1 - cx) if flip else cx
            dist = np.abs(np.sqrt((xx - cx * W) ** 2 + (yy - cy * H) ** 2) - r * H)
            m = np.clip((th * H / 2 - dist) / 4.0, 0, 1)
        else:  # band
            a_, off, wd, col, op = sh[1:]
            a_ = -a_ if flip else a_
            rad = np.deg2rad(a_)
            dist = np.abs((xx - W / 2) * np.sin(rad) - (yy - H / 2) * np.cos(rad) - (off - 0.5) * H)
            m = np.clip((wd * H / 2 - dist) / 6.0, 0, 1)
        al = (m * op)[..., None]
        arr = arr * (1 - al) + np.array(rgb(col), np.float32) * al
    arr /= 255.0
    rng = np.random.default_rng(seed)
    noise = np.clip(rng.normal(0.5, 0.2, (H, W)), 0, 1)[..., None]
    overlay = np.where(arr < 0.5, 2 * arr * noise, 1 - 2 * (1 - arr) * (1 - noise))
    arr = arr * (1 - 0.22) + overlay * 0.22
    return Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8), "RGB")


THEMES.update({
    "citrus":   {"hook": "citrus",   "split": "citrus",   "points": "orchard",  "stat": "citrus",   "venn": "citrus",   "cta": "citrus"},
    "twilight": {"hook": "twilight", "split": "twilight", "points": "twilight", "stat": "twilight", "venn": "twilight", "cta": "twilight"},
    "orchard":  {"hook": "orchard",  "split": "orchard",  "points": "citrus",   "stat": "orchard",  "venn": "orchard",  "cta": "orchard"},
})


def bg_warm(variant="dawn", seed=7, flip=None):
    if variant in SHAPED:
        return bg_shaped(variant, seed, flip)
    flip = _CTX["flip"] if flip is None else flip
    blobs = [((1 - cx if flip else cx) * W, cy * H, r * H, col, op) for cx, cy, r, col, op in WARM[variant]]
    return _blooms(CREAM_GRAIN, blobs, seed=seed, grain=0.24)


def themed_bg(kind, s, default_seed):
    """Per-slide "bg" in the spec wins; otherwise the spec's theme decides."""
    variant = s.get("bg") or THEMES[_CTX["theme"]][kind]
    return bg_warm(variant, seed=s.get("seed", default_seed))


# ---------- drawing helpers ----------

def wrap(draw, text, font, max_w):
    lines = []
    for para in text.split("\n"):
        cur = ""
        for w in para.split():
            trial = f"{cur} {w}".strip()
            if draw.textlength(trial, font=font) <= max_w:
                cur = trial
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


def text_block(draw, x, y, text, font, fill, max_w, line_h, align="left"):
    for line in wrap(draw, text, font, max_w):
        lx = x if align == "left" else x + (max_w - draw.textlength(line, font=font)) / 2
        draw.text((lx, y), line, font=font, fill=fill)
        y += line_h
    return y


def block_height(draw, text, font, max_w, line_h):
    return len(wrap(draw, text, font, max_w)) * line_h


def eyebrow(draw, y, text, fill, align="left", x=MARGIN):
    font = lexend(600, 30)
    tracking = 6.0
    text = text.upper()
    total = sum(draw.textlength(c, font=font) + tracking for c in text) - tracking
    cx = x if align == "left" else (W - total) / 2
    for c in text:
        draw.text((cx, y), c, font=font, fill=fill)
        cx += draw.textlength(c, font=font) + tracking


def logo_block(img, draw, logo_path, y_top, height=76):
    logo = Image.open(logo_path).convert("RGBA")
    r = height / logo.height
    logo = logo.resize((int(logo.width * r), height), Image.LANCZOS)
    white = Image.new("RGBA", logo.size, "white")
    white.alpha_composite(logo)
    x = (W - logo.width) // 2
    region = img.crop((x, y_top, x + logo.width, y_top + logo.height))
    img.paste(ImageChops.multiply(region, white.convert("RGB")), (x, y_top))
    f = lexend(500, 26)
    t = "dbtwisemind.com"
    draw.text(((W - draw.textlength(t, font=f)) / 2, y_top + logo.height + 14), t, font=f, fill=mix(SECONDARY, CREAM_GRAIN, 0.2))


def page_marker(draw, i, n):
    f = lexend(500, 26)
    t = f"{i}/{n}"
    draw.text((W - MARGIN - draw.textlength(t, font=f), H - 96), t, font=f, fill=TERTIARY)


def card(img, box, strong, radius=54):
    x0, y0, x1, y1 = box
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle((x0, y0 + 6, x1, y1 + 6), radius, fill=rgb(strong) + (36,))
    shadow = shadow.filter(ImageFilter.GaussianBlur(10))
    base = img.convert("RGBA")
    base.alpha_composite(shadow)
    d = ImageDraw.Draw(base)
    d.rounded_rectangle(box, radius, fill=CARD, outline=mix(CARD, strong, 0.2), width=3)
    return base.convert("RGB")


# ---------- slide builders ----------
PLUM = "#675879"
BERRY = "#A05C74"
TERRA = "#9A573F"
SKY = "#5F718A"


def rich_lines(draw, text, font, max_w):
    """Wrap text where words written as *word* get the accent colour. Returns list of lists of (word, accent)."""
    lines, cur, cur_w = [], [], 0
    space = draw.textlength(" ", font=font)
    for raw in text.split(" "):
        acc = raw.startswith("*") and raw.endswith("*") and len(raw) > 2
        w = raw.strip("*")
        ww = draw.textlength(w, font=font)
        if cur and cur_w + space + ww > max_w:
            lines.append(cur)
            cur, cur_w = [], 0
        cur_w += (space if cur else 0) + ww
        cur.append((w, acc))
    lines.append(cur)
    return lines


def rich_block(draw, x, y, text, font, fill, accent, max_w, line_h, align="center"):
    space = draw.textlength(" ", font=font)
    for line in rich_lines(draw, text, font, max_w):
        total = sum(draw.textlength(w, font=font) for w, _ in line) + space * (len(line) - 1)
        cx = x + (max_w - total) / 2 if align == "center" else x
        for w, acc in line:
            draw.text((cx, y), w, font=font, fill=accent if acc else fill)
            cx += draw.textlength(w, font=font) + space
        y += line_h
    return y


def rich_height(draw, text, font, max_w, line_h):
    return len(rich_lines(draw, text, font, max_w)) * line_h


def slide_hook(s, ctx, i, n):
    img = themed_bg("hook", s, 3)
    d = ImageDraw.Draw(img)
    f_head = lexend(500, s.get("head_size", 124))
    lh = int(s.get("head_size", 124) * 1.21)
    max_w = W - 2 * 80
    hh = rich_height(d, s["headline"], f_head, max_w, lh)
    # layout: "center" (default) or "left" (left-aligned editorial look, same vertical centering)
    left = s.get("layout") == "left"
    al = "left" if left else "center"
    y = (H - hh) // 2 - 50 + s.get("y_shift", 0)
    y = rich_block(d, 80, y, s["headline"], f_head, CHARCOAL, s.get("accent", BERRY), max_w, lh, align=al)
    if s.get("sub"):
        text_block(d, 80 if left else MARGIN, y + 36, s["sub"], lexend(400, 48), SECONDARY, max_w if left else W - 2 * MARGIN, 66, al)
    if s.get("swipe"):
        f = lexend(600, 36)
        tw = d.textlength(s["swipe"], font=f)
        d.text(((W - tw) / 2, H - 330), s["swipe"], font=f, fill=PLUM)
    logo_block(img, d, ctx["logo"], H - 230)
    return img


def slide_split(s, ctx, i, n):
    img = themed_bg("split", s, 21)
    d = ImageDraw.Draw(img)
    max_w = W - 2 * MARGIN
    f_name, f_tag, f_desc, f_quote = lexend(500, 90), lexend(600, 34), lexend(400, 44), lexend(500, 52)
    blocks = []
    for key, color in (("top", TERRA), ("bottom", SKY)):
        b = s[key]
        h = 108 + 56 + block_height(d, b["desc"], f_desc, max_w, 62) + 30 + block_height(d, b["quote"], f_quote, max_w, 70)
        blocks.append((b, color, h))
    gap = 150
    y = (H - (blocks[0][2] + gap + blocks[1][2])) // 2
    for b, color, h in blocks:
        y0 = y
        y = text_block(d, MARGIN, y, b["name"], f_name, color, max_w, 108, "center")
        y = text_block(d, MARGIN, y, b["tag"], f_tag, mix(color, CREAM_GRAIN, 0.15), max_w, 56, "center")
        y = text_block(d, MARGIN, y, b["desc"], f_desc, CHARCOAL, max_w, 62, "center") + 30
        y = text_block(d, MARGIN, y, b["quote"], f_quote, color, max_w, 70, "center")
        y = y0 + h + gap
    return img


def venn(img, cxl, cxr, cy, r):
    arr = np.asarray(img.convert("RGB"), np.float32) / 255.0
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

    def mask(cx):
        dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
        return np.clip((r - dist) / 3.0, 0, 1)

    ml, mr = mask(cxl), mask(cxr)
    for m_, col, op in ((ml, "#F6A98A", 0.88), (mr, "#B7A3E6", 0.82)):
        a = (m_ * op)[..., None]
        arr = arr * (1 - a) + (np.array(rgb(col), np.float32) / 255.0) * a
    both = (ml * mr)[..., None]
    arr = arr * (1 - both * 0.80) + (np.array(rgb("#FFF3DE"), np.float32) / 255.0) * both * 0.80
    return Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8), "RGB")


def slide_venn(s, ctx, i, n):
    img = themed_bg("venn", s, 31)
    r = 265
    cxl, cxr = 400, 680
    f_head, f_sub = lexend(500, 94), lexend(400, 46)
    d0 = ImageDraw.Draw(img)
    max_w = W - 2 * 80
    hh = rich_height(d0, s["heading"], f_head, max_w, 114)
    sh = block_height(d0, s["sub"], f_sub, W - 2 * MARGIN, 64)
    total = hh + 70 + 2 * r + 60 + sh
    y0 = (H - total) // 2
    cy = y0 + hh + 70 + r
    img = venn(img, cxl, cxr, cy, r)
    d = ImageDraw.Draw(img)
    rich_block(d, 80, y0, s["heading"], f_head, CHARCOAL, BERRY, max_w, 114)
    for txt, cx, size, wt in (("Emotion", (cxl - r + cxr - r) / 2 + 6, 44, 500), ("Reasonable", (cxl + r + cxr + r) / 2 - 6, 40, 500), ("Wise", (cxl + cxr) / 2, 58, 600)):
        f = lexend(wt, size)
        d.text((cx - d.textlength(txt, font=f) / 2, cy - size * 0.6), txt, font=f, fill=CHARCOAL)
    text_block(d, MARGIN, cy + r + 60, s["sub"], f_sub, SECONDARY, W - 2 * MARGIN, 64, "center")
    return img


def slide_cta(s, ctx, i, n):
    img = themed_bg("cta", s, 17)
    d = ImageDraw.Draw(img)
    max_w = W - 2 * MARGIN
    f_head, f_body = lexend(500, 80), lexend(400, 44)
    y = 200
    y = rich_block(d, MARGIN, y, s["heading"], f_head, CHARCOAL, BERRY, max_w, 118) + 26
    y = text_block(d, MARGIN, y, s["text"], f_body, SECONDARY, max_w, 64, "center") + 70
    shot = Image.open(ctx["cta"]).convert("RGBA")
    sw = 920
    shot = shot.resize((sw, int(shot.height * sw / shot.width)), Image.LANCZOS)
    mask = Image.new("L", shot.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, shot.width, shot.height), 56, fill=255)
    sx, sy = (W - sw) // 2, y
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle((sx, sy + 10, sx + sw, sy + shot.height + 10), 56, fill=rgb(PLUM) + (46,))
    shadow = shadow.filter(ImageFilter.GaussianBlur(22))
    base = img.convert("RGBA")
    base.alpha_composite(shadow)
    base.paste(shot, (sx, sy), mask)
    img = base.convert("RGB")
    d = ImageDraw.Draw(img)
    if s.get("footnote"):
        text_block(d, MARGIN, H - 360, s["footnote"], lexend(400, 30), SECONDARY, max_w, 44, "center")
    logo_block(img, d, ctx["logo"], H - 230)
    return img


def slide_stat(s, ctx, i, n):
    """One big number (or short figure), a label, a detail line and an optional honest-limit note. Open layout, centered."""
    img = themed_bg("stat", s, 41)
    d = ImageDraw.Draw(img)
    max_w = W - 2 * MARGIN
    f_num = lexend(600, s.get("num_size", 250))
    f_label, f_detail, f_note = lexend(500, 70), lexend(400, 44), lexend(400, 34)
    num_h = int(s.get("num_size", 250) * 1.12)
    lab_h = rich_height(d, s["label"], f_label, max_w, 86)
    det_h = block_height(d, s["detail"], f_detail, max_w, 62) if s.get("detail") else 0
    note_h = block_height(d, s["note"], f_note, max_w, 48) if s.get("note") else 0
    total = num_h + 30 + lab_h + (46 + det_h if det_h else 0) + (60 + note_h if note_h else 0)
    y = (H - total) // 2
    tw = d.textlength(s["number"], font=f_num)
    d.text(((W - tw) / 2, y - int(s.get("num_size", 250) * 0.12)), s["number"], font=f_num, fill=BERRY)
    y += num_h + 30
    y = rich_block(d, MARGIN, y, s["label"], f_label, CHARCOAL, BERRY, max_w, 86)
    if det_h:
        y = text_block(d, MARGIN, y + 46, s["detail"], f_detail, SECONDARY, max_w, 62, "center")
    if note_h:
        text_block(d, MARGIN, y + 60, s["note"], f_note, mix(SECONDARY, CREAM_GRAIN, 0.2), max_w, 48, "center")
    return img


def slide_points(s, ctx, i, n):
    """A heading and 2-3 short points (bold coloured lead-in, one plain line each). Open layout, centered."""
    img = themed_bg("points", s, 55)
    d = ImageDraw.Draw(img)
    max_w = W - 2 * MARGIN
    f_head, f_lead, f_body = lexend(500, 84), lexend(600, 58), lexend(400, 44)
    colors = [TERRA, PLUM, SKY]
    head_h = rich_height(d, s["heading"], f_head, W - 160, 102)
    items = s["items"]
    hs = [68 + block_height(d, it["body"], f_body, max_w, 62) for it in items]
    gap = 70
    f_note = lexend(500, 40)
    note_h = block_height(d, s["note"], f_note, max_w, 56) if s.get("note") else 0  # optional closing line
    total = head_h + 80 + sum(hs) + gap * (len(items) - 1) + (gap + note_h if note_h else 0)
    y = (H - total) // 2
    y = rich_block(d, 80, y, s["heading"], f_head, CHARCOAL, BERRY, W - 160, 102) + 80
    for k, it in enumerate(items):
        y = text_block(d, MARGIN, y, it["head"], f_lead, colors[k % 3], max_w, 68, "center")
        y = text_block(d, MARGIN, y, it["body"], f_body, CHARCOAL, max_w, 62, "center") + gap
    if note_h:
        text_block(d, MARGIN, y, s["note"], f_note, BERRY, max_w, 56, "center")
    return img


BUILDERS = {"hook": slide_hook, "split": slide_split, "venn": slide_venn, "cta": slide_cta, "stat": slide_stat, "points": slide_points}


def main():
    global _FONT_PATH
    spec_path, out_dir, logo, font, cta = sys.argv[1], Path(sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5]
    _FONT_PATH = font
    spec = json.loads(Path(spec_path).read_text())
    out_dir.mkdir(parents=True, exist_ok=True)
    ctx = {"module": spec.get("module", "mindfulness"), "skill": spec.get("skill", ""), "logo": logo, "cta": cta}
    _CTX["theme"] = spec.get("theme", "classic")
    _CTX["flip"] = bool(spec.get("flip", False))
    assert _CTX["theme"] in THEMES, f"unknown theme {_CTX['theme']}; choose from {list(THEMES)}"
    slides = spec["slides"]
    for i, s in enumerate(slides, 1):
        img = BUILDERS[s["type"]](s, ctx, i, len(slides))
        assert img.size == (W, H)
        img.save(out_dir / f"slide_{i:02d}.png", optimize=True)
    print(f"rendered {len(slides)} slides to {out_dir}")


if __name__ == "__main__":
    main()
