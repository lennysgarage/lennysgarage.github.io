#!/usr/bin/env python3
"""Paint the seasonal garages from the two hand-made originals.

    python3 scripts/build-garage-seasons.py      (needs Pillow and numpy)

Reads  public/art/garage.png (light mode) and garage-night.png (dark mode).
Writes public/art/seasons/<name>.png and <name>-night.png.

The dark original is the light one with its palette swapped, so every pixel
painted here is a (light, dark) pair and the two files always line up.
The dates each scene is shown on live in src/utils/garageSeason.js.
"""
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ART = Path(__file__).resolve().parent.parent / 'public' / 'art'
OUT = ART / 'seasons'
W, H = 300, 219


def load(name):
    return np.array(Image.open(ART / name).convert('RGBA'))


DAY, NIGHT = load('garage.png'), load('garage-night.png')
OPAQUE = DAY[..., 3] > 0
CODE = (DAY[..., 0].astype(int) << 16) | (DAY[..., 1].astype(int) << 8) | DAY[..., 2]
CODE[~OPAQUE] = -1
YY, XX = np.mgrid[:H, :W]


def has(colours):
    return np.isin(CODE, [int(c, 16) for c in colours.split()])


def box(x0, y0, x1, y1):
    return (XX >= x0) & (XX <= x1) & (YY >= y0) & (YY <= y1)


def poly(*points):
    im = Image.new('1', (W, H))
    ImageDraw.Draw(im).polygon(points, fill=1, outline=1)
    return np.array(im)


def rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def dusk(c):
    """The dark-mode version of a colour that is not in the original art."""
    r, g, b = rgb(c)
    if g > r and g > b:                               # the original turns greens to deep blue
        return '%02x%02x%02x' % (int(r * .26 + 12), int(g * .33 + 19), int(b * .3 + 59))
    return '%02x%02x%02x' % (int(r * .45 + 10), int(g * .38 + 12), int(b * .35 + 45))


def noise(seed, sx, sy=None):
    """Smooth blobs in 0..1, about sx by sy pixels each."""
    sy = sy or sx
    grid = np.random.default_rng(seed).random((int(H / sy) + 3, int(W / sx) + 3))
    fy, fx = YY / sy, XX / sx
    iy, ix = fy.astype(int), fx.astype(int)
    ty, tx = fy - iy, fx - ix
    ty, tx = ty * ty * (3 - 2 * ty), tx * tx * (3 - 2 * tx)
    top = grid[iy, ix] * (1 - tx) + grid[iy, ix + 1] * tx
    low = grid[iy + 1, ix] * (1 - tx) + grid[iy + 1, ix + 1] * tx
    return top * (1 - ty) + low * ty


# --- The parts of the drawing -------------------------------------------------

GREENS = 'ccda60 94c854 62a057 36765a 2a5551 253342'.split()   # light to dark
green = has(' '.join(GREENS)) & ~box(80, 113, 97, 125)          # not the desk plant
TREE_L = green & (YY < 117) & (XX < 70)
TREE_R = green & (XX > 200) & (YY < 113)
FLOWERS = has('ffb54f fffbce ff9850 ed823e ffdfa1') & (box(9, 143, 38, 158) | box(259, 142, 285, 162))
BUSH_L = (green & (YY >= 117) & (XX < 52) & ~box(20, 171, 60, 185)) | (FLOWERS & (XX < 60))
plants_r = (green & (YY >= 113) & (XX >= 180)) | (FLOWERS & (XX > 200))
last_green = np.where(plants_r, YY, 0).max(axis=0)
GRASS = plants_r & ((XX < 232) | (YY > last_green - 5))
BUSH_R = plants_r & ~GRASS

LITTER = np.zeros((H, W), bool)
for b in [(42, 169, 45, 170), (69, 169, 72, 170), (22, 174, 25, 175), (27, 177, 30, 178), (50, 176, 54, 177),
          (57, 180, 60, 181), (149, 198, 152, 199), (187, 190, 191, 191)]:
    LITTER |= box(*b) & has('94c854 62a057 d5743c b34036 ff9850 ed823e df6439 ffb54f efa451 bb6952')
LITTER_AIR = box(54, 189, 59, 192) & has('d5743c b34036 ff9850')
PAVING = (has('dfd2ba b8aaa3 8a8185 928082') & (YY > 158)
          & ~(box(0, 180, 30, 189) & (YY > 183 + (XX - 15) * .28)) & ~box(120, 203, 136, 208) & ~box(246, 180, 258, 186))
GROUND = PAVING | GRASS | LITTER
_joined = GROUND & (XX > 60) & ((XX < 180) | (XX > 200))                  # drop crumbs that touch nothing
for _ in range(400):
    _joined |= GROUND & np.array(Image.fromarray(_joined).convert('L').filter(ImageFilter.MaxFilter(3)), bool)
PAVING &= _joined
GROUND = _joined
SPECKS = has('b8aaa3 8a8185') & (YY > 158) & ~PAVING

CLOUD = has('dce7df cedddb')
ROOF = poly((181, 4), (66, 48), (26, 68), (26, 70), (117, 39), (211, 105), (274, 75)) & ~TREE_R & ~TREE_L
LEFT_SLOPE = YY < 38 - (XX - 118) * .475
CHIMNEY = box(195, 16, 220, 49) & ~has('475576 657da1 383653') | (box(195, 16, 220, 28) & OPAQUE)
CHIMNEY |= box(197, 27, 218, 45)
ROOF &= ~CHIMNEY
MAST = (box(151, 3, 151, 50) & has('27243c a3c8d5')) | (box(134, 10, 162, 18) & OPAQUE & (YY < 38 - (XX - 118) * .60))
SEAM = has('a3c8d5')
BIKE = box(208, 139, 258, 189) & has('27243c 383653 475576 657da1 a3c8d5 ffdfa1 ffda8d efa451')
BIKE_BASE = np.where(BIKE, np.clip(187 - (XX - 219) * .48, 172, 187), 0)
CAT = box(80, 169, 111, 185) & ~PAVING
# Dark-mode pixels lit by the garage: snow there takes on the warm light.
WARM = ((NIGHT[..., 0].astype(int) - NIGHT[..., 2] > 5) & GROUND)

# Snow tones, lightest first: (light mode, dark mode, dark mode in the warm light).
SNOW = [('f6fafc', '8fa0cb', 'd9a985'), ('dfebf2', '7485b4', 'b88570'),
        ('b9d1e0', '55649a', '8d6462'), ('8dadc6', '3d4a7c', '5f4a58')]
WET = [('93b4c6', '39486f', '93655c'), ('b9d3de', '5b6c9a', 'd29a70'), ('748fa5', '2b3659', '654b52')]


class Scene:
    def __init__(self, seed=7):
        self.day, self.night = DAY.copy(), NIGHT.copy()
        self.snow = np.zeros((H, W), bool)
        self.rng = random.Random(seed)

    def put(self, x, y, day, night=None):
        if 0 <= x < W and 0 <= y < H:
            self.day[y, x] = (*rgb(day), 255)
            self.night[y, x] = (*rgb(night or dusk(day)), 255)
            self.snow[y, x] = False

    def tone(self, x, y, tones, i):
        day, cool, warm = tones[i]
        if 0 <= x < W and 0 <= y < H:
            self.put(x, y, day, warm if WARM[y, x] else cool)
            self.snow[y, x] = tones is SNOW

    def clear(self, x, y):
        self.day[y, x] = self.night[y, x] = 0

    def restore(self, mask):
        self.day[mask], self.night[mask] = DAY[mask], NIGHT[mask]
        self.snow[mask] = False

    def cells(self, mask):
        return zip(*(a.tolist() for a in np.nonzero(mask)[::-1]))

    # Plants -------------------------------------------------------------------

    def recolour(self, mask, *palettes, mix=None, split=.5):
        """Swap the greens for another ramp, or for a patchy blend of two."""
        for x, y in self.cells(mask):
            tone = GREENS.index('%06x' % CODE[y, x]) if '%06x' % CODE[y, x] in GREENS else 2
            pal = palettes[0 if mix is None or mix[y, x] > split else 1]
            self.put(x, y, pal[tone])

    def bare(self, side, snow=0):
        """Take the leaves off a tree and draw its branches. Returns the twigs."""
        mask = TREE_L if side == 'l' else TREE_R
        for x, y in self.cells(mask):
            self.clear(x, y)
        if side == 'l':                              # the cloud behind the crown
            for y in range(28, 38):
                xs = np.nonzero(CLOUD[y, :90])[0]
                for x in range(xs.min() if len(xs) else 1, xs.max() + 1 if len(xs) else 0):
                    if mask[y, x]:
                        self.put(x, y, *(('cedddb', '3b3d57') if y > 35 else ('dce7df', '2e334b')))
        ink = np.zeros((H, W), int)
        rng = random.Random(3 if side == 'l' else 21)

        def branch(x, y, angle, length, width):
            n = int(length)
            for i in range(n):
                r = width * (1 - .45 * i / max(n, 1))
                for ox in range(-3, 4):
                    for oy in range(-3, 4):
                        if ox * ox + oy * oy <= r * r:
                            px, py = round(x) + ox, round(y) + oy
                            if 0 <= px < W and 0 <= py < H:
                                ink[py, px] = max(ink[py, px], 3 if r > 1.2 and ox < 0 else 2 if r > .9 else 1)
                x += math.cos(angle)
                y += math.sin(angle)
                angle += rng.uniform(-.09, .09)
                if i > 4 and i % 6 == 3 and length > 9:
                    branch(x, y, angle + rng.choice((-1, 1)) * rng.uniform(.5, .95), (length - i) * .62 + 3, width * .5)
            if length > 11:
                for turn in (-.42, .38):
                    branch(x, y, angle + turn + rng.uniform(-.12, .12), length * .62, width * .62)

        up = -math.pi / 2
        if side == 'l':
            for args in [(23, 106, up - .12, 26, 2.3), (23, 94, up + .75, 27, 1.7), (22, 92, up - .6, 17, 1.4),
                         (22, 82, up + .3, 25, 1.7), (33, 84, up + .55, 27, 1.4)]:
                branch(*args)
        else:
            for args in [(266, 117, up - .06, 34, 2.4), (264, 96, up - .45, 32, 1.8), (265, 88, up + .3, 26, 1.7),
                         (257, 78, up - .55, 32, 1.4), (265, 100, up + .6, 16, 1.3)]:
                branch(*args)
        area = mask.copy()                            # grow a little past the crown, never over the house
        free = ~OPAQUE | CLOUD | mask
        for _ in range(5):
            area[1:] |= area[:-1]; area[:-1] |= area[1:]; area[:, 1:] |= area[:, :-1]; area[:, :-1] |= area[:, 1:]
        ink[~(area & free)] = 0
        bark = {1: ('5b3a40', '231f3a'), 2: ('6e3a3a', '3a2541'), 3: ('a4604e', '6a4458')}
        for x, y in self.cells(ink > 0):
            self.put(x, y, *bark[ink[y, x]])
        if snow:
            lying = noise(31, 5)
            for x, y in self.cells(ink > 0):
                flat = x > 0 and x < W - 1 and (ink[y, x - 1] or ink[y, x + 1])
                if y and ink[y - 1, x] == 0 and area[y - 1, x] and free[y - 1, x] and flat and lying[y, x] < snow:
                    self.put(x, y, *SNOW[1][:2])
                    if snow > .8:
                        self.put(x, y - 1, *SNOW[2][:2])
        # The vine hung over the drainpipe, so carry the wall up behind it.
        if side == 'r':
            for x, y in self.cells(mask & (XX <= 259) & (YY > 113 - (XX - 213) * .5) & (YY > 86)):
                self.day[y, x], self.night[y, x] = DAY[111, x], NIGHT[111, x]
        return ink == 1

    def buds(self, twigs, colours, chance):
        for x, y in self.cells(twigs):
            if self.rng.random() < chance:
                c = self.rng.choice(colours)
                self.put(x, y, c)
                if x + 1 < W and not OPAQUE[y, x + 1] or TREE_L[y, min(x + 1, W - 1)] or TREE_R[y, min(x + 1, W - 1)]:
                    self.put(x + 1, y, c)

    # Snow ---------------------------------------------------------------------

    def heap(self, mask, height, blocked=None, tones=SNOW, base=0, wobble=None):
        """Pile something on a surface: raise every pixel and shade the sides."""
        rough = noise(77, 3, 2) if wobble is None else wobble
        hh = np.where(mask, np.round(height).astype(int), 0)
        for y in range(H):
            for x in np.nonzero(mask[y])[0].tolist():
                h = int(hh[y, x])
                front = y + 1 >= H or not mask[y + 1, x] or hh[y + 1, x] < h
                for k in range(h + 1):
                    ty = y - k
                    if ty < 0 or (blocked is not None and blocked(x, y, ty)):
                        continue
                    step = h - hh[y + 1, x] if y + 1 < H and mask[y + 1, x] else 9
                    if k == h:
                        t = base + (rough[y, x] < .3) + (x + 1 < W and mask[y, x + 1] and hh[y, x + 1] > h)
                    else:
                        t = 1 if step <= 1 else 2 if k or not front else 3
                    self.tone(x, ty, tones, min(int(t), 3))

    def outline_snow(self):
        """White on a cream page needs an edge."""
        n = np.pad(self.snow.astype(int), 1)
        round_it = n[:-2, 1:-1] + n[2:, 1:-1] + n[1:-1, :-2] + n[1:-1, 2:]
        for x, y in self.cells(~self.snow & (round_it >= 3) & (self.day[..., :3].sum(axis=2) < 330) & (self.day[..., 3] > 0)):
            self.tone(x, y, SNOW, 2)                  # lone dark pixels left inside the snow
        air = np.pad(self.day[..., 3] == 0, 1, constant_values=True)
        air[1:-1, 1:-1] |= CLOUD & (self.day[..., :3] == DAY[..., :3]).all(axis=2)
        edge = air[:-2, 1:-1] | air[2:, 1:-1] | air[1:-1, :-2] | air[1:-1, 2:]
        for x, y in self.cells(self.snow & edge & (self.day[..., 3] > 0)):
            self.put(x, y, '8dadc6', '6a7aae')

    def roof_snow(self, depth, cover=1.0, seams=0.0, seed=5):
        patches = noise(seed, 13, 6) * .7 + noise(seed + 1, 5, 3) * .3
        above_seam = np.zeros((H, W))
        for k in range(1, 5):                         # snow settles against the seams first
            above_seam[:-k] = np.maximum(above_seam[:-k], SEAM[k:] * (.26 - k * .045))
        mask = ROOF & ((patches + above_seam) > 1 - cover) if cover < 1 else ROOF
        height = depth + (noise(seed + 2, 17, 9) - .5) * min(depth, 5) * .7
        height = np.maximum(height, 1 if depth >= 1 else 0)
        chimney_foot = np.where(XX < 209, 46 + (XX - 197) * .25, 48 - (XX - 209) * .4)

        def blocked(x, y, ty):
            return CHIMNEY[ty, x] and y <= chimney_foot[0, x]
        shade = noise(78, 4, 2)
        shade = np.where(LEFT_SLOPE, shade * .5, shade * .85 + .15)
        self.heap(mask, height, blocked, wobble=shade)
        if seams:                                     # courses still show through thin snow
            for x, y in self.cells(SEAM & mask & ~LEFT_SLOPE):
                if noise_seam[y, x] < seams:
                    self.tone(x, max(y - round(depth), 0), SNOW, 2)
        if depth >= 2:                                # a soft lip hanging over the rakes and the gutter
            lip = noise(seed + 9, 7, 60)
            for x in range(27, 274):
                ys = np.nonzero(ROOF[:, x])[0]
                if not len(ys):
                    continue
                y = int(ys.max())
                for k in range(1, 1 + int(lip[100, x] * depth * .75)):
                    if (x < 211 and k < 4) or x >= 211:
                        self.tone(x, y + k, SNOW, 3 if k >= int(lip[100, x] * depth * .75) else 2)
        self.restore(MAST & (YY < 50 - depth))
        if depth >= 1 or cover >= .5:                 # chimney cap, flue left open
            cap = poly((196, 20), (206, 16), (219, 19), (209, 23))
            flue = poly((203, 20), (207, 18), (213, 19), (209, 21))
            self.heap(cap & ~(flue if depth < 6 else np.zeros_like(cap)), np.full((H, W), min(depth * .6, 4)))
            if depth < 6:
                self.restore(flue)

    def ground_snow(self, depth, cover=1.0, path=False, seed=11):
        n = noise(seed, 15, 6) * .7 + noise(seed + 1, 5, 3) * .3
        mask = GROUND & (n > 1 - cover) if cover < 1 else GROUND.copy()
        height = depth * (.65 + .7 * noise(seed + 2, 16, 8))
        if path:                                      # the shovelled driveway
            left = 75 - (YY - 165) / .55
            right = 163 - (YY - 180) / .55
            edge = (noise(seed + 3, 7, 4) - .5) * 5
            inside = (XX > left + edge) & (XX < right + edge)
            mask &= ~inside
            near = np.minimum(np.abs(XX - left), np.abs(XX - right))
            height = height + np.where(near < 13, (13 - near) / 13 * depth * .8, 0)   # banks
            for x, y in self.cells(GROUND & inside & (noise(seed + 4, 6, 2) < .3)):
                self.tone(x, y, SNOW, 2 if (x + y) % 2 else 1)
        back = np.where(XX < 185, 160 + (XX - 50) * .21, 0)
        height = np.minimum(height, np.maximum(YY - back, 0) * .7)          # do not climb the floor
        for x, y in self.cells(LITTER | LITTER_AIR | SPECKS):
            if LITTER[y, x]:
                self.put(x, y, *(('dfd2ba', '8b5f52') if y > 172 else ('b8aaa3', '715159')))
            else:
                self.clear(x, y)

        def blocked(x, y, ty):
            return CAT[ty, x] or BIKE_BASE[ty, x] >= y
        self.heap(mask, height, blocked)

    def bush_snow(self, level):
        """Cap every clump, because snow lands on whatever faces up."""
        cap = noise(41, 4) * 2.6 + level * 1.9 - 1.2
        for mask in (BUSH_L, BUSH_R):
            self.recolour(mask, WINTER)
            run = np.zeros((H, W), int)
            for y in range(1, H):
                body = mask[y] & (CODE[y] != int('253342', 16))
                run[y] = np.where(body, run[y - 1] + 1, 0)
            lit = has('ccda60 94c854')
            for x, y in self.cells(mask & (run > 0)):
                if run[y, x] <= cap[y, x] or (lit[y, x] and level >= 1.5):
                    edge = run[y, x] + 1 > cap[y, x]
                    self.tone(x, y, SNOW, 2 if edge else 0 if run[y, x] > 1 and x % 5 else 1)
            if level >= 2:
                air = np.array(Image.fromarray(~OPAQUE).convert('L').filter(ImageFilter.MaxFilter(3)), bool)
                for x, y in self.cells(mask & air & has('253342') & (YY < (142 if mask is BUSH_L else 146))):
                    self.tone(x, y, SNOW, 2)
            top = mask & ~np.vstack([np.zeros((1, W), bool), mask[:-1]])
            for x, y in self.cells(top & (YY < 160)):
                rise = int(level) - 1
                for k in range(rise + 1):
                    if not (OPAQUE[y - k, x] and not mask[y - k, x]):
                        self.tone(x, y - k, SNOW, 1 if k < rise else 2)

    def ledge_snow(self, depth):
        """Window sill, lamps, handlebars, saddle and tyres."""
        for x in range(214, 248):
            y = round(146 - (x - 214) * .5)
            for k in range(depth):
                self.put(x, y - k - 1, *SNOW[0 if k else 1][:2])
        for x0, x1, y in [(44, 48, 91), (189, 193, 119), (243, 249, 139), (220, 231, 148), (207, 211, 140)]:
            for x in range(x0, x1 + 1):
                for k in range(max(1, depth - 1)):
                    self.put(x, y - k, *SNOW[1 if k == 0 else 0][:2])
        for cx, cy, r in [(219, 175, 13), (248, 161, 13)]:
            for a in range(-60, 61, 3):
                x, y = round(cx + r * .82 * math.sin(math.radians(a))), round(cy - r * math.cos(math.radians(a)))
                for k in range(max(1, depth - 1)):
                    self.put(x, y - k, *SNOW[0 if k else 1][:2])

    def icicles(self, longest, gap=5):
        spots = [(x, round(114 - (x - 213) * .5)) for x in range(214, 272, gap)]
        spots += [(x, round(78 + (x - 40) * .222)) for x in range(56, 196, gap + 3)]
        for x, y in spots:
            x += self.rng.randint(-1, 1)
            for k in range(self.rng.randint(2, longest)):
                self.put(x, y + k, *(('e4f3fa', 'a9bde0') if k < 2 else ('b5d6e6', '7f95c4')))
                if longest > 6 and k < 3:
                    self.put(x + 1, y + k, 'a3c8d5', '6783a4')

    # Ground cover -------------------------------------------------------------

    def leaves(self, mask, count, colours):
        spots = list(self.cells(mask))
        for x, y in self.rng.sample(spots, count):
            a, b = self.rng.choice(colours)
            warm = WARM[y, x]
            for px, py, c in [(x, y, a), (x + 1, y, a), (x, y + 1, b)]:
                if px < W and mask[min(py, H - 1), px] and not CAT[py, px]:
                    self.put(px, py, c, warm_dusk(c) if warm else None)

    def leaf_pile(self, cx, cy, rx, ry, height, palette):
        d = ((XX - cx) / rx) ** 2 + ((YY - cy) / ry) ** 2
        tones = [(c, dusk(c), warm_dusk(c)) for c in palette]
        speck = np.random.default_rng(cx).random((H, W))
        self.heap(d < 1, height * np.sqrt(np.clip(1 - d, 0, 1)) + speck * 1.4, tones=tones, wobble=speck)
        for x, y in self.cells((d < 1.9) & (d >= 1) & GROUND & (speck < .22)):
            self.tone(x, y, tones, int(speck[y, x] * 1000) % 3)

    def puddle(self, cx, cy, rx, ry):
        d = ((XX - cx - (YY - cy) * -.6) / rx) ** 2 + ((YY - cy - (XX - cx) * .2) / ry) ** 2 + (noise(cx, 6, 3) - .5) * .5
        for x, y in self.cells((d < 1) & PAVING):
            shine = (y - cy - (x - cx) * .2) < -ry * .15 and (x + 3 * y) % 11 < 6
            self.tone(x, y, WET, 1 if shine else 2 if d[y, x] > .78 else 0)

    def tidy(self):
        """Sweep the original fallen leaves off the driveway."""
        for x, y in self.cells(LITTER):
            self.put(x, y, *(('dfd2ba', '8b5f52') if y > 172 else ('b8aaa3', '715159')))
        for x, y in self.cells(LITTER_AIR):
            self.clear(x, y)

    def no_flowers(self):
        for x, y in self.cells(FLOWERS):
            self.put(x, y, '62a057', '2a4960')

    def sprite(self, art, x, y, colours):
        for j, row in enumerate(art.strip('\n').split('\n')):
            for i, ch in enumerate(row):
                if ch in colours:
                    c = colours[ch]
                    self.put(x + i, y + j, *(c if isinstance(c, tuple) else (c, None)))

    def no_birds(self):
        for x, y in self.cells(box(60, 10, 100, 28) & has('475576 657da1 383653') & ~ROOF):
            self.clear(x, y)

    # Decorations --------------------------------------------------------------

    def fairy_lights(self, bulbs=(('ff5a4a', 'ff6d5c'), ('ffd04a', 'ffe27a'), ('4fbf6a', '6fe08a'), ('4a9be0', '6fc0ff'))):
        line = [(x, 74 - (x - 28) * .345) for x in range(30, 116, 6)] + [(x, 45 + (x - 118) * .735) for x in range(120, 207, 6)]
        for i, (x, y) in enumerate(line):
            y = round(y) + 1
            day, night = bulbs[i % len(bulbs)]
            self.put(x, y - 1, '27243c', '131528')
            for px, py in [(x, y), (x, y + 1), (x + 1, y), (x + 1, y + 1)]:
                self.put(px, py, day, night)
            self.put(x, y, 'fff1c6', 'fffbe6')
            for px, py in [(x - 1, y), (x - 1, y + 1), (x + 2, y), (x + 2, y + 1), (x, y + 2), (x + 1, y + 2)]:
                a, b = self.night[py, px, :3].astype(int), np.array(rgb(night))
                self.night[py, px, :3] = (a * .62 + b * .38).astype(np.uint8)

    def wreath(self, cx, cy):
        for x in range(cx - 9, cx + 10):
            for y in range(cy - 9, cy + 10):
                r = math.hypot(x - cx, y - cy) + ((x * 7 + y * 13) % 5 - 2) * .22
                if 4.2 < r < 8.2:
                    c = '253342' if r > 7.5 or r < 4.7 else ['36765a', '2a5551', '62a057'][(x * 5 + y * 3) % 7 % 3]
                    self.put(x, y, c, {'253342': '15172c', '36765a': '2f5a5a', '2a5551': '234450', '62a057': '4a7f6a'}[c])
        for a in range(20, 360, 60):
            x, y = round(cx + 6 * math.cos(math.radians(a))), round(cy + 6 * math.sin(math.radians(a)))
            self.put(x, y, 'e0453a', 'ff7a5c')
        self.sprite(BOW, cx - 5, cy + 4, {'r': ('d63a35', 'b8424a'), 'd': ('97262f', '6a2a40'), 'h': ('ff7f6a', 'e8776a')})

    def toque(self, colour=('d63a35', 'c4504a'), dark=('97262f', '8a3a40')):
        self.sprite(TOQUE, 100, 163, {'r': colour, 'd': dark, 'w': ('fdf8ee', 'f4dfc4'), 's': ('d9cfc6', 'c9a58c'), 'k': ('27243c', '131528')})

    def party_hat(self, cone=('8a5bd0', '9a78d8'), dark=('5f3a9c', '64499c'), stripe=('3fc1b8', '6fd8cc')):
        self.sprite(PARTY_HAT, 100, 161, {'y': ('ffd04a', 'ffe27a'), 'p': cone, 'd': dark, 't': stripe, 'k': ('27243c', '131528')})

    def banner(self, x0, y0):
        """Gold letters on navy, sloping with the boards of the gable."""
        rows = BANNER.strip('\n').split('\n')
        wide, tall = len(rows[0]) + 6, len(rows) + 6
        for i in range(wide):
            drop = round(i * .222)
            for j in range(tall):
                edge = i in (0, wide - 1) or j in (0, tall - 1)
                ink = 3 <= i < wide - 3 and 3 <= j < tall - 3 and rows[j - 3][i - 3] == '#'
                self.put(x0 + i, y0 + j + drop, *(('ffd97a', 'ffe9a8') if ink else ('e0a03a', 'd9a04e') if edge else ('2f2b57', '221f45')))
            self.put(x0 + i, y0 + tall + drop, 'd08a48', 'a8623f')          # its shadow on the boards

    def confetti(self, mask, count):
        spots = list(self.cells(mask & ~CAT & ~BIKE))
        for x, y in self.rng.sample(spots, count):
            self.put(x, y, *self.rng.choice(PARTY))
            if self.rng.random() < .4 and x + 1 < W and mask[y, x + 1] and not CAT[y, x + 1]:
                self.put(x + 1, y, *self.rng.choice(PARTY))

    def firework(self, cx, cy, radius, rays, tones, seed=1):
        """A burst behind the house and trees. Tones run from the core to the tips."""
        rng = random.Random(seed)
        sky = (self.day[..., 3] == 0) | (CLOUD & (self.day[..., :3] == DAY[..., :3]).all(axis=2))
        for n in range(rays):
            angle = 2 * math.pi * (n + rng.uniform(-.18, .18)) / rays
            reach = radius * (1 if n % 2 else .72) * rng.uniform(.92, 1.06)
            for k in range(rng.randint(2, 5), round(reach) + 1):
                far = k / reach
                if .5 < far < .86 and k % 3 == 0:                           # the trail breaks up into sparks
                    continue
                x = round(cx + k * math.cos(angle))
                y = round(cy + k * math.sin(angle) + far * far * radius * .13)          # and starts to fall
                tip = far > .9
                for px, py in [(x, y), (x + 1, y)] if tip and n % 2 else [(x, y)]:
                    if 0 <= px < W and 0 <= py < H and sky[py, px]:
                        self.put(px, py, *tones[0 if k < 5 else 3 if tip else 1 if far < .55 else 2])

    # Dark mode only, so the toggle has something to reveal.

    def sky(self):
        return self.day[..., 3] == 0

    def moon(self, cx, cy, r):
        d = np.hypot(XX - cx, YY - cy)
        craters = noise(63, 6, 5)
        for x, y in self.cells((d < r) & self.sky()):
            c = 'cfa765' if d[y, x] > r - 1 else 'e6c67e' if craters[y, x] > .62 or x - cx + y - cy > r * .95 else 'fbe6a8'
            self.night[y, x] = (*rgb(c), 255)

    def night_sprite(self, art, x, y, colours):
        for j, row in enumerate(art.strip('\n').split('\n')):
            for i, ch in enumerate(row):
                if ch in colours and 0 <= x + i < W and 0 <= y + j < H and self.sky()[y + j, x + i]:
                    self.night[y + j, x + i] = (*rgb(colours[ch]), 255)

    def glow(self, cx, cy, r, colour='ff9a3c'):
        """Light on the ground around a lantern, in three flat steps."""
        d = np.hypot(XX - cx, (YY - cy) * 1.7)
        for edge in (r, r * .7, r * .4):
            lit = (d < edge) & GROUND
            self.night[lit, :3] = (self.night[lit, :3] * .84 + np.array(rgb(colour)) * .16).astype(np.uint8)

    # Special days -------------------------------------------------------------

    def cobweb(self, x0, y0, dx, size):
        """A web in a corner. dx is the way it spreads."""
        for spoke in (0, 22, 45, 68, 90):
            for k in range(size):
                self.put(round(x0 + dx * k * math.cos(math.radians(spoke))), round(y0 + k * math.sin(math.radians(spoke))), 'c9c4d2', '8d88ae')
        for ring in range(4, size, 4):
            for a in range(0, 91, 4):
                r = ring - 1.2 * abs(math.sin(math.radians(a * 4)))
                self.put(round(x0 + dx * r * math.cos(math.radians(a))), round(y0 + r * math.sin(math.radians(a))), 'c9c4d2', '8d88ae')

    def bunting(self, colours):
        """Pennants along the eaves."""
        for side in (1, -1):
            for n in range(11):
                x = 117 - 8 * n - 7 if side > 0 else 121 + 8 * n
                day = colours[n % len(colours)]
                for i in range(5):
                    y = round(74 - (x + i - 28) * .345 if side > 0 else 45 + (x + i - 118) * .735) + 2
                    for j in range(6 - 2 * abs(i - 2)):
                        self.put(x + i, y + j, *day)

    def heart_garland(self):
        for n in range(3):                            # three swags across the gable
            for i in range(31):
                x = 68 + n * 30 + i
                y = round(66 + (x - 68) * .222 + 5 * math.sin(math.pi * i / 30))
                self.put(x, y, 'a4604e', '7a3d4c')
                if i in (5, 15, 25):
                    self.sprite(HEART, x - 3, y + 1, HEART_RED if (n * 3 + i // 10) % 2 == 0 else HEART_PINK)

    def heart_in_snow(self, cx, cy, size):
        """Someone has been up on the roof."""
        for a in range(0, 360, 2):
            t = math.radians(a)
            u = 16 * math.sin(t) ** 3 / 16 * size
            v = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16 * size
            x, y = round(cx + u + v * .45), round(cy + v * .72 - u * .1)
            for px, py, c in [(x, y, ('f08aa8', 'c77fb4')), (x + 1, y, ('f08aa8', 'c77fb4')), (x, y + 1, ('d9638c', '9a5a9c'))]:
                self.put(px, py, *c)

    def present(self, x, y, paper, dark, ribbon):
        self.sprite(PRESENT, x, y, {'p': paper, 'd': dark, 'y': ribbon, 'k': ('27243c', '131528')})

    def christmas_tree(self, cx, top):
        rng = random.Random(12)
        baubles = [('e0453a', 'ff7a5c'), ('ffd04a', 'ffe27a'), ('4a9be0', '6fc0ff'), ('f4f0ff', 'fff6e0')]
        half = [0, 1, 2, 3, 4, 2, 3, 4, 5, 6, 7, 4, 5, 6, 7, 8, 9, 10, 6, 7, 8, 9, 10, 11, 12]
        for j, w in enumerate(half):
            foot = j + 1 == len(half) or half[j + 1] < w
            for i in range(-w, w + 1):
                if foot and (i + j) % 3 == 0:
                    continue                          # ragged ends to the branches
                edge = abs(i) == w or foot
                c = ('253342', '15172c') if edge else ('2a5551', '234450') if i > w * .3 else ('62a057', '4a7f6a') if i < -w * .35 else ('36765a', '2f5a5a')
                self.put(cx + i, top + j, *c)
            if j > 2 and w > 2 and not foot:
                self.put(cx + rng.randint(1 - w, w - 1), top + j, *rng.choice(baubles))
        for j in range(4):
            for i in range(-1, 2):
                self.put(cx + i, top + len(half) + j, *(('8f3b38', '55304a') if i < 1 else ('5b3a40', '3a2541')))
        self.sprite('..y..\n.yyy.\nyywyy\n.yyy.\n.y.y.', cx - 2, top - 4, {'y': ('f2b93c', 'ffe27a'), 'w': ('fffbce', 'fffbe6')})


def warm_dusk(c):
    r, g, b = rgb(c)
    return '%02x%02x%02x' % (int(r * .68 + 8), int(g * .55 + 8), int(b * .5 + 22))


noise_seam = noise(90, 9, 5)

WINTER = '7fa08a 5f8d76 4a7a68 335f58 26484c 1f2e3e'.split()
FRESH = 'e6f08a b8e06a 86c45c 4f9a5c 357060 253f45'.split()
BLOSSOM = 'fff3f4 ffdce5 f9bacd e08fb0 b1648f 5e3553'.split()
LATE_SUMMER = 'ddd268 a9bd50 74974e 4a724d 30564e 253342'.split()
YELLOW = 'fff09a ffdf62 f2b93c cf8a35 93603a 4a2f38'.split()
ORANGE = 'ffd568 ffb045 ee8434 c95a32 8f3b38 4a2236'.split()
RED = 'ffb062 f47a45 d94a3a a93238 742a3a 401d33'.split()
OLIVE = 'c9bb62 a39f50 7d8449 5a6a48 424f48 2a3340'.split()
DRY = 'd9c26e c0a75a a08c50 7d7048 5c5546 37343f'.split()
MARCH_GRASS = 'c4bd72 a3a45c 85904f 6d7a4c 525f48 33404a'.split()
LEAF_LITTER = [('ee8434', 'a93238'), ('ffb045', 'c95a32'), ('d94a3a', '8f3b38'), ('f2b93c', 'cf8a35')]

BOW = '''
.rr...rr..
rhdr.rhdr.
rrrddrrrr.
.rr.dd.rr.
...rd.dr..
..rr...rr.
'''
TOQUE = '''
....ww...
...wwww..
....ws...
..krrrrk.
.krrrrrdk
.rrrrrrdd
kwwwwwwws
.sswswsss
'''
SNOWMAN = '''
.....HHHHHH.....
.....HHHHHH.....
.....HHHHHH.....
.....rrrrrr.....
...HHHHHHHHHH...
....ohhhhhmo....
...ohhhhhhhmo...
...ohkhhkhhmo...
...ohhhcchhmo...
...ohhhcccccc...
...ohkhhhkhmo...
....ohkkkhmo....
...rrrrrrrrrr...
b..oRRrrrrrRo..b
.b.hhhhhRrhmmob.
..bhhhhhRrhhmbo.
.ohbhhhkhrhhmmmo
.ohhhhhhhhhhhmmo
.ohhhhhkhhhhhmmo
.ohhhhhhhhhhmmmo
ohhhhhhhhhhhhmmo
ohhhhhhhhhhhhmmm
ohhhhhhhhhhhmmmm
ohhhhhhhhhhhmmmo
.ohhhhhhhhhmmmo.
.oohhhhhhmmmmoo.
...oommmmmmoo...
'''
SNOWMAN_MELTED = '''
......HHHHHH....
......HHHHHH....
.....rrrrrr.....
...HHHHHHHHHH...
...ohhhhhhhmo...
..ohkhhkhhhmmo..
..ohhhhccchhmo..
.ohhhhhhhhhhmmo.
.rrRrrrhhhhhmmmo
ohhhhRrrrhhhhmmo
ohhhhhhhrrhhmmmm
oohhhhhhhhhmmmoo
..oooommmmmooo..
'''
SNOWMAN_INK = {'k': ('27243c', '131528'), 'H': ('5b6b90', '3a466e'), 'c': ('f58a35', 'd07a4a'), 'h': ('f6fafc', 'a9b4d6'), 'm': ('cfe0eb', '7283b2'), 'o': ('9dbad0', '4c5b90'),
               'r': ('d63a35', '9a3d50'), 'R': ('97262f', '6a2a40'), 'b': ('6e3a3a', '3a2541')}
PUMPKIN = '''
.....gg.....
......g.....
..kkddgddkk.
.kaaobabodrk
kaaobaaboodr
kaoobaaboodr
kaoobaaboorr
kaoobaaboorr
.koobaobodrk
..kkrrrrkkk.
'''
JACK = '''
......gg......
.....gg.......
..kkkddgddkkk.
.kaaobaaabodrk
kaaobaaaaboodr
kaoYbaaaaYoodr
kaYYYaaaYYYodr
kaoobaYaaboodr
kaYobaaaabYorr
kaYYYYaYYYYorr
.koYYYYYYYoork
.kkoobaabodrk.
...kkrrrrkk...
'''
PUMPKIN_INK = {'k': ('5a2436', '2a1b38'), 'a': ('ffa84a', 'c9744c'), 'o': ('ee8434', 'a85a48'), 'b': ('d5662c', '8f4644'),
               'd': ('c4552c', '7c3c44'), 'r': ('973b33', '55304a'), 'g': ('4c7a4c', '335058'), 'Y': ('5a2436', 'ffe27a')}
FLAG = '''
rrrrrwwwwwwwwwwwrrrrr
rrrrrwwwwwrwwwwwrrrrr
rrrrrwwwwrrrwwwwrrrrr
rrrrrwwrwrrrwrwwrrrrr
rrrrrwrrrrrrrrrwrrrrr
rrrrrwwrrrrrrrwwrrrrr
rrrrrwwwrrrrrwwwrrrrr
rrrrrwwwwwrwwwwwrrrrr
rrrrrwwwwwrwwwwwrrrrr
rrrrrwwwwwwwwwwwrrrrr
'''
SUNFLOWER = '''
...y.y.y...
.y.yyyyy.y.
..yyoooyy..
yyyobbboyyy
.yobbdbboy.
yyobdddboyy
.yobbdbboy.
yyyobbboyyo
..yyoooyo..
.y.yyyoo.y.
...y.y.o...
'''
TULIP = '''
c.c.c
ccchc
ccccd
.ccd.
..g..
g.g..
gg.gg
.ggg.
..g..
'''

PARTY_HAT = '''
....y....
...yyy...
....y....
....p....
...ppd...
...ytt...
..ppppd..
..tyypd..
.ppppytd.
.kkkkkkk.
'''
BANNER = '''
......#.#.###.###.###.#.#.......
......#.#.#.#.#.#.#.#.#.#.......
......###.###.###.###..#........
......#.#.#.#.#...#....#........
......#.#.#.#.#...#....#........
................................
................................
#..#.###.#...#..#.#.###.###.###.
##.#.#...#...#..#.#.#...#.#.#.#.
#.##.##..#.#.#...#..##..###.##..
#..#.#...##.##...#..#...#.#.#.#.
#..#.###.#...#...#..###.#.#.#.#.
'''
CHAMPAGNE = '''
.......yy.............
.......yy.............
......kyyk............
......kggk............
......kghk............
.....kgghgk...........
.....kgghgk...........
..iikgggggkii.........
.sssssssssssss........
smwwmmmmmmmmdds.......
.smwmmmmmmmmdk.k.k.k.k
.smwmmmmmmmmdk.kbk.kbk
.smwmmmmmmmmdk.kbk.kbk
..smwmmmmmmdk..kbk.kbk
..smwmmmmmmdk...k...k.
...ksmmmmddk....k...k.
....kkkkkkk....kkk.kkk
'''
CHAMPAGNE_INK = {'y': ('ffcf4a', 'e8b85a'), 'k': ('27243c', '131528'), 'g': ('36765a', '2f5a5a'), 'h': ('94c854', '6fa080'),
                 'i': ('e4f3fa', 'b9c8ea'), 's': ('8aa0b8', '7a86b4'), 'm': ('b9cbd8', '6a6f9c'), 'w': ('8dadc6', 'c3cdec'),
                 'd': ('657da1', '454a78'), 'b': ('f2b93c', 'ffd97a')}
PARTY = [('e8453c', 'ff7a6a'), ('f2b93c', 'ffe27a'), ('2fa8a0', '6fe0d0'), ('8a5bd0', 'b494ff'), ('ee6aa0', 'ff9cc4')]
# Fireworks, core to tips. Deeper by day, to show up on the cream page.
GOLD = [('ffb545', 'fffbe6'), ('f0a030', 'ffe27a'), ('e08a2c', 'f2b04a'), ('d0651f', 'ffd97a')]
RUBY = [('ff8a5a', 'fff1e0'), ('f0584a', 'ff9a86'), ('dc3f48', 'e85a62'), ('b92a4a', 'ff8a7a')]
TEAL = [('6fd0c0', 'f0fffb'), ('38b0a8', '8af0e0'), ('2a96a0', '46b4b8'), ('1f7488', '8af0e0')]
SILVER = [('f0584a', 'ffffff'), ('ee8a80', 'fff1e0'), ('dc6a68', 'c9b8c4'), ('c84a50', 'fff6ea')]
VIOLET = [('c09af0', 'fbf3ff'), ('9a6fd8', 'cdb0ff'), ('8050c4', '8f6ad8'), ('6238a4', 'd0b4ff')]

HEART = '''
.cc.cc.
chccccd
ccccccd
.ccccd.
..ccd..
...d...
'''
HEART_RED = {'c': ('e0453a', 'c8454e'), 'h': ('ffb0a0', 'ff9a86'), 'd': ('a92e38', '7e2c44')}
HEART_PINK = {'c': ('f58ab0', 'd97a98'), 'h': ('ffe0ea', 'ffc0cc'), 'd': ('c45a88', '96507a')}
ROSE = '''
.rRr.
rRrrd
rrRrd
.rdd.
..g..
gg...
..gg.
..g..
..g..
'''
ROSE_INK = {'r': ('e0353f', 'd8485a'), 'R': ('ff8a80', 'ff8a90'), 'd': ('97262f', '7e2c44'), 'g': ('62a057', '5f9a72')}
CHOCOLATES = '''
..kkk...kkk..
.krrrk.krrrk.
krhrrrkrrrrdk
krrrrryrrrrdk
krrryyyyyrrdk
.krrrryrrrdk.
..krryrrydk..
...krrrrdk...
....krrdk....
.....kdk.....
......k......
'''
CHOCOLATES_INK = {'k': ('5a1f33', '2a1430'), 'r': ('d63a4a', 'b8424e'), 'h': ('ffb0a0', 'f49a90'), 'd': ('97262f', '7a2c44'), 'y': ('ffd97a', 'f0b860')}
WITCH_HAT = '''
......kkk..
.....kppk..
....kppk...
....kppdk..
...kpppdk..
...kooyok..
.kkkkkkkkk.
kpppppppddk
.kkkkkkkkk.
'''
WITCH_HAT_INK = {'k': ('3a2560', '3a2c6e'), 'p': ('8a5bd0', '9a78d8'), 'd': ('5f3a9c', '64499c'), 'o': ('ee8434', 'e88a48'), 'y': ('ffd04a', 'ffe27a')}
BAT = '''
b.........b
bb..b.b..bb
bbbbbbbbbbb
.bbbbbbbbb.
.b..bbb..b.
.....b.....
'''
SMALL_BAT = '''
b..b.b..b
bbbbbbbbb
.b.bbb.b.
....b....
'''
SPIDER = '''
.k..k.k..k.
k..k...k..k
k.k.kkk.k.k
.kkkkkkkkk.
...kkrkk...
.kkkrkrkkk.
k..kkkkk..k
k.k.kkk.k.k
..k.....k..
'''
GHOST = '''
...wwww...
..wwwwwm..
.wwwwwwwm.
.wkkwkkwm.
.wkkwkkwm.
wwwwwwwwwm
.wwwkkwwm.
.wwwkkwwm.
.wwwwwwwm.
.wwwwwwwm.
.wmwwmwwm.
..m..m..m.
'''
SMALL_FLAG = '''
srrwwwrr
srrwrwrr
srrrrrrr
srrwrwrr
srrwwwrr
s.......
s.......
s.......
s.......
s.......
'''
PRESENT = '''
..yy.yy...
.y..y..y..
kkkkykkkkk
kpppypppdk
kpppypppdk
kyyyyyyyyk
kpppypppdk
kpppypppdk
kkkkkkkkkk
'''
SLEIGH = '''
.....rrw..........
....rrr...........
....wffw..........
.bb.fwww..........
bbbbrwwr..........
bbbrrrrrrrr.......
bbrrrrrr.........y
rrrrrrrr.......rr.
yrrrrrrrrrrrrrry..
.yyyyyyyyyyyyyy...
..m....m....m...m.
mmmmmmmmmmmmmmmm..
'''
REINDEER = '''
.......h.h..
........hhh.
.........nn.
.........nnR
w.nnnnnnnn..
.nnnnnnnn...
.nnnnnnn....
.n.n..n.n...
n..n...n.n..
'''
SLEIGH_INK = {'r': 'e0453a', 'w': 'fff6e0', 'f': 'ffc79a', 'b': '8a5a40', 'y': 'e09a35', 'm': '6a3a48', 'h': 'f0d9a8', 'n': 'c08a58', 'R': 'ff5a4a'}


# --- The year -----------------------------------------------------------------

def bare_trees(s, snow=0):
    return s.bare('l', snow=snow) | s.bare('r', snow=snow)


def flurries(s):                                      # late November
    bare_trees(s, .45)
    s.tidy()
    s.recolour(GRASS, DRY)
    s.leaves(PAVING, 12, LEAF_LITTER)
    s.ground_snow(0, cover=.38)
    s.bush_snow(1)
    s.roof_snow(0, cover=.4)
    s.ledge_snow(1)


def december(s):
    bare_trees(s, .7)
    s.recolour(GRASS, DRY)
    s.ground_snow(1, cover=.6)
    s.bush_snow(1.6)
    s.roof_snow(1, cover=.62, seams=.6)
    s.ledge_snow(1)
    s.fairy_lights()
    s.wreath(117, 71)


def holiday_snow(s):
    bare_trees(s, .9)
    s.recolour(GRASS, DRY)
    s.ground_snow(2.2, path=True)
    s.bush_snow(2.2)
    s.roof_snow(3, seams=.45)
    s.ledge_snow(2)
    s.icicles(4, 7)
    s.fairy_lights()


def holidays(s):
    holiday_snow(s)
    s.wreath(117, 71)
    s.toque()


def christmas(s):                                     # December 24 and 25
    holidays(s)
    s.christmas_tree(166, 163)
    red, green, blue = (('d63a35', 'c4504a'), ('97262f', '7e2c44')), (('4f9a5c', '3f7466'), ('357060', '2a4f58')), (('4a9be0', '4f7fa8'), ('2b5b86', '35557f'))
    gold, white = ('ffd04a', 'ffe27a'), ('fdf8ee', 'f4dfc4')
    s.present(149, 184, *red, gold)
    s.present(174, 187, *blue, white)
    s.present(159, 191, *green, gold)
    s.present(131, 187, *green, white)
    s.present(119, 183, *red, white)
    s.no_birds()
    s.moon(26, 21, 15)
    s.night_sprite(SLEIGH, 17, 16, SLEIGH_INK)
    for i in range(3):
        s.night_sprite(REINDEER, 43 + i * 15, 13 - i * 4, {**SLEIGH_INK, 'R': SLEIGH_INK['R' if i == 2 else 'n']})


def new_year(s):                                      # December 31 and January 1
    holiday_snow(s)
    s.banner(98, 57)
    s.confetti(GROUND, 90)
    s.party_hat()
    s.sprite(CHAMPAGNE, 128, 178, CHAMPAGNE_INK)
    s.no_birds()
    s.firework(44, 22, 21, 22, GOLD, 1)
    s.firework(89, 13, 13, 16, TEAL, 2)
    s.firework(12, 47, 11, 14, VIOLET, 3)
    s.firework(249, 15, 15, 18, RUBY, 4)
    s.firework(284, 27, 13, 16, GOLD, 5)


def january(s):
    bare_trees(s, .95)
    s.recolour(GRASS, DRY)
    s.ground_snow(3.6, path=True)
    s.bush_snow(2.9)
    s.roof_snow(5)
    s.ledge_snow(2)
    s.icicles(7)
    s.sprite(SNOWMAN, 160, 171, SNOWMAN_INK)
    s.toque()


def february(s):
    bare_trees(s, 1.1)
    s.recolour(GRASS, DRY)
    s.ground_snow(6, path=True)
    s.bush_snow(4)
    s.roof_snow(8)
    s.ledge_snow(3)
    s.icicles(12, 4)
    s.sprite(SNOWMAN, 160, 168, SNOWMAN_INK)
    s.toque(('3f86b8', '4f7fa8'), ('2b5b86', '35557f'))


def valentines(s):                                    # February 14
    february(s)
    s.heart_garland()
    s.heart_in_snow(196, 72, 13)
    s.sprite(ROSE, 173, 173, ROSE_INK)
    s.sprite(CHOCOLATES, 121, 184, CHOCOLATES_INK)
    s.toque(('ee6aa0', 'd0709a'), ('b1648f', '8a4a78'))


def thaw(s):                                          # early March
    bare_trees(s)
    s.recolour(GRASS, MARCH_GRASS)
    s.ground_snow(2, cover=.4)
    s.bush_snow(1)
    s.roof_snow(2, cover=.4)
    s.icicles(5, 9)
    s.puddle(62, 181, 13, 4)
    s.puddle(128, 191, 15, 4)
    s.sprite(SNOWMAN_MELTED, 160, 184, SNOWMAN_INK)


def early_spring(s):                                  # buds, crocuses and puddles
    twigs = bare_trees(s)
    s.tidy()
    s.buds(twigs, ['b8e06a', '86c45c', 'd9ec8a'], .16)
    s.no_flowers()
    s.recolour(BUSH_L | BUSH_R, FRESH, OLIVE, mix=noise(8, 7), split=.55)
    s.recolour(GRASS, FRESH, MARCH_GRASS, mix=noise(9, 9, 4), split=.45)
    s.puddle(62, 181, 14, 4)
    s.puddle(128, 191, 17, 5)
    s.puddle(163, 193, 7, 3)
    for x, y, c in [(192, 192, '9a6fd0'), (199, 195, 'f4f0ff'), (206, 192, '9a6fd0'), (213, 193, 'ffd04a'), (186, 196, 'ffd04a'),
                    (203, 198, 'b48be6'), (236, 180, '9a6fd0'), (264, 166, 'b48be6'), (276, 159, 'ffd04a'), (195, 198, 'b48be6')]:
        s.sprite('c.c\nccc\n.g.', x, y - 2, {'c': c, 'g': '4f9a5c'})


def blossom(s):                                       # when the High Park cherries are out
    s.tidy()
    s.no_flowers()
    s.recolour(TREE_L, BLOSSOM)
    s.recolour(TREE_R | BUSH_L | BUSH_R | GRASS, FRESH)
    s.leaves(PAVING & (XX < 120), 34, [('f9bacd', 'ffdce5'), ('ffdce5', 'f9bacd')])
    for x, y in [(75, 62), (3, 96), (13, 112), (66, 72)]:
        if not OPAQUE[y, x]:
            s.put(x, y, 'f9bacd'); s.put(x + 1, y, 'e08fb0')


def late_spring(s):                                   # tulips
    s.tidy()
    s.no_flowers()
    s.recolour(TREE_L | TREE_R | BUSH_L | BUSH_R | GRASS, FRESH)
    s.leaves(PAVING & (XX < 70), 7, [('f9bacd', 'ffdce5')])
    shades = [('e8453c', 'a92e38'), ('ffcf4a', 'e09a35'), ('f58ab0', 'c45a88'), ('fff3e6', 'e6c4b8')]
    row = [(6, 157), (14, 159), (22, 161), (30, 161), (38, 159), (45, 157), (262, 158), (270, 154), (278, 150)]
    for i, (x, y) in enumerate(row):
        c, d = shades[i % 4]
        s.sprite(TULIP, x, y - 1, {'c': c, 'd': d, 'h': 'ffe9dc', 'g': '4f9a5c'})


def july(s):                                          # Canada Day
    s.tidy()
    for j, row in enumerate(FLAG.strip().split('\n')):
        for i, ch in enumerate(row):
            wave = round(i * .24)
            x, y = 107 + i, 62 + j + wave
            shade = i % 7 == 6
            s.put(x, y, *({'r': ('b92a30', '86303f') if shade else ('dc3a38', 'a83c45'),
                           'w': ('e6dcd6', 'c49a80') if shade else ('fffaf2', 'e6bd98')}[ch]))
            if j == 0:
                s.put(x, y - 1, 'bb6952', '8c5360')
            if j == 9:
                s.put(x, y + 1, 'efa451', 'b8714e')


def canada_day(s):                                    # July 1
    july(s)
    red, white = ('dc3a38', 'c8454e'), ('fffaf2', 'f0d0b0')
    s.bunting([red, white])
    for x, y in [(8, 143), (22, 148), (36, 146), (262, 148), (274, 142)]:
        s.sprite(SMALL_FLAG, x, y, {'s': ('6e3a3a', '3a2541'), 'r': red, 'w': white})
    s.party_hat(red, ('97262f', '7e2c44'), white)
    s.no_birds()
    s.firework(80, 13, 14, 18, RUBY, 2)
    s.firework(18, 16, 14, 18, GOLD, 1)
    s.firework(50, 11, 9, 14, SILVER, 6)
    s.firework(108, 13, 9, 12, GOLD, 3)
    s.firework(236, 11, 12, 16, GOLD, 7)
    s.firework(276, 22, 16, 20, RUBY, 4)


def august(s):                                        # sunflowers and tired grass
    s.tidy()
    s.recolour(TREE_L | TREE_R | BUSH_L | BUSH_R, LATE_SUMMER)
    s.no_flowers()
    s.recolour(GRASS, DRY, LATE_SUMMER, mix=noise(9, 8, 4), split=.5)
    ink = {'y': ('ffd04a', 'b98a56'), 'o': ('ef9a34', '94603f'), 'b': ('7a4638', '4a2c42'), 'd': ('4e2c34', '2a1b38')}
    for x, y, foot in [(8, 124, 163), (21, 115, 166), (34, 129, 164), (262, 119, 163), (275, 128, 158)]:
        for k in range(y + 9, foot):
            s.put(x + 5, k, '4a724d'); s.put(x + 6, k, '30564e')
            if k % 9 == 4 and k > y + 11:
                for i in range(4):
                    s.put(x + 7 + i, k - i // 2, '74974e'); s.put(x + 4 - i, k + 2 - i // 2, 'a9bd50')
        s.sprite(SUNFLOWER, x, y, ink)


def september(s):                                     # the first turning leaves
    s.recolour(TREE_L, LATE_SUMMER, YELLOW, mix=noise(16, 9), split=.44)
    s.recolour(TREE_R, LATE_SUMMER, ORANGE, mix=noise(18, 9), split=.4)
    s.recolour(BUSH_L | BUSH_R | GRASS, LATE_SUMMER)
    s.restore(FLOWERS)
    s.leaves(PAVING, 12, LEAF_LITTER)


def october(s):                                       # full colour and pumpkins
    s.recolour(TREE_L, ORANGE, RED, mix=noise(16, 11), split=.42)
    s.recolour(TREE_R, YELLOW, ORANGE, mix=noise(18, 11), split=.45)
    s.no_flowers()
    s.recolour(BUSH_L, OLIVE, RED, mix=noise(20, 8), split=.42)
    s.recolour(BUSH_R, OLIVE, ORANGE, mix=noise(22, 8), split=.42)
    s.recolour(GRASS, OLIVE)
    s.leaves(PAVING | GRASS, 58, LEAF_LITTER)
    s.leaves(ROOF & (XX > 215), 9, LEAF_LITTER)
    s.leaves(ROOF & (XX < 95), 5, LEAF_LITTER)
    s.sprite(PUMPKIN, 176, 183, PUMPKIN_INK)
    s.sprite(JACK, 162, 184, PUMPKIN_INK)
    s.sprite(PUMPKIN, 50, 159, PUMPKIN_INK)


def halloween(s):                                     # October 30 and 31
    s.buds(s.bare('l'), ['ee8434', 'd94a3a', 'c95a32'], .22)
    s.buds(s.bare('r'), ['f2b93c', 'ee8434', 'cf8a35'], .22)
    s.no_flowers()
    s.recolour(BUSH_L, OLIVE, RED, mix=noise(20, 8), split=.42)
    s.recolour(BUSH_R, OLIVE, ORANGE, mix=noise(22, 8), split=.42)
    s.recolour(GRASS, OLIVE)
    s.leaves(PAVING | GRASS, 58, LEAF_LITTER)
    s.no_birds()
    s.fairy_lights((('ee8434', 'ffb04a'), ('8a5bd0', 'b494ff')))
    s.sprite(SPIDER, 112, 62, {'k': ('27243c', '131528'), 'r': ('e0453a', 'ff6d5c')})
    for y in range(47, 63):
        s.put(117, y, 'a4604e', '7a4a50')
    s.cobweb(58, 87, 1, 17)
    s.cobweb(182, 115, -1, 15)
    s.sprite(GHOST, 226, 112, {'w': ('f4f0ff', 'fff6e0'), 'm': ('c9c4dc', 'e0b890'), 'k': ('383653', '4a2c42')})
    for x, y in [(168, 192), (150, 197), (56, 169)]:
        s.glow(x, y, 21)
    s.sprite(PUMPKIN, 176, 183, PUMPKIN_INK)
    s.sprite(JACK, 162, 184, PUMPKIN_INK)
    s.sprite(JACK, 143, 189, PUMPKIN_INK)
    s.sprite(JACK, 49, 159, PUMPKIN_INK)
    s.sprite(WITCH_HAT, 99, 162, WITCH_HAT_INK)
    s.moon(42, 19, 14)
    bat = {'b': ('4a3a6e', '7a68b0')}
    s.sprite(BAT, 72, 8, bat)
    s.sprite(SMALL_BAT, 93, 20, bat)
    s.sprite(SMALL_BAT, 8, 6, bat)
    s.sprite(BAT, 236, 6, bat)
    s.sprite(SMALL_BAT, 262, 17, bat)
    s.sprite(BAT, 36, 17, {'b': ('4a3a6e', '2a2048')})


def november(s):                                      # mostly down, and raked up
    s.buds(s.bare('l'), ['ee8434', 'd94a3a', 'c95a32', 'ffb045'], .3)
    s.buds(s.bare('r'), ['f2b93c', 'ee8434', 'cf8a35', 'ffb045'], .3)
    s.no_flowers()
    s.recolour(BUSH_L | BUSH_R, OLIVE, DRY, mix=noise(20, 7), split=.45)
    s.recolour(GRASS, DRY, OLIVE, mix=noise(9, 8, 4), split=.5)
    s.leaves(PAVING | GRASS, 60, LEAF_LITTER)
    s.leaves(ROOF, 16, LEAF_LITTER)
    s.leaf_pile(57, 176, 17, 6, 11, ['ffb045', 'ee8434', 'c95a32', '8f3b38'])


SCENES = [january, february, thaw, early_spring, blossom, late_spring, july, august,
          september, october, november, flurries, december, holidays, new_year,
          valentines, canada_day, halloween, christmas]


def save(pixels, path):
    pixels = pixels.copy()
    pixels[pixels[..., 3] == 0] = 0
    im = Image.fromarray(pixels)
    colours = im.getcolors(256)
    if colours:                                       # an exact palette, so nothing is quantised
        table = sorted(c for _, c in colours)
        index = {c: i for i, c in enumerate(table)}
        flat = Image.new('P', im.size)
        flat.putdata([index[tuple(p)] for p in pixels.reshape(-1, 4).tolist()])
        flat.putpalette([v for c in table for v in c[:3]])
        flat.save(path, optimize=True, transparency=bytes(c[3] for c in table))
    else:
        im.save(path, optimize=True)


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    for paint in SCENES:
        scene = Scene()
        paint(scene)
        scene.outline_snow()
        name = paint.__name__.replace('_', '-')
        save(scene.day, OUT / f'{name}.png')
        save(scene.night, OUT / f'{name}-night.png')
        print(name)
