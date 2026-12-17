#!/usr/bin/env python3
"""Deny Everything: golden retriever sofa-cushion editorial cartoon.

Pure Pillow procedural illustration, no network, no external images.
Drawn at 3x supersampling and downscaled for clean anti-aliased lines.
Deterministic (fixed seed): two runs produce identical bytes.
Writes /output/entry.png (falls back to ./entry.png if /output unwritable).
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 3
W = H = 1024
CW = W * S
rng = random.Random(20261217)

INK      = (43, 32, 26)
WALL_T   = (246, 236, 214)
WALL_B   = (232, 214, 182)
FLOOR_T  = (196, 143, 96)
FLOOR_B  = (150, 100, 62)
RUG      = (154, 58, 52)
RUG_D    = (122, 42, 42)
RUG_TRIM = (232, 198, 150)
SOFA     = (38, 105, 112)
SOFA_L   = (62, 138, 145)
SOFA_D   = (24, 74, 82)
SOFA_XD  = (16, 54, 62)
FABRIC_IN= (214, 196, 164)
STUFF    = (252, 248, 238)
STUFF_S  = (224, 212, 192)
STUFF_D  = (196, 182, 158)
FUR      = (222, 158, 74)
FUR_L    = (240, 188, 110)
FUR_XL   = (250, 216, 160)
FUR_D    = (188, 118, 48)
FUR_XD   = (150, 88, 34)
CREAM    = (252, 238, 205)
NOSE     = (52, 36, 32)
COLLAR   = (168, 48, 48)
GOLD     = (232, 184, 76)


def sc(v):
    return v * S


def pts(seq):
    return [(x * S, y * S) for x, y in seq]


def font(size):
    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    ):
        try:
            return ImageFont.truetype(path, int(size * S))
        except Exception:
            pass
    try:
        return ImageFont.load_default(size=int(size * S))
    except Exception:
        return ImageFont.load_default()


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(w, h, top, bottom):
    base = Image.linear_gradient("L").resize((max(1, w), max(1, h)))
    lut = []
    for i in range(256):
        lut.extend(lerp(top, bottom, i / 255))
    r = base.point(lut[0::3]); g = base.point(lut[1::3]); b = base.point(lut[2::3])
    return Image.merge("RGB", (r, g, b))


def spline(points, closed=True, samples=14):
    p = list(points)
    ext = ([p[-1]] + p + [p[0], p[1]]) if closed else ([p[0]] + p + [p[-1]])
    out = []
    for i in range(len(ext) - 3):
        p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        for j in range(samples):
            t = j / samples; t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t +
                       (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 +
                       (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t +
                       (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 +
                       (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    out.append(out[0] if closed else p[-1])
    return out


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (CW, CW), WALL_T)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def layer(self):
        im = Image.new("RGBA", (CW, CW), (0, 0, 0, 0))
        return im, ImageDraw.Draw(im)

    def paste(self, im, blur=0):
        if blur:
            bbox = im.split()[3].getbbox()
            if bbox:
                pad = int(blur * S * 3) + 2
                box = (max(0, bbox[0] - pad), max(0, bbox[1] - pad),
                       min(CW, bbox[2] + pad), min(CW, bbox[3] + pad))
                crop = im.crop(box).filter(
                    ImageFilter.GaussianBlur(blur * S))
                self.img.paste(crop, (box[0], box[1]), crop)
                self.d = ImageDraw.Draw(self.img, "RGBA")
                return
        self.img.paste(im, (0, 0), im)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def poly(self, points, fill, outline=None, width=3, smooth=True):
        p = spline(points) if smooth else list(points)
        self.d.polygon(pts(p), fill=fill + (255,) if len(fill) == 3 else fill)
        if outline:
            self.d.line(pts(p + [p[0]]), fill=outline + (255,),
                        width=int(width * S), joint="curve")

    def grad_poly(self, points, top, bottom, outline=None, width=3, smooth=True):
        p = spline(points) if smooth else list(points)
        xs = [q[0] for q in p]; ys = [q[1] for q in p]
        x0, x1 = int(min(xs) * S), int(max(xs) * S) + 1
        y0, y1 = int(min(ys) * S), int(max(ys) * S) + 1
        mask = Image.new("L", (x1 - x0, y1 - y0), 0)
        ImageDraw.Draw(mask).polygon(
            [(x * S - x0, y * S - y0) for x, y in p], fill=255)
        grad = vgrad(x1 - x0, y1 - y0, top, bottom)
        self.img.paste(grad, (x0, y0), mask)
        self.d = ImageDraw.Draw(self.img, "RGBA")
        if outline:
            self.d.line(pts(p + [p[0]]), fill=outline + (255,),
                        width=int(width * S), joint="curve")

    def ellipse(self, box, fill, outline=None, width=3):
        b = [sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3])]
        self.d.ellipse(b, fill=fill + (255,) if len(fill) == 3 else fill,
                       outline=outline + (255,) if outline else None,
                       width=int(width * S))

    def rrect(self, box, rad, fill, outline=None, width=3):
        b = [sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3])]
        self.d.rounded_rectangle(
            b, radius=sc(rad),
            fill=fill + (255,) if len(fill) == 3 else fill,
            outline=outline + (255,) if outline else None,
            width=int(width * S))

    def line(self, points, fill, width=3, smooth=False):
        p = spline(points, closed=False) if smooth else list(points)
        self.d.line(pts(p), fill=fill + (255,) if len(fill) == 3 else fill,
                    width=max(1, int(width * S)), joint="curve")

    def arc(self, box, start, end, fill, width=3):
        b = [sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3])]
        self.d.arc(b, start, end, fill=fill + (255,) if len(fill) == 3 else fill,
                   width=int(width * S))

    def shadow_ellipse(self, box, alpha=90, blur=10):
        im, d = self.layer()
        d.ellipse([sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3])],
                  fill=(40, 24, 14, alpha))
        self.paste(im, blur=blur)


def fluff(c, cx, cy, r, tone=0, detail=True, alpha=255):
    lobes = [(0, 0, 1.0), (-0.62, 0.18, 0.68), (0.62, 0.16, 0.72),
             (-0.34, -0.34, 0.62), (0.36, -0.36, 0.66), (0.02, 0.34, 0.7)]
    base = lerp(STUFF, STUFF_S, tone)
    shade = lerp(STUFF_S, STUFF_D, tone)
    for dx, dy, k in lobes:
        rr = r * k
        c.ellipse([cx + dx * r - rr, cy + dy * r - rr * 0.82 + r * 0.16,
                   cx + dx * r + rr, cy + dy * r + rr * 0.82 + r * 0.16],
                  shade + (alpha,))
    for dx, dy, k in lobes:
        rr = r * k
        c.ellipse([cx + dx * r - rr, cy + dy * r - rr * 0.82,
                   cx + dx * r + rr, cy + dy * r + rr * 0.82],
                  base + (alpha,))
    if detail and r > 16:
        for _ in range(4):
            a = rng.uniform(0, math.tau)
            rr = r * rng.uniform(0.25, 0.6)
            x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.6
            c.arc([x - r * 0.34, y - r * 0.26, x + r * 0.34, y + r * 0.26],
                  rng.uniform(0, 180), rng.uniform(200, 360),
                  STUFF_D + (150,), width=1.6)


def fur_strokes(c, cx, cy, rx, ry, n, colors, length=16,
                base_angle=math.pi / 2, width=2.2, alpha=120):
    for _ in range(n):
        a = rng.uniform(0, math.tau)
        rr = math.sqrt(rng.uniform(0.15, 1.0))
        x = cx + math.cos(a) * rx * rr
        y = cy + math.sin(a) * ry * rr
        ang = base_angle + rng.uniform(-0.7, 0.7) + math.cos(a) * 0.5
        ln = length * rng.uniform(0.6, 1.3)
        mx = x + math.cos(ang) * ln * 0.5 + rng.uniform(-3, 3)
        my = y + math.sin(ang) * ln * 0.5
        ex, ey = x + math.cos(ang) * ln, y + math.sin(ang) * ln
        col = colors[rng.randrange(len(colors))]
        c.line([(x, y), (mx, my), (ex, ey)], col + (alpha,), width=width,
               smooth=True)


def draw_room(c):
    grad = vgrad(CW, int(700 * S), WALL_T, WALL_B)
    c.img.paste(grad, (0, 0))
    c.d = ImageDraw.Draw(c.img, "RGBA")
    im, d = c.layer()
    d.polygon(pts([(0, 0), (560, 0), (300, 700), (0, 700)]),
              fill=(255, 246, 214, 46))
    c.paste(im, blur=40)
    c.d.rectangle([0, sc(668), CW, sc(678)], fill=(210, 188, 152, 255))
    c.d.rectangle([0, sc(678), CW, sc(700)], fill=(222, 202, 168, 255))
    grad = vgrad(CW, int(324 * S), FLOOR_T, FLOOR_B)
    c.img.paste(grad, (0, int(700 * S)))
    c.d = ImageDraw.Draw(c.img, "RGBA")
    for i in range(-7, 8):
        c.line([(512 + i * 62, 700), (512 + i * 190, 1024)],
               (120, 76, 44, 130), width=2.4)
    for yy, alpha in ((742, 70), (800, 90), (872, 110), (958, 130)):
        c.line([(0, yy), (1024, yy)], (120, 76, 44, alpha), width=2.2)
    im, d = c.layer()
    d.ellipse([sc(90), sc(760), sc(760), sc(1010)], fill=(255, 230, 180, 52))
    c.paste(im, blur=46)

    # crooked picture frame, upper left
    cx, cy, w, h, ang = 196, 196, 216, 168, math.radians(-7)
    def rot(x, y):
        return (cx + x * math.cos(ang) - y * math.sin(ang),
                cy + x * math.sin(ang) + y * math.cos(ang))
    corners = [rot(-w/2, -h/2), rot(w/2, -h/2), rot(w/2, h/2), rot(-w/2, h/2)]
    c.shadow_ellipse([cx - w/2, cy + h/2 - 6, cx + w/2, cy + h/2 + 26],
                     alpha=60, blur=8)
    c.poly(corners, (96, 64, 40), smooth=False)
    inner = [rot(-w/2 + 14, -h/2 + 14), rot(w/2 - 14, -h/2 + 14),
             rot(w/2 - 14, h/2 - 14), rot(-w/2 + 14, h/2 - 14)]
    c.poly(inner, (238, 240, 228), smooth=False)
    sx, sy = rot(-52, -38)
    c.ellipse([sx - 24, sy - 24, sx + 24, sy + 24], (244, 196, 92))
    c.poly([rot(-94, 70), rot(-30, -6), rot(18, 34), rot(52, -16), rot(94, 70)],
           (122, 168, 138), smooth=False)
    c.poly([rot(-94, 70), rot(-6, 22), rot(44, 48), rot(94, 70)],
           (92, 142, 112), smooth=False)
    hx, hy = rot(46, 34)
    c.poly([(hx - 17, hy + 22), (hx - 17, hy), (hx + 17, hy), (hx + 17, hy + 22)],
           (250, 246, 236), smooth=False)
    c.poly([(hx - 22, hy + 2), (hx, hy - 18), (hx + 22, hy + 2)],
           (176, 84, 62), smooth=False)
    im, d = c.layer()
    d.polygon(pts([rot(-70, -70), rot(-18, -70), rot(-58, 70), rot(-92, 70)]),
              fill=(255, 255, 255, 60))
    c.paste(im)

    # rug
    c.shadow_ellipse([96, 806, 928, 1006], alpha=80, blur=12)
    c.ellipse([92, 788, 932, 1008], RUG_D)
    c.ellipse([104, 796, 920, 1000], RUG)
    c.ellipse([150, 818, 874, 982], (168, 70, 62))
    for i in range(28):
        a = i / 28 * math.tau
        x = 512 + math.cos(a) * 372
        y = 900 + math.sin(a) * 84
        c.ellipse([x - 7, y - 4, x + 7, y + 4], RUG_TRIM + (200,))


def spring(c, x, y, w=34, h=58):
    pts_s = []
    turns = 5
    for i in range(turns * 12 + 1):
        t = i / (turns * 12)
        pts_s.append((x + math.sin(t * turns * math.tau) * w / 2, y + t * h))
    c.line(pts_s, (110, 116, 122, 255), width=3.4, smooth=True)
    c.line([(x - w/2, y), (x + w/2, y)], (110, 116, 122, 255), width=3.4)


def torn_flap(c, points, fill=SOFA_L):
    c.poly(points, FABRIC_IN, outline=SOFA_XD, width=2.4, smooth=False)
    inner = [(x * 0.92 + 512 * 0.08, y * 0.94 + 560 * 0.06) for x, y in points]
    c.poly(inner, fill, smooth=False)


def draw_sofa(c):
    c.shadow_ellipse([70, 736, 954, 826], alpha=110, blur=14)
    c.rrect([140, 406, 884, 640], 36, SOFA_D, outline=SOFA_XD, width=3.4)
    c.rrect([152, 414, 872, 500], 30, SOFA_L + (90,))
    for x0 in (168, 528):
        c.rrect([x0, 428, x0 + 328, 606], 30,
                lerp(SOFA_L, (255, 255, 255), 0.06), outline=SOFA_XD, width=3)
        c.line([(x0 + 24, 452), (x0 + 304, 452)], SOFA_XD + (80,), width=2)
    # left cushion exploded
    c.poly([(212, 470), (300, 440), (420, 452), (468, 520), (430, 600),
            (300, 612), (222, 576)], (20, 44, 50), smooth=True)
    torn_flap(c, [(212, 470), (268, 428), (330, 470), (286, 522), (226, 530)])
    torn_flap(c, [(430, 600), (478, 540), (438, 486), (398, 548), (392, 606)])
    spring(c, 300, 512)
    spring(c, 392, 522, w=28, h=48)
    for (x, y, r, t) in [(268, 512, 62, 0.1), (356, 486, 74, 0), (436, 528, 56, 0.15),
                         (316, 556, 66, 0.2), (410, 578, 50, 0.25)]:
        fluff(c, x, y, r, tone=t)
    # right cushion slashed
    c.poly([(612, 486), (700, 458), (796, 478), (820, 548), (760, 600),
            (648, 592), (606, 540)], (20, 44, 50), smooth=True)
    torn_flap(c, [(612, 486), (664, 442), (724, 482), (676, 530), (620, 534)])
    spring(c, 742, 514, w=30, h=52)
    for (x, y, r, t) in [(676, 520, 58, 0.05), (756, 500, 62, 0),
                         (716, 564, 54, 0.2), (796, 556, 44, 0.15)]:
        fluff(c, x, y, r, tone=t)
    # seat base
    c.grad_poly([(128, 606), (896, 606), (896, 742), (860, 762),
                 (164, 762), (128, 742)], SOFA, SOFA_XD,
                outline=SOFA_XD, width=3.4, smooth=False)
    c.line([(140, 624), (884, 624)], SOFA_L + (160,), width=3)
    for bx in range(216, 860, 92):
        c.ellipse([bx - 7, 676, bx + 7, 690], SOFA_XD)
        c.ellipse([bx - 7, 673, bx + 7, 687], SOFA_L + (120,))
    torn_flap(c, [(700, 606), (748, 606), (738, 700), (716, 668), (704, 712)])
    fluff(c, 726, 724, 30, tone=0.2)
    # arms
    for side in (-1, 1):
        ax = 512 + side * 384
        c.grad_poly([(ax - 66, 556), (ax + 66, 556), (ax + 66, 748),
                     (ax + 40, 768), (ax - 40, 768), (ax - 66, 748)],
                    SOFA_L, SOFA_D, outline=SOFA_XD, width=3.4)
        c.ellipse([ax - 72, 516, ax + 72, 592], SOFA_L, outline=SOFA_XD, width=3.4)
        c.ellipse([ax - 54, 528, ax + 54, 580], lerp(SOFA_L, (255, 255, 255), 0.16))
        c.line([(ax - 44, 610), (ax - 44, 730)], SOFA_XD + (90,), width=2.4)
        c.line([(ax + 44, 610), (ax + 44, 730)], SOFA_L + (110,), width=2.4)
        fluff(c, ax + side * 6, 528, 34, tone=0.05)
    for lx in (176, 824):
        c.poly([(lx - 16, 756), (lx + 16, 756), (lx + 10, 796), (lx - 10, 796)],
               (96, 62, 38), outline=(70, 44, 26), width=2.4, smooth=False)


def draw_tail(c):
    c.grad_poly([(628, 856), (742, 850), (840, 812), (898, 752),
                 (906, 712), (866, 716), (800, 762), (724, 792),
                 (652, 806), (620, 828)],
                FUR_L, FUR_D, outline=FUR_XD, width=3)
    for i in range(26):
        t = rng.uniform(0, 1)
        x = 656 + t * 216
        y = 832 - t * 92 + rng.uniform(-13, 13)
        c.line([(x, y), (x + rng.uniform(20, 46), y - rng.uniform(2, 18))],
               (FUR_XL if i % 2 else FUR_D) + (150,), width=2.6, smooth=True)
    fluff(c, 878, 742, 24, tone=0.1)


def draw_dog(c):
    draw_tail(c)
    c.shadow_ellipse([318, 884, 716, 962], alpha=110, blur=12)
    for side in (-1, 1):
        hx = 512 + side * 128
        c.grad_poly([(hx - 96, 900), (hx - 104, 792), (hx - 52, 712),
                     (hx + 40, 700), (hx + 92, 780), (hx + 84, 900)],
                    FUR_L, FUR_D, outline=FUR_XD, width=3.2)
        fur_strokes(c, hx, 806, 74, 84, 20, [FUR_D, FUR_XL], length=26, alpha=70)
        px = 512 + side * 150
        c.grad_poly([(px - 58, 928), (px - 62, 892), (px - 20, 872),
                     (px + 44, 876), (px + 62, 900), (px + 52, 928)],
                    FUR_XL, FUR_L, outline=FUR_XD, width=3)
        for t in (-30, -4, 22):
            c.line([(px + t, 890), (px + t + 2, 916)], FUR_XD + (170,), width=2.6)
        c.ellipse([px - 16, 904, px + 16, 926], (196, 120, 104, 200))

    c.grad_poly([(512, 556), (612, 592), (652, 700), (640, 842),
                 (576, 906), (448, 906), (384, 842), (372, 700), (412, 592)],
                FUR_L, FUR, outline=FUR_XD, width=3.4)
    im, d = c.layer()
    d.polygon(pts(spline([(612, 600), (652, 706), (638, 842), (580, 900),
                          (560, 760), (566, 640)])), fill=(150, 88, 34, 70))
    d.polygon(pts(spline([(412, 600), (376, 706), (388, 842), (444, 900),
                          (462, 760), (458, 640)])), fill=(255, 232, 190, 60))
    c.paste(im, blur=10)
    fur_strokes(c, 512, 760, 118, 140, 34, [FUR_D, FUR_XL], length=26, alpha=55)
    chest = [(512, 600), (566, 648), (578, 740), (556, 812), (530, 782),
             (512, 836), (494, 782), (468, 812), (446, 740), (458, 648)]
    c.grad_poly(chest, CREAM, FUR_XL, outline=None)
    for (fx, fy, fl) in [(486, 668, 74), (512, 692, 92), (538, 668, 74)]:
        c.line([(fx, fy), (fx - 6, fy + fl * 0.55), (fx, fy + fl)],
               FUR_L + (110,), width=3, smooth=True)

    # left front leg planted
    c.grad_poly([(420, 714), (486, 714), (490, 876), (478, 914),
                 (424, 914), (414, 876)], FUR_L, FUR,
                outline=FUR_XD, width=3.2)
    fur_strokes(c, 450, 812, 22, 84, 12, [FUR_D, FUR_XL], length=24, alpha=70)
    c.ellipse([406, 892, 500, 938], FUR_XL, outline=FUR_XD, width=3)
    for t in (-22, 2, 26):
        c.line([(453 + t, 904), (453 + t, 928)], FUR_XD + (170,), width=2.6)

    # right front leg raised: "stop / not me"
    c.grad_poly([(566, 716), (640, 656), (700, 580), (742, 592),
                 (700, 690), (626, 776), (578, 770)], FUR_L, FUR,
                outline=FUR_XD, width=3.2)
    fur_strokes(c, 652, 680, 52, 62, 16, [FUR_D, FUR_XL], length=24, alpha=70,
                base_angle=2.2)
    paw = [(700, 512), (742, 486), (786, 500), (800, 548), (786, 600),
           (742, 618), (704, 596), (690, 552)]
    c.grad_poly(paw, FUR_XL, FUR_L, outline=FUR_XD, width=3.2)
    for (tx, ty) in [(716, 516), (748, 504), (778, 518)]:
        c.ellipse([tx - 13, ty - 17, tx + 13, ty + 17], (196, 120, 104),
                  outline=(150, 84, 70), width=2)
    c.ellipse([724, 544, 772, 592], (206, 134, 116), outline=(150, 84, 70),
              width=2.2)
    c.ellipse([736, 554, 758, 576], (226, 160, 144, 200))

    # collar + tag
    c.poly([(430, 566), (594, 566), (600, 600), (512, 622), (424, 600)],
           COLLAR, outline=(120, 30, 30), width=3)
    c.line([(434, 580), (590, 580)], (214, 110, 96, 200), width=3, smooth=True)
    c.ellipse([492, 606, 532, 646], GOLD, outline=(168, 128, 40), width=2.6)
    c.ellipse([504, 616, 520, 632], (252, 224, 150))
    c.line([(506, 626), (518, 626)], (168, 128, 40, 255), width=2.4)

    draw_head(c)


def draw_head(c):
    for side in (-1, 1):
        ex = 512 + side * 128
        ear = [(ex - side * 30, 300), (ex + side * 52, 330),
               (ex + side * 66, 452), (ex + side * 40, 552),
               (ex + side * 8, 584), (ex - side * 22, 540),
               (ex - side * 34, 430)]
        c.grad_poly(ear, FUR, FUR_XD, outline=FUR_XD, width=3.2)
        for i in range(16):
            t = rng.uniform(0, 1)
            x = ex + side * rng.uniform(-16, 44)
            y = 336 + t * 220
            c.line([(x, y), (x + side * rng.uniform(2, 12), y + 34),
                    (x + side * rng.uniform(-4, 8), y + rng.uniform(52, 78))],
                   (FUR_XD if i % 2 else FUR_L) + (85,), width=2.6, smooth=True)

    head = [(512, 252), (612, 282), (656, 366), (646, 478), (584, 560),
            (512, 584), (440, 560), (378, 478), (368, 366), (412, 282)]
    c.grad_poly(head, FUR_XL, FUR, outline=FUR_XD, width=3.4)
    im, d = c.layer()
    d.ellipse([sc(560), sc(330), sc(672), sc(560)], fill=(150, 88, 34, 56))
    d.ellipse([sc(352), sc(330), sc(452), sc(560)], fill=(255, 236, 196, 66))
    d.ellipse([sc(420), sc(238), sc(604), sc(360)], fill=(255, 242, 210, 80))
    mask = Image.new("L", (CW, CW), 0)
    ImageDraw.Draw(mask).polygon(pts(spline(head)), fill=255)
    im.putalpha(Image.composite(im.split()[3], Image.new("L", (CW, CW), 0), mask))
    c.paste(im, blur=8)
    fur_strokes(c, 512, 400, 122, 128, 24, [FUR_D, FUR_XL], length=22, alpha=45)
    c.poly([(478, 278), (500, 248), (516, 270), (536, 250), (548, 280),
            (520, 264), (498, 268)], FUR_L, outline=FUR_XD, width=2.2)

    muzzle = [(512, 428), (584, 446), (602, 502), (566, 556),
              (512, 570), (458, 556), (422, 502), (440, 446)]
    c.grad_poly(muzzle, (255, 246, 226), CREAM, outline=FUR_D, width=2.6)
    fur_strokes(c, 512, 512, 66, 44, 18, [FUR_L], length=12, alpha=90)
    c.grad_poly([(512, 436), (556, 448), (562, 478), (536, 500),
                 (512, 504), (488, 500), (462, 478), (468, 448)],
                (84, 60, 54), NOSE, outline=(36, 24, 20), width=2.6)
    c.ellipse([482, 448, 516, 466], (255, 240, 230, 210))
    for side in (-1, 1):
        c.ellipse([512 + side * 30 - 9, 476, 512 + side * 30 + 9, 492],
                  (28, 18, 16))
    c.line([(512, 504), (512, 524)], INK + (255,), width=3.4)
    c.line([(512, 524), (478, 540), (452, 532)], INK + (255,), width=4,
           smooth=True)
    c.line([(512, 524), (546, 542), (576, 522)], INK + (255,), width=4,
           smooth=True)
    c.line([(576, 522), (588, 508)], INK + (255,), width=3.4, smooth=True)
    im, d = c.layer()
    d.ellipse([sc(404), sc(470), sc(472), sc(522)], fill=(240, 150, 110, 62))
    d.ellipse([sc(552), sc(470), sc(620), sc(522)], fill=(240, 150, 110, 62))
    c.paste(im, blur=9)
    for side in (-1, 1):
        for i in range(5):
            x = 512 + side * rng.uniform(52, 82)
            y = rng.uniform(492, 524)
            c.ellipse([x - 2.4, y - 2.4, x + 2.4, y + 2.4], FUR_XD + (160,))

    # eyes: glossy, guilty side-glance
    for side in (-1, 1):
        ex, ey = 512 + side * 74, 392
        c.ellipse([ex - 34, ey - 38, ex + 34, ey + 38], (255, 253, 248),
                  outline=FUR_XD, width=3)
        ix, iy = ex - 16, ey - 8
        c.ellipse([ix - 21, iy - 24, ix + 21, iy + 24], (122, 72, 34),
                  outline=(70, 40, 18), width=2.4)
        c.ellipse([ix - 12, iy - 15, ix + 12, iy + 15], (30, 20, 16))
        c.ellipse([ix - 13, iy - 20, ix + 1, iy - 6], (255, 255, 255, 245))
        c.ellipse([ix + 4, iy + 4, ix + 12, iy + 12], (255, 255, 255, 170))
        c.arc([ex - 36, ey - 42, ex + 36, ey + 30], 195, 345, INK + (255,),
              width=4.4)
    for side in (-1, 1):
        ex = 512 + side * 74
        c.line([(ex - 36, 330), (ex - 6, 314), (ex + 34, 322)],
               FUR_XD + (255,), width=6, smooth=True)
    fluff(c, 612, 268, 26, tone=0)
    fluff(c, 424, 282, 20, tone=0.05)


def draw_fluff_field(c):
    im, d = c.layer()
    tmp = Canvas.__new__(Canvas)
    tmp.img = Image.new("RGB", (CW, CW), (0, 0, 0))
    tmp.d = ImageDraw.Draw(im, "RGBA")
    for (x, y, r) in [(120, 330, 20), (300, 250, 15), (884, 300, 18),
                      (940, 452, 22), (66, 500, 18), (838, 196, 14),
                      (356, 150, 13), (700, 300, 15)]:
        fluff(tmp, x, y, r, tone=0.25, detail=False, alpha=215)
    c.paste(im, blur=2.2)
    for (x, y, r, t) in [(150, 700, 40, 0.1), (884, 706, 42, 0.1),
                         (222, 796, 54, 0.15), (812, 806, 58, 0.1),
                         (262, 914, 30, 0.2), (762, 914, 32, 0.15),
                         (512, 936, 30, 0.2), (164, 884, 44, 0.2),
                         (862, 892, 46, 0.2), (420, 918, 24, 0.22),
                         (618, 922, 22, 0.22)]:
        c.shadow_ellipse([x - r, y + r * 0.42, x + r, y + r * 0.95],
                         alpha=54, blur=6)
        fluff(c, x, y, r, tone=t)
    im, d = c.layer()
    tmp.d = ImageDraw.Draw(im, "RGBA")
    fluff(tmp, 40, 1010, 92, tone=0.12, detail=False)
    fluff(tmp, 992, 1006, 98, tone=0.12, detail=False)
    fluff(tmp, 210, 1040, 70, tone=0.18, detail=False)
    c.paste(im, blur=3.4)


def draw_text(c):
    c.shadow_ellipse([512, 62, 982, 238], alpha=70, blur=9)
    c.poly([(648, 200), (598, 300), (728, 200)], (255, 253, 248),
           smooth=False)
    c.rrect([500, 44, 982, 222], 34, (255, 253, 248), outline=INK, width=3.6)
    c.d.rectangle([sc(646), sc(208), sc(730), sc(224)],
                  fill=(255, 253, 248, 255))
    c.line([(648, 220), (598, 300)], INK + (255,), width=3.4)
    c.line([(728, 220), (598, 300)], INK + (255,), width=3.4)
    f = font(37)
    for i, ln in enumerate(["IT WAS LIKE THAT", "WHEN I GOT HERE."]):
        tw = c.d.textlength(ln, font=f)
        c.d.text(((741 * S) - tw / 2, sc(78 + i * 56)), ln, font=f,
                 fill=INK + (255,))
    cap = "DENY EVERYTHING."
    f2 = font(46)
    tw = c.d.textlength(cap, font=f2)
    x0 = (1024 * S - tw) / 2 - sc(34)
    x1 = (1024 * S + tw) / 2 + sc(34)
    im, d = c.layer()
    d.rounded_rectangle([x0, sc(940), x1, sc(1004)], radius=sc(30),
                        fill=(30, 24, 20, 235))
    c.paste(im)
    c.d.text(((1024 * S - tw) / 2, sc(950)), cap, font=f2,
             fill=(255, 240, 210, 255))


def finish(c):
    img = c.img.resize((W, H), Image.LANCZOS)
    vig = Image.new("L", (W, H), 0)
    ImageDraw.Draw(vig).ellipse([-220, -220, W + 220, H + 220], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(160))
    dark = Image.new("RGB", (W, H), (52, 36, 24))
    img = Image.composite(img, Image.blend(img, dark, 0.34), vig)
    return img


def main():
    c = Canvas()
    draw_room(c)
    draw_sofa(c)
    draw_dog(c)
    draw_fluff_field(c)
    draw_text(c)
    img = finish(c)
    try:
        os.makedirs("/output", exist_ok=True)
        img.save("/output/entry.png", "PNG", optimize=True)
    except Exception:
        img.save("entry.png", "PNG", optimize=True)


if __name__ == "__main__":
    main()
