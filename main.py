#!/usr/bin/env python3
"""The Cat Clearly Did Not Knock Over That Mug.

A programmatic flat illustration (PIL, supersampled 2x then downscaled):
a big orange tabby sits bolt upright beside a freshly toppled coffee mug,
one paw still raised near the evidence, eyes wide and glancing innocently
away from the spill.  Writes a 1024x1024 PNG to $MAKEFUN_OUTPUT_DIR
(default /output) as entry.png.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter

S = 2                      # supersample factor; all coords below are in 1024-space
W = 1024 * S


def p(x, y):
    return (x * S, y * S)


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def pts(seq):
    return [(x * S, y * S) for x, y in seq]


def bez(p0, p1, p2, p3, n=40):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        out.append((
            u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
            u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1],
        ))
    return out


def blob(cx, cy, rx, ry, wobble, seed=0.0, n=90):
    """Organic closed blob (spill puddles, cheeks, haunches)."""
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        r = 1.0 + sum(w * math.sin(k * a + seed + ph) for w, k, ph in wobble)
        out.append((cx + rx * r * math.cos(a), cy + ry * r * math.sin(a)))
    return out


def thick_line(d, seq, fill, width, joint="curve"):
    d.line(pts(seq), fill=fill, width=int(width * S), joint=joint)
    for x, y in (seq[0], seq[-1]):           # round caps
        r = width / 2
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=fill)


def overlay(base, draw_fn, blur=0):
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(layer))
    if blur:
        # blur at quarter resolution: same soft edge, a fraction of the cost
        small = layer.resize((W // 4, W // 4), Image.BILINEAR)
        small = small.filter(ImageFilter.GaussianBlur(blur * S / 4))
        layer = small.resize((W, W), Image.BILINEAR)
    base.alpha_composite(layer)


# ---------------------------------------------------------------- palette
WALL_TOP   = (252, 231, 199)
WALL_BOT   = (247, 205, 158)
TILE       = (240, 196, 150)
TABLE      = (176, 116, 72)
TABLE_DK   = (146, 90, 52)
TABLE_LT   = (198, 140, 92)
FUR        = (240, 150, 66)      # orange tabby
FUR_DK     = (214, 116, 44)
FUR_SH     = (226, 130, 52)
CREAM      = (255, 238, 214)
PINK       = (244, 140, 150)
INK        = (74, 44, 30)
EYE_GREEN  = (86, 168, 92)
MUG        = (38, 140, 150)      # teal mug pops against the orange cat
MUG_DK     = (26, 108, 118)
MUG_LT     = (86, 186, 192)
COFFEE     = (92, 52, 28)
COFFEE_DK  = (66, 34, 16)
COFFEE_LT  = (140, 88, 48)


def background(img, d):
    # warm wall gradient (1px column stretched: instant)
    col = Image.new("RGB", (1, 648))
    col.putdata([tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * y / 648)
                       for i in range(3)) for y in range(648)])
    img.paste(col.resize((W, 648 * S)), (0, 0))
    # subtle backsplash tiles
    for x in range(0, 1025, 128):
        d.line(pts([(x, 452), (x, 648)]), fill=TILE, width=3 * S)
    for y in (452, 550, 648):
        d.line(pts([(0, y), (1024, y)]), fill=TILE, width=3 * S)
    # window, upper right: morning light source
    d.rounded_rectangle(box(742, 56, 968, 330), radius=18 * S, fill=(255, 246, 220))
    d.rounded_rectangle(box(742, 56, 968, 330), radius=18 * S, outline=(196, 138, 92), width=10 * S)
    d.line(pts([(855, 56), (855, 330)]), fill=(196, 138, 92), width=8 * S)
    d.line(pts([(742, 193), (968, 193)]), fill=(196, 138, 92), width=8 * S)
    d.ellipse(box(884, 84, 944, 144), fill=(255, 205, 92))          # sun
    d.polygon(pts([(762, 300), (830, 238), (892, 300)]), fill=(214, 226, 178))
    d.polygon(pts([(850, 300), (918, 226), (956, 300)]), fill=(190, 214, 158))
    # soft light wash from the window
    overlay(img, lambda ld: ld.polygon(
        pts([(742, 90), (968, 330), (1024, 648), (560, 648)]),
        fill=(255, 240, 200, 46)), blur=26)
    # pendant lamp, upper left (clear of the cat's ear)
    d.line(pts([(92, 0), (92, 84)]), fill=INK, width=6 * S)
    d.polygon(pts([(38, 156), (146, 156), (118, 84), (66, 84)]), fill=(198, 84, 64))
    d.ellipse(box(70, 140, 114, 182), fill=(255, 222, 140))
    overlay(img, lambda ld: ld.ellipse(box(10, 110, 180, 280), fill=(255, 214, 130, 55)), blur=30)
    # shelf with jars, high on the wall so it never reads as a hat
    d.rounded_rectangle(box(268, 96, 540, 112), radius=6 * S, fill=(150, 96, 58))
    for jx, jw, jh, jc in [(292, 40, 54, (226, 160, 110)), (350, 34, 42, (150, 186, 170)),
                           (402, 46, 60, (240, 200, 150))]:
        d.rounded_rectangle(box(jx, 96 - jh, jx + jw, 96), radius=8 * S, fill=jc)
        d.rectangle(box(jx + 4, 96 - jh - 9, jx + jw - 4, 96 - jh + 2), fill=(120, 76, 46))
    # little potted plant on the shelf
    d.polygon(pts([(482, 96), (514, 96), (507, 64), (489, 64)]), fill=(198, 96, 66))
    for dx, dy in [(-14, -28), (0, -38), (14, -26), (-7, -16), (9, -14)]:
        d.ellipse(box(498 + dx - 12, 64 + dy - 12, 498 + dx + 12, 64 + dy + 12),
                  fill=(104, 168, 96))
    # wooden table
    d.rectangle(box(0, 648, 1024, 1024), fill=TABLE)
    d.rectangle(box(0, 648, 1024, 668), fill=TABLE_LT)
    for y in (742, 838, 934):
        d.line(pts([(0, y), (1024, y)]), fill=TABLE_DK, width=4 * S)
    for x, y, ln in [(90, 700, 180), (700, 706, 220), (180, 796, 240),
                     (60, 892, 200), (760, 972, 190), (330, 700, 130)]:
        d.line(pts([(x, y), (x + ln, y)]), fill=TABLE_LT, width=5 * S)
    # woven placemat under the scene
    d.rounded_rectangle(box(96, 700, 980, 972), radius=42 * S, fill=(232, 196, 150))
    d.rounded_rectangle(box(96, 700, 980, 972), radius=42 * S, outline=(206, 164, 112), width=6 * S)
    for x in range(150, 970, 54):
        d.line(pts([(x, 716), (x, 956)]), fill=(226, 190, 142), width=3 * S)


def spill(img, d):
    """Coffee puddle spreading from the mug mouth toward bottom-right."""
    # soft shadow under puddle
    overlay(img, lambda ld: ld.polygon(
        pts(blob(828, 884, 168, 56, [(0.10, 3, 0.4), (0.06, 5, 1.7)])),
        fill=(90, 50, 26, 70)), blur=8)
    # main puddle
    d.polygon(pts(blob(824, 876, 166, 54, [(0.11, 3, 0.4), (0.06, 5, 1.7), (0.04, 8, 0.2)])),
              fill=COFFEE)
    d.polygon(pts(blob(812, 868, 128, 38, [(0.09, 3, 1.1), (0.05, 6, 0.3)])),
              fill=COFFEE_LT)
    d.polygon(pts(blob(800, 862, 92, 26, [(0.08, 4, 2.0)])),
              fill=COFFEE)
    # glossy highlights
    overlay(img, lambda ld: ld.ellipse(box(712, 838, 852, 866), fill=(255, 226, 190, 120)), blur=7)
    overlay(img, lambda ld: ld.ellipse(box(880, 884, 962, 904), fill=(255, 226, 190, 90)), blur=6)
    # rivulet reaching toward the cat (the trail of evidence)
    thick_line(d, bez((700, 856), (640, 880), (596, 862), (548, 886)), COFFEE, 17)
    thick_line(d, bez((700, 852), (642, 874), (600, 858), (556, 880)), COFFEE_LT, 6)
    # droplets + splash dots
    for x, y, r in [(986, 838, 13), (952, 800, 9), (660, 918, 11), (712, 946, 8),
                    (612, 824, 7), (1002, 896, 8), (918, 946, 10), (560, 928, 6),
                    (880, 812, 6), (646, 788, 6)]:
        d.ellipse(box(x - r, y - r * 0.72, x + r, y + r * 0.72), fill=COFFEE)
        d.ellipse(box(x - r * 0.45, y - r * 0.5, x + r * 0.1, y - r * 0.05),
                  fill=(255, 226, 190))
    # a coffee paw-print, damning and adorable (front of the mug, in plain sight)
    px, py = 706, 936
    d.ellipse(box(px - 15, py - 6, px + 15, py + 16), fill=COFFEE_DK)
    for dx, dy in [(-19, -14), (-7, -20), (6, -20), (18, -13)]:
        d.ellipse(box(px + dx - 6, py + dy - 8, px + dx + 6, py + dy + 8), fill=COFFEE_DK)
    # scattered coffee beans
    for x, y, a in [(612, 972, 0.5), (780, 982, -0.4), (640, 852, 1.1), (972, 762, 0.3)]:
        bean = [(x + 15 * math.cos(a) * math.cos(t) - 10 * math.sin(a) * math.sin(t),
                 y + 15 * math.sin(a) * math.cos(t) + 10 * math.cos(a) * math.sin(t))
                for t in [2 * math.pi * i / 28 for i in range(28)]]
        d.polygon(pts(bean), fill=(96, 56, 32))
        d.line(pts([(x - 12 * math.cos(a), y - 12 * math.sin(a)),
                    (x + 12 * math.cos(a), y + 12 * math.sin(a))]),
               fill=(60, 34, 18), width=4 * S)


def mug(img, d):
    """Teal mug lying on its side, mouth to the right, handle flipped up."""
    overlay(img, lambda ld: ld.ellipse(box(612, 826, 896, 886), fill=(90, 50, 26, 90)), blur=10)
    # handle: loop sticking up from the body
    handle = bez((700, 700), (700, 612), (800, 606), (806, 696))
    thick_line(d, handle, MUG_DK, 30)
    thick_line(d, handle, MUG, 20)
    # body: tapered cylinder lying down (base left, mouth right)
    body = (bez((648, 688), (730, 664), (812, 668), (852, 692)) +
            bez((852, 692), (868, 756), (866, 806), (848, 842)) +
            bez((848, 842), (780, 866), (700, 864), (650, 844)) +
            bez((650, 844), (632, 790), (634, 732), (648, 688)))
    d.polygon(pts(body), fill=MUG)
    # shading: dark underside, light top band
    overlay(img, lambda ld: ld.polygon(
        pts(bez((650, 800), (740, 828), (812, 826), (850, 806)) +
            bez((850, 806), (854, 824), (852, 836), (848, 842)) +
            bez((848, 842), (780, 866), (700, 864), (650, 844)) +
            bez((650, 844), (646, 828), (647, 812), (650, 800))),
        fill=(18, 84, 94, 130)), blur=6)
    overlay(img, lambda ld: ld.polygon(
        pts(bez((652, 700), (736, 678), (810, 680), (846, 700)) +
            bez((846, 700), (790, 714), (716, 716), (656, 724)) +
            bez((656, 724), (652, 714), (651, 706), (652, 700))),
        fill=(190, 240, 240, 110)), blur=6)
    # cream stripe + paw motif on the mug
    d.polygon(pts(bez((640, 742), (726, 724), (800, 726), (858, 744)) +
                  bez((858, 744), (800, 758), (724, 758), (642, 772)) +
                  bez((642, 772), (640, 758), (639, 750), (640, 742))), fill=CREAM)
    mx, my = 742, 800
    d.ellipse(box(mx - 17, my - 7, mx + 17, my + 17), fill=CREAM)
    for dx, dy in [(-22, -16), (-8, -23), (7, -23), (21, -15)]:
        d.ellipse(box(mx + dx - 7, my + dy - 9, mx + dx + 7, my + dy + 9), fill=CREAM)
    # base ring (left end)
    d.ellipse(box(622, 690, 676, 842), fill=MUG_DK)
    d.ellipse(box(634, 706, 676, 826), fill=MUG)
    # mouth rim (right end) with coffee still inside
    d.ellipse(box(816, 678, 888, 856), fill=MUG_LT)
    d.ellipse(box(828, 692, 880, 842), fill=CREAM)
    d.ellipse(box(836, 704, 876, 830), fill=COFFEE_DK)
    d.ellipse(box(842, 716, 868, 806), fill=COFFEE)
    overlay(img, lambda ld: ld.ellipse(box(844, 722, 864, 772), fill=(255, 226, 190, 130)), blur=5)
    # drip running from the rim into the puddle
    thick_line(d, bez((866, 828), (872, 852), (866, 868), (858, 884)), COFFEE, 13)
    # faint steam curls from the spill (it *just* happened)
    for sx, ph in [(900, 0.0), (958, 1.6)]:
        curl = [(sx + 15 * math.sin(ph + t * 4.2), 806 - t * 110) for t in
                [i / 30 for i in range(31)]]
        overlay(img, lambda ld, c=curl: ld.line(pts(c), fill=(255, 252, 246, 150),
                                                width=10 * S, joint="curve"), blur=6)


def cat_body(img, d):
    """Sitting upright, front-facing, bolt-still: the posture of innocence."""
    overlay(img, lambda ld: ld.ellipse(box(150, 856, 646, 946), fill=(90, 50, 26, 100)), blur=12)
    # tail curling around the front, striped, tip twitching up at the right
    tail = bez((214, 830), (150, 920), (330, 968), (520, 940)) + \
           bez((520, 940), (612, 926), (646, 884), (628, 838))
    thick_line(d, tail, FUR, 58)
    for t in (0.16, 0.34, 0.52, 0.70, 0.86):
        i = int(t * (len(tail) - 1))
        x, y = tail[i]
        d.ellipse(box(x - 13, y - 30, x + 13, y + 30), fill=FUR_DK)
    thick_line(d, tail, (0, 0, 0, 0), 1)  # no-op keeps caps tidy
    # haunches
    for cx in (258, 528):
        d.polygon(pts(blob(cx, 792, 118, 128, [(0.03, 3, 0.5)])), fill=FUR)
        overlay(img, lambda ld, cx=cx: ld.ellipse(
            box(cx - 96, 838, cx + 96, 918), fill=(196, 102, 38, 110)), blur=10)
    # torso: a proud pear
    torso = (bez((268, 540), (238, 700), (252, 830), (316, 884)) +
             bez((316, 884), (380, 912), (452, 912), (506, 880)) +
             bez((506, 880), (556, 816), (560, 680), (528, 540)) +
             bez((528, 540), (452, 492), (338, 492), (268, 540)))
    d.polygon(pts(torso), fill=FUR)
    # cream chest bib
    bib = (bez((338, 556), (320, 676), (330, 788), (368, 830)) +
           bez((368, 830), (390, 850), (412, 850), (430, 828)) +
           bez((430, 828), (466, 782), (476, 672), (458, 556)) +
           bez((458, 556), (420, 528), (376, 528), (338, 556)))
    d.polygon(pts(bib), fill=CREAM)
    # side shading + back stripes peeking at the flanks
    overlay(img, lambda ld: ld.polygon(
        pts(bez((272, 560), (248, 700), (262, 824), (320, 878)) +
            bez((320, 878), (292, 760), (290, 640), (306, 552)) +
            bez((306, 552), (292, 552), (280, 554), (272, 560))),
        fill=(196, 102, 38, 120)), blur=8)
    for sx, sy in [(282, 620), (276, 692), (520, 620), (526, 692)]:
        d.polygon(pts(blob(sx, sy, 30, 13, [(0.05, 2, 0.3)])), fill=FUR_DK)
    # left front leg planted straight down, paw neat and prim
    leg = (bez((330, 700), (322, 792), (324, 856), (336, 892)) +
           bez((336, 892), (362, 906), (392, 904), (402, 888)) +
           bez((402, 888), (404, 800), (400, 724), (392, 692)) +
           bez((392, 692), (370, 680), (344, 684), (330, 700)))
    d.polygon(pts(leg), fill=FUR)
    # leg edges shaded so the planted leg reads against the haunch
    overlay(img, lambda ld: ld.line(
        pts(bez((334, 706), (328, 796), (330, 856), (340, 890))),
        fill=(186, 96, 36, 150), width=13 * S, joint="curve"), blur=5)
    overlay(img, lambda ld: ld.line(
        pts(bez((396, 700), (400, 792), (400, 850), (396, 886))),
        fill=(186, 96, 36, 130), width=12 * S, joint="curve"), blur=5)
    d.ellipse(box(318, 860, 412, 914), fill=CREAM)                    # sock paw
    d.arc(box(318, 860, 412, 914), start=15, end=165, fill=FUR_DK, width=5 * S)
    for tx in (348, 374):
        d.line(pts([(tx, 886), (tx, 904)]), fill=FUR_DK, width=4 * S)
    # right front leg RAISED toward the mug — still hovering by the evidence
    arm = bez((492, 640), (566, 632), (622, 656), (652, 700))
    # drop shadow separates the raised arm from the haunch behind it
    overlay(img, lambda ld: ld.line(
        pts(bez((496, 662), (570, 656), (626, 680), (654, 722))),
        fill=(150, 76, 30, 140), width=58 * S, joint="curve"), blur=9)
    thick_line(d, arm, FUR, 62)
    overlay(img, lambda ld: ld.line(
        pts(bez((500, 668), (568, 662), (618, 684), (644, 720))),
        fill=(196, 102, 38, 110), width=20 * S, joint="curve"), blur=7)
    # crisp lower edge so the raised arm separates from the body
    thick_line(d, bez((498, 676), (570, 670), (624, 694), (650, 734)), FUR_DK, 7)
    for t in (0.30, 0.55):
        i = int(t * (len(arm) - 1))
        x, y = arm[i]
        d.ellipse(box(x - 11, y - 30, x + 11, y + 30), fill=FUR_DK)
    # raised paw: cream sock, toes spread, pink pads showing, coffee on one toe
    d.ellipse(box(606, 664, 700, 748), fill=CREAM)
    for dx, dy in [(-34, -22), (-12, -32), (12, -32), (34, -20)]:
        d.ellipse(box(653 + dx - 15, 706 + dy - 15, 653 + dx + 15, 706 + dy + 15), fill=CREAM)
    d.ellipse(box(632, 700, 674, 734), fill=PINK)                     # main pad
    for dx, dy in [(-30, -20), (-10, -30), (12, -30), (32, -18)]:
        d.ellipse(box(653 + dx - 8, 706 + dy - 8, 653 + dx + 8, 706 + dy + 8), fill=PINK)
    d.ellipse(box(676, 668, 692, 684), fill=COFFEE)                   # coffee on the toe!
    d.ellipse(box(680, 671, 686, 677), fill=(255, 226, 190))


def cat_head(img, d):
    cx, cy = 398, 372
    # ears, tall and alert (not flattened — nothing to hide)
    for ex, flip in [(252, -1), (544, 1)]:
        ear = (bez((ex, 300), (ex + flip * 6, 196), (ex + flip * 34, 128), (ex + flip * 66, 112)) +
               bez((ex + flip * 66, 112), (ex + flip * 96, 196), (ex + flip * 104, 258),
                   (ex + flip * 96, 318)) +
               bez((ex + flip * 96, 318), (ex + flip * 60, 338), (ex + flip * 24, 330), (ex, 300)))
        d.polygon(pts(ear), fill=FUR)
        inner = (bez((ex + flip * 26, 292), (ex + flip * 34, 212), (ex + flip * 52, 158),
                     (ex + flip * 66, 146)) +
                 bez((ex + flip * 66, 146), (ex + flip * 84, 214), (ex + flip * 88, 262),
                     (ex + flip * 84, 300)) +
                 bez((ex + flip * 84, 300), (ex + flip * 58, 312), (ex + flip * 38, 306),
                     (ex + flip * 26, 292)))
        d.polygon(pts(inner), fill=PINK)
    # big round head with cheek fluff
    d.polygon(pts(blob(cx, cy, 212, 188, [(0.035, 5, 0.4), (0.02, 9, 1.2)])), fill=FUR)
    for sx in (206, 590):                                             # cheek tufts
        flip = -1 if sx < cx else 1
        for k, dy in enumerate((-38, 6, 50)):
            d.polygon(pts([(sx, cy + dy - 26), (sx + flip * 52, cy + dy + 6),
                           (sx + flip * 4, cy + dy + 34)]), fill=FUR)
    # forehead tabby stripes (the classic M)
    for dx, ln in [(-72, 58), (-26, 76), (22, 76), (68, 58)]:
        thick_line(d, bez((cx + dx, cy - 176), (cx + dx * 0.92, cy - 176 + ln * 0.5),
                          (cx + dx * 0.85, cy - 176 + ln * 0.8), (cx + dx * 0.8, cy - 176 + ln)),
                   FUR_DK, 17)
    for sx, sy in [(222, 330), (574, 330), (232, 402), (564, 402)]:   # cheek stripes
        flip = -1 if sx < cx else 1
        thick_line(d, [(sx, sy), (sx + flip * 52, sy + 12)], FUR_DK, 14)
    # cream muzzle
    d.polygon(pts(blob(cx, cy + 96, 118, 78, [(0.03, 4, 0.8)])), fill=CREAM)
    # ---- THE FACE: wide eyes glancing up-left, away from the mug ----
    for ex in (cx - 92, cx + 92):
        # raised innocent brows
        thick_line(d, bez((ex - 52, cy - 108), (ex - 20, cy - 132), (ex + 24, cy - 132),
                          (ex + 54, cy - 106)), FUR_DK, 13)
        # huge round eye
        d.ellipse(box(ex - 58, cy - 84, ex + 58, cy + 52), fill=(255, 253, 248))
        d.ellipse(box(ex - 58, cy - 84, ex + 58, cy + 52), outline=INK, width=7 * S)
        # iris + dilated pupil, both shifted up-left: "I was looking over THERE"
        ix, iy = ex - 20, cy - 26
        d.ellipse(box(ix - 40, iy - 44, ix + 40, iy + 44), fill=EYE_GREEN)
        d.ellipse(box(ix - 40, iy - 44, ix + 40, iy + 44), outline=(52, 116, 62), width=5 * S)
        d.ellipse(box(ix - 23, iy - 30, ix + 23, iy + 30), fill=(30, 24, 22))
        d.ellipse(box(ix - 20, iy - 34, ix + 2, iy - 12), fill=(255, 255, 255))
        d.ellipse(box(ix + 8, iy + 8, ix + 20, iy + 20), fill=(255, 255, 255))
        # upper lid line, slightly lifted
        d.arc(box(ex - 60, cy - 92, ex + 60, cy + 44), start=195, end=345,
              fill=INK, width=9 * S)
    # nose + tiny flat "who, me?" mouth
    d.polygon(pts([(cx - 24, cy + 66), (cx + 24, cy + 66), (cx, cy + 92)]), fill=PINK)
    d.polygon(pts([(cx - 24, cy + 66), (cx + 24, cy + 66), (cx, cy + 92)]),
              outline=(206, 104, 116), width=4 * S)
    thick_line(d, [(cx, cy + 92), (cx, cy + 106)], INK, 6)
    thick_line(d, bez((cx, cy + 106), (cx - 18, cy + 120), (cx - 38, cy + 118),
                      (cx - 50, cy + 106)), INK, 6)
    thick_line(d, bez((cx, cy + 106), (cx + 18, cy + 120), (cx + 38, cy + 118),
                      (cx + 50, cy + 106)), INK, 6)
    # blush: the faintest hint of a guilty conscience
    overlay(img, lambda ld: ld.ellipse(box(cx - 196, cy + 52, cx - 108, cy + 104),
                                       fill=(248, 150, 130, 90)), blur=12)
    overlay(img, lambda ld: ld.ellipse(box(cx + 108, cy + 52, cx + 196, cy + 104),
                                       fill=(248, 150, 130, 90)), blur=12)
    # whiskers, swept politely back
    for flip in (-1, 1):
        for dy, lift in [(-6, -26), (16, -4), (38, 20)]:
            thick_line(d, bez((cx + flip * 74, cy + 76 + dy),
                              (cx + flip * 150, cy + 66 + dy + lift * 0.4),
                              (cx + flip * 208, cy + 62 + dy + lift),
                              (cx + flip * 252, cy + 66 + dy + lift * 1.2)),
                       (255, 250, 240), 6)


def main():
    img = Image.new("RGBA", (W, W), WALL_TOP + (255,))
    d = ImageDraw.Draw(img)
    background(img, d)
    spill(img, d)          # puddle first: mug and cat sit in/over it
    mug(img, d)
    cat_body(img, d)       # raised paw overlaps the mug's left edge: caught mid-act
    cat_head(img, d)
    # gentle warm vignette to seat the joke
    vig = Image.new("L", (256, 256), 0)
    vd = ImageDraw.Draw(vig)
    vd.ellipse([-65, -65, 321, 321], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(30)).resize((W, W), Image.BILINEAR)
    dark = Image.new("RGBA", (W, W), (96, 48, 24, 255))
    img = Image.composite(img, Image.blend(img, dark, 0.16), vig)
    out = img.convert("RGB").resize((1024, 1024), Image.LANCZOS)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    out.save(path, "PNG", optimize=True)
    print(f"wrote {path} ({os.path.getsize(path)} bytes)")


if __name__ == "__main__":
    main()
