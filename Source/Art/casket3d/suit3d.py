"""A heavy suit in the warcasket design language (VFE Pirates' casket suits as the reference for the *language*
only - our own shapes), modelled in 3D and drawn with the EntertainMe renderer (fitness.py: flat-shaded faces, a
soft tint where faces meet, one dark outline round the silhouette).

Warcasket traits it follows: a massive, top-heavy silhouette; a small helmet sunk into a high collar; big rounded
pauldrons with a rim lip over chunky forearm cuffs; a barrel chest over banded abdomen plates; a flared hip skirt
ending in RimWorld's pill-shaped bottom (no legs: the pawn body has none); smooth plates, detail only suggested.
Recorded no-gos are avoided: no T-shaped visor (a wide wedge visor instead), no twin back exhaust stacks (one
radiator pack with a round fan), no round grille snout with hoses (a flat chin guard).

Apparel is drawn nearly face-on, so the camera is from the south, a little above: up = (0, DEPTH_K, 1).
Light grey plates take the suit's tint; the dark undersuit and the accents do not.

    python3 suit3d.py <out dir>
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fitness  # noqa: E402
from fitness import Solid, box, cyl, hexa, rod  # noqa: E402

DEPTH_K = 0.3                       # how much depth shows: a camera a little above face-on
UP = (0.0, DEPTH_K, 1.0)
PLATE = (206, 208, 212, 255)        # takes the tint
PLATE_DK = (172, 174, 180, 255)
UNDER = (62, 62, 68, 255)           # the undersuit and joints
METAL = (120, 124, 132, 255)
VISOR = (230, 96, 56, 255)
LAMP = (255, 196, 80, 255)
HAZ = (226, 172, 56, 255)


def sphere(c, r, colour, n=18, z_min=-1.0, scale=(1, 1, 1)):
    """A ball (or a dome, cut at z_min of the radius), scaled per axis."""
    faces = []
    p_lo = math.asin(max(-1.0, z_min))
    for i in range(n):
        p0 = p_lo + (math.pi / 2 - p_lo) * i / n
        p1 = p_lo + (math.pi / 2 - p_lo) * (i + 1) / n
        for j in range(2 * n):
            t0, t1 = 2 * math.pi * j / (2 * n), 2 * math.pi * (j + 1) / (2 * n)

            def P(p, t):
                return (c[0] + scale[0] * r * math.cos(p) * math.cos(t),
                        c[1] + scale[1] * r * math.cos(p) * math.sin(t),
                        c[2] + scale[2] * r * math.sin(p))
            faces.append([P(p0, t0), P(p0, t1), P(p1, t1), P(p1, t0)])
    if z_min > -1.0:                                               # close the cut
        ring = [(c[0] + scale[0] * r * math.cos(p_lo) * math.cos(2 * math.pi * j / (2 * n)),
                 c[1] + scale[1] * r * math.cos(p_lo) * math.sin(2 * math.pi * j / (2 * n)),
                 c[2] + scale[2] * r * math.sin(p_lo)) for j in range(2 * n)]
        faces.append(ring[::-1])
    s = Solid(faces, colour)
    return s


def ellcyl(c0, c1, rx, ry, colour, sides=44, rx1=None, ry1=None, smooth=None):
    """A vertical cylinder / frustum with an elliptical section (rx across, ry deep)."""
    rx1 = rx if rx1 is None else rx1
    ry1 = ry if ry1 is None else ry1
    r0 = [(c0[0] + rx * math.cos(2 * math.pi * i / sides), c0[1] + ry * math.sin(2 * math.pi * i / sides), c0[2]) for i in range(sides)]
    r1 = [(c1[0] + rx1 * math.cos(2 * math.pi * i / sides), c1[1] + ry1 * math.sin(2 * math.pi * i / sides), c1[2]) for i in range(sides)]
    faces = [r0[::-1], r1] + [[r0[i], r0[(i + 1) % sides], r1[(i + 1) % sides], r1[i]] for i in range(sides)]
    s = Solid(faces, colour)
    s.smooth = smooth
    return s


def smooth(solids, group):
    for s in solids:
        s.smooth = group
    return solids


def mirror_x(s):
    out = Solid([[(-p[0], p[1], p[2]) for p in f[::-1]] for f in s.faces], s.color)
    out.smooth = s.smooth
    return out


def both(solids):
    return solids + [mirror_x(s) for s in solids]


def model(back_pack=True):
    S = []
    # ---- pill bottom and hip skirt (flared, three plates round the front)
    S.append(sphere((0, 0, -0.42), 0.36, UNDER, scale=(1.0, 0.7, 0.75)))
    S += smooth([ellcyl((0, 0, -0.44), (0, 0, -0.22), 0.4, 0.3, PLATE_DK, rx1=0.36, ry1=0.27)], 11)
    for s_ in (-1, 1):
        S.append(hexa([(s_ * 0.16, -0.31, -0.46), (s_ * 0.44, -0.2, -0.48), (s_ * 0.44, -0.12, -0.48), (s_ * 0.16, -0.24, -0.46),
                       (s_ * 0.14, -0.28, -0.2), (s_ * 0.36, -0.2, -0.22), (s_ * 0.36, -0.13, -0.22), (s_ * 0.14, -0.22, -0.2)], PLATE))
    S.append(hexa([(-0.12, -0.33, -0.5), (0.12, -0.33, -0.5), (0.12, -0.25, -0.5), (-0.12, -0.25, -0.5),
                   (-0.13, -0.29, -0.2), (0.13, -0.29, -0.2), (0.13, -0.21, -0.2), (-0.13, -0.21, -0.2)], PLATE))
    # ---- belt
    S += smooth([ellcyl((0, 0, -0.22), (0, 0, -0.15), 0.37, 0.28, UNDER)], 12)
    S.append(box(-0.07, 0.07, -0.33, -0.27, -0.21, -0.15, METAL))
    S.append(box(-0.035, 0.035, -0.345, -0.33, -0.195, -0.17, LAMP))
    # ---- banded abdomen
    for k, (z0, r) in enumerate(((-0.15, 0.31), (-0.07, 0.33), (0.01, 0.35))):
        S += smooth([ellcyl((0, 0, z0), (0, 0, z0 + 0.075), r, r * 0.78, PLATE, rx1=r + 0.02, ry1=(r + 0.02) * 0.78)], 20 + k)
    # ---- barrel chest
    S += smooth([ellcyl((0, 0.02, 0.08), (0, 0.02, 0.34), 0.42, 0.36, PLATE, rx1=0.46, ry1=0.38)], 30)
    S += smooth([sphere((0, 0.02, 0.34), 0.46, PLATE, z_min=0.0, scale=(1.0, 0.83, 0.3))], 30)
    # chest centre ridge and a status lamp
    S.append(hexa([(-0.035, -0.37, 0.1), (0.035, -0.37, 0.1), (0.035, -0.33, 0.1), (-0.035, -0.33, 0.1),
                   (-0.03, -0.4, 0.36), (0.03, -0.4, 0.36), (0.03, -0.36, 0.36), (-0.03, -0.36, 0.36)], PLATE_DK))
    S.append(box(0.15, 0.25, -0.385, -0.36, 0.25, 0.28, UNDER))
    for k, c in enumerate(((120, 230, 120, 255), (120, 230, 120, 255), LAMP)):
        S.append(box(0.16 + k * 0.03, 0.18 + k * 0.03, -0.39, -0.384, 0.257, 0.273, c))
    # ---- high collar, the helmet sunk into it
    S += smooth([ellcyl((0, 0.02, 0.4), (0, 0.02, 0.56), 0.24, 0.22, PLATE_DK, rx1=0.22, ry1=0.2)], 40)
    S += smooth([sphere((0, 0.0, 0.58), 0.19, PLATE, z_min=-0.35, scale=(1.0, 1.0, 0.95))], 41)
    # wedge visor (not a T): two panes meeting low in the middle, a brow over them
    S.append(hexa([(-0.15, -0.155, 0.6), (0.0, -0.19, 0.555), (0.0, -0.16, 0.555), (-0.15, -0.125, 0.6),
                   (-0.15, -0.16, 0.64), (0.0, -0.195, 0.61), (0.0, -0.165, 0.61), (-0.15, -0.13, 0.64)], VISOR))
    S.append(mirror_x(S[-1]))
    S.append(hexa([(-0.17, -0.17, 0.645), (0.17, -0.17, 0.645), (0.17, -0.1, 0.645), (-0.17, -0.1, 0.645),
                   (-0.16, -0.16, 0.68), (0.16, -0.16, 0.68), (0.16, -0.09, 0.68), (-0.16, -0.09, 0.68)], PLATE_DK))
    # flat chin guard (not a grille snout)
    S.append(hexa([(-0.09, -0.2, 0.46), (0.09, -0.2, 0.46), (0.09, -0.12, 0.46), (-0.09, -0.12, 0.46),
                   (-0.11, -0.2, 0.55), (0.11, -0.2, 0.55), (0.11, -0.12, 0.55), (-0.11, -0.12, 0.55)], PLATE_DK))
    # ---- arms: undersuit, chunky forearm cuffs, fists
    for s_ in (-1, 1):
        S += smooth([ellcyl((s_ * 0.58, 0, 0.16), (s_ * 0.58, 0, 0.3), 0.1, 0.1, UNDER)], 50 + (s_ > 0))
        S += smooth([ellcyl((s_ * 0.6, 0, -0.12), (s_ * 0.59, 0, 0.2), 0.15, 0.15, PLATE, rx1=0.165, ry1=0.165)], 52 + (s_ > 0))
        S += smooth([ellcyl((s_ * 0.62, 0, -0.15), (s_ * 0.62, 0, -0.11), 0.155, 0.155, PLATE_DK)], 54 + (s_ > 0))
        S.append(box(s_ * 0.62 - 0.08, s_ * 0.62 + 0.08, -0.1, 0.06, -0.3, -0.15, UNDER))
        S.append(box(s_ * 0.62 - 0.07, s_ * 0.62 + 0.07, -0.16, -0.1, -0.26, -0.17, METAL))
    # ---- pauldrons: big domes with a rim lip, on the shoulders
    for s_ in (-1, 1):
        S += smooth([ellcyl((s_ * 0.56, 0, 0.2), (s_ * 0.56, 0, 0.26), 0.27, 0.26, PLATE_DK, rx1=0.28, ry1=0.27)], 60 + (s_ > 0))
        S += smooth([sphere((s_ * 0.56, 0, 0.26), 0.27, PLATE, z_min=0.0, scale=(1.0, 0.98, 0.95))], 62 + (s_ > 0))
        S.append(box(s_ * 0.56 - 0.03, s_ * 0.56 + 0.03, -0.27, -0.25, 0.2, 0.255, HAZ))
    # ---- back: one radiator pack with a round fan (not twin stacks)
    if back_pack:
        S.append(box(-0.3, 0.3, 0.32, 0.5, -0.02, 0.44, PLATE_DK))
        S += smooth([cyl((0, 0.5, 0.2), (0, 0.53, 0.2), 0.16, METAL, sides=24)], 70)
        S += smooth([cyl((0, 0.53, 0.2), (0, 0.535, 0.2), 0.11, UNDER, sides=24)], 71)
        for k in range(4):
            a = k * math.pi / 4 + 0.3
            S.append(rod((-math.cos(a) * 0.1, 0.536, 0.2 - math.sin(a) * 0.1), (math.cos(a) * 0.1, 0.536, 0.2 + math.sin(a) * 0.1), 0.012, METAL))
        for x in (-0.24, 0.24):
            S.append(box(x - 0.035, x + 0.035, 0.5, 0.52, 0.0, 0.42, METAL))
    return S


def render(solids, facing, px=320, tiles=2.0):
    fitness.S = int(px / tiles)
    img = fitness.render(solids, facing, (px, px), (px // 2, int(px * 0.56)), up=UP)
    return img


def tint(img, colour):
    a = np.asarray(img).astype(float)
    rgb = a[..., :3]
    grey = (rgb.max(-1) - rgb.min(-1)) < 10
    light = rgb.mean(-1) > 120
    m = grey & light
    rgb[m] = rgb[m] * np.array(colour) / 255.0
    a[..., :3] = rgb
    return Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")


def main(out):
    os.makedirs(out, exist_ok=True)
    S = model()
    views = {}
    for f in ("south", "east", "north"):
        views[f] = render(S, f)
        views[f].save(os.path.join(out, "casketsuit_%s.png" % f))
    big = {f: render(S, f, 640) for f in ("south", "east", "north")}
    tints = [None, (214, 196, 132), (120, 150, 196), (176, 84, 70)]
    W, H = 640, 640
    sheet = Image.new("RGBA", (3 * W + 40, H + 330), (236, 230, 220, 255))
    d = ImageDraw.Draw(sheet)
    for i, f in enumerate(("south", "east", "north")):
        bg = Image.new("RGBA", (W, H), (96, 92, 98, 255))
        bg.alpha_composite(big[f])
        sheet.alpha_composite(bg, (10 + i * (W + 10), 10))
        d.text((20 + i * (W + 10), 16), f, fill=(255, 255, 255, 255))
    for j, t in enumerate(tints):
        im = views["south"] if t is None else tint(views["south"], t)
        bg = Image.new("RGBA", (320, 320), (96, 92, 98, 255))
        bg.alpha_composite(im)
        sheet.alpha_composite(bg.resize((300, 300), Image.LANCZOS), (10 + j * 310, H + 20))
    small = Image.new("RGBA", (96, 96), (96, 92, 98, 255))
    small.alpha_composite(views["south"].resize((96, 96), Image.LANCZOS))
    sheet.alpha_composite(small, (10 + 4 * 310 + 20, H + 224))
    d.text((10 + 4 * 310 + 20, H + 205), "game size", fill=(20, 20, 20, 255))
    sheet.convert("RGB").save(os.path.join(out, "casketsuit_sheet.png"))


if __name__ == "__main__":
    main(sys.argv[1])
