"""Deny Everything: The Cat on the Keyboard.

Procedural editorial-cartoon painting with Pillow, drawn at 2x and
downscaled to a smooth 1024x1024 PNG at /output/entry.png.

One close-up comic frame, no caption, no panels: an orange tabby is
caught sitting squarely on a keyboard. One paw is raised in a solemn
"wasn't me" oath while the other paw is *still* pressing a glowing
key, and the monitor behind it glows with the gibberish it just typed.
Wide side-eye, raised brows and a tiny flat mouth carry the denial;
the cat's face and the two contradictory paws must read at thumbnail
size.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2  # supersampling factor
W = 1024 * S
rng = random.Random(20261220)

# palette: deep teal night room, cyan screen glow, warm orange cat
WALL_T = (24, 52, 72)
WALL_B = (16, 36, 54)
DESK = (122, 78, 52)
DESK_D = (96, 58, 38)
DESK_L = (146, 98, 66)
BEZEL = (26, 30, 40)
BEZEL_L = (48, 56, 72)
SCREEN = (196, 240, 248)
SCREEN_D = (158, 220, 238)
CODE = (22, 92, 116)
CODE_HOT = (214, 64, 72)
KEY = (238, 240, 246)
KEY_D = (196, 202, 216)
KEY_SIDE = (150, 158, 178)
BOARD = (52, 58, 78)
BOARD_D = (34, 38, 54)
ORANGE = (240, 150, 62)
ORANGE_L = (252, 186, 104)
ORANGE_D = (206, 110, 38)
CREAM = (255, 238, 214)
INK = (62, 38, 28)
PINK = (246, 150, 160)
PINK_D = (222, 108, 126)
GOLD = (252, 205, 92)


def sc(box):
    return [v * S for v in box]


def pts(seq):
    return [(x * S, y * S) for x, y in seq]


class Painter:
    def __init__(self):
        self.img = Image.new("RGB", (W, W), WALL_B)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def rr(self, box, r, fill, outline=None, width=1):
        self.d.rounded_rectangle(sc(box), r * S, fill=fill,
                                 outline=outline, width=width * S)

    def el(self, box, fill, outline=None, width=1):
        self.d.ellipse(sc(box), fill=fill, outline=outline, width=width * S)

    def poly(self, seq, fill, outline=None, width=1):
        self.d.polygon(pts(seq), fill=fill, outline=outline, width=width * S)

    def line(self, seq, fill, width=3, joint="curve"):
        self.d.line(pts(seq), fill=fill, width=width * S, joint=joint)

    def arc(self, box, a0, a1, fill, width=3):
        self.d.arc(sc(box), a0, a1, fill=fill, width=width * S)

    def curve(self, p0, p1, p2, fill, width=3, steps=44):
        """Quadratic bezier as a smooth thick stroke."""
        seq = []
        for i in range(steps + 1):
            t = i / steps
            x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
            y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
            seq.append((x, y))
        self.line(seq, fill, width)
        # stamp discs along the stroke: PIL thick polylines leave wedge
        # gaps on the inside of tight bends, discs keep the limb solid
        r = width / 2
        for x, y in seq[::2]:
            self.el([x - r, y - r, x + r, y + r], fill)

    def font(self, size, mono=False):
        names = (("DejaVuSansMono-Bold.ttf", "DejaVuSansMono.ttf") if mono
                 else ("DejaVuSans-Bold.ttf", "DejaVuSans.ttf"))
        for name in names:
            try:
                return ImageFont.truetype(
                    "/usr/share/fonts/truetype/dejavu/" + name, size * S)
            except OSError:
                continue
        return ImageFont.load_default(size=size * S)

    def text(self, xy, s, size, fill=INK, anchor="mm", mono=False):
        self.d.text((xy[0] * S, xy[1] * S), s, font=self.font(size, mono),
                    fill=fill, anchor=anchor, align="center")

    def glow(self, box, color, blur=46):
        """Soft radial-ish glow layer composited under later art."""
        layer = Image.new("RGBA", (W, W), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.ellipse(sc(box), fill=color)
        layer = layer.filter(ImageFilter.GaussianBlur(blur * S))
        self.img.paste(Image.alpha_composite(
            self.img.convert("RGBA"), layer).convert("RGB"), (0, 0))
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def stripes(self, cx, cy, rx, ry, n, color, wdt=9, a0=-160, a1=-20):
        """Short tabby stripes fanning over an ellipse's upper arc."""
        for i in range(n):
            a = math.radians(a0 + (a1 - a0) * (i / max(1, n - 1)))
            x0 = cx + math.cos(a) * rx * 0.86
            y0 = cy + math.sin(a) * ry * 0.86
            x1 = cx + math.cos(a) * rx * 0.60
            y1 = cy + math.sin(a) * ry * 0.60
            self.curve((x0, y0), ((x0 + x1) / 2, (y0 + y1) / 2 - 6),
                       (x1, y1), color, wdt, steps=10)


def draw_monitor(p):
    """Glowing monitor filling the background, gibberish on screen."""
    p.glow([40, 20, 984, 640], (90, 200, 225, 120), 60)
    # stand
    p.poly([(452, 596), (572, 596), (606, 700), (418, 700)], BEZEL)
    p.rr([368, 688, 656, 724], 16, BEZEL_L)
    # bezel + screen
    p.rr([56, 44, 968, 612], 30, BEZEL)
    p.rr([56, 44, 968, 120], 30, BEZEL_L)
    p.rr([86, 76, 938, 578], 16, SCREEN)
    # screen gradient + scanline sheen
    for i in range(40):
        t = i / 39
        col = tuple(int(SCREEN[j] + (SCREEN_D[j] - SCREEN[j]) * t)
                    for j in range(3))
        p.d.rectangle(sc([86, 76 + i * 12.6, 938, 76 + (i + 1) * 12.6]),
                      fill=col)
    p.poly([(86, 578), (420, 76), (620, 76), (300, 578)],
           (255, 255, 255, 46))
    # editor chrome: traffic dots + a filename-ish bar (no real words)
    for i, c in enumerate([(240, 100, 100), (248, 196, 84), (110, 210, 140)]):
        p.el([112 + i * 44, 94, 140 + i * 44, 122], c)
    p.rr([268, 96, 520, 120], 12, (255, 255, 255, 150))
    # the evidence: keyboard-mash gibberish, big enough to read.
    # Top lines clear the cat's ears; side columns peek past its head.
    # two columns of mash flanking the cat's head, so the evidence
    # reads on both sides of the suspect
    left = ["asdf;;", "qwerty", "zzzzxx", ";;;;pp",
            "lkjhgf", "098765", "mnbvcx"]
    right = ["hjkl;;", "uiop[]", "cccczz", "ppoooo",
             "gfdsa!", "543210", "xz,,.."]
    for i, (lft, rgt) in enumerate(zip(left, right)):
        y = 168 + i * 58
        hot = CODE_HOT if i in (2, 6) else CODE
        p.text((118, y), lft, 44, hot, anchor="lm", mono=True)
        p.text((906, y), rgt, 44, hot, anchor="rm", mono=True)
    # blinking block cursor still hammering at the end of the mash
    p.rr([748, 540, 782, 572], 4, CODE_HOT)
    for x0, y in [(118, 306), (748, 306), (118, 538)]:
        seq = [(x0 + i * 14, y + (6 if i % 2 else -6)) for i in range(12)]
        p.line(seq, CODE_HOT, 5)
    # little "sent" plane / alert badge top-right of the screen
    p.el([846, 92, 916, 162], CODE_HOT, (255, 255, 255), 5)
    p.text((881, 128), "!", 52, (255, 255, 255), mono=True)


def draw_keyboard(p):
    """Perspective keyboard across the foreground; returns key grid info."""
    # board slab with a front lip
    p.poly([(96, 788), (928, 788), (984, 972), (40, 972)], BOARD_D)
    p.poly([(96, 788), (928, 788), (966, 940), (58, 940)], BOARD)
    p.line([(58, 940), (966, 940)], (110, 122, 152), 5)
    # key rows in perspective: each row wider and taller toward viewer
    rows = [  # (y_top, key_h, x_left, x_right, count)
        (800, 26, 128, 896, 14),
        (834, 30, 116, 908, 14),
        (872, 34, 102, 922, 13),
        (914, 0, 0, 0, 0),  # bottom row drawn specially (spacebar)
    ]
    labels = ["1234567890-=", "QWERTYUIOP[]", "ASDFGHJKL;'"]
    hot = (2, 8)  # row, col of the key still being pressed (under paw)
    hot_box = None
    for r, (y, h, xl, xr, n) in enumerate(rows[:3]):
        kw = (xr - xl) / n
        for c in range(n):
            x = xl + c * kw
            pressed = (r, c) == hot
            dy = 7 if pressed else 0
            if pressed:  # alarm halo so the live key glows past the paw
                p.rr([x - 9, y - 9, x + kw + 9, y + h + 14], 14,
                     (255, 196, 64, 150))
            fill = (255, 92, 92) if pressed else KEY
            side = (196, 52, 60) if pressed else KEY_SIDE
            p.rr([x + 3, y + 5 + dy, x + kw - 3, y + h + 5], 7, side)
            p.rr([x + 3, y + dy, x + kw - 3, y + h + dy], 7, fill,
                 (255, 220, 120) if pressed else KEY_D, 3 if pressed else 2)
            if r < len(labels) and c < len(labels[r]):
                p.text((x + kw / 2, y + h / 2 + dy + 1), labels[r][c], 17,
                       (255, 255, 255) if pressed else (96, 104, 124),
                       mono=True)
            if pressed:
                hot_box = (x + kw / 2, y + h / 2 + dy)
    # bottom row: modifiers + long spacebar the cat's belly rests near
    y, h = 914, 30
    for x, wdt, lab in [(88, 92, "ctrl"), (188, 76, "alt"),
                        (272, 480, ""), (760, 76, "alt"), (844, 92, "ctrl")]:
        p.rr([x, y + 5, x + wdt, y + h + 5], 8, KEY_SIDE)
        p.rr([x, y, x + wdt, y + h], 8, KEY, KEY_D, 2)
        if lab:
            p.text((x + wdt / 2, y + h / 2 + 1), lab, 16, (96, 104, 124),
                   mono=True)
    return hot_box


def draw_cat(p, hot):
    """The suspect: seated on the keys, denying everything."""
    cx = 512
    # tail curling around the right side of the keyboard, tip up
    p.curve((700, 800), (900, 830), (936, 700), ORANGE_D, 62)
    p.curve((700, 800), (900, 830), (936, 700), ORANGE, 50)
    p.curve((936, 700), (944, 640), (910, 596), ORANGE, 44)
    for t in (0.25, 0.5, 0.75):  # tail rings
        x = 700 + (936 - 700) * t
        y = 800 + (700 - 800) * t * t + 34 * math.sin(t * math.pi)
        p.arc([x - 30, y - 30, x + 30, y + 30], 300, 60, (224, 134, 54), 8)
    p.el([876, 556, 944, 624], CREAM)  # cream tail tip

    # haunches splayed on the keys + seated body
    p.el([300, 640, 500, 856], ORANGE)
    p.el([524, 640, 724, 856], ORANGE)
    p.poly([(356, 470), (668, 470), (716, 830), (308, 830)], ORANGE)
    p.el([308, 452, 716, 848], ORANGE)
    p.el([398, 540, 626, 842], CREAM)          # cream belly
    # hind feet poking out either side of the body, flat on the keys
    for fx in (306, 718):
        p.el([fx - 56, 802, fx + 56, 870], ORANGE_L, ORANGE_D, 4)
        for dx in (-28, 0, 28):  # short toe separations at the front
            p.line([(fx + dx, 838), (fx + dx, 860)], ORANGE_D, 5)

    # ---- head: huge, close-up, carries the joke
    # ears first (behind skull), tall triangles with pink inners
    for sgn in (-1, 1):
        bx = cx + sgn * 168
        tip = (cx + sgn * 236, 96)
        p.poly([(bx - sgn * 96, 300), tip, (bx + sgn * 108, 268)], ORANGE,
               ORANGE_D, 5)
        p.poly([(bx - sgn * 48, 272), (cx + sgn * 214, 148),
                (bx + sgn * 58, 246)], PINK)
        p.poly([(bx - sgn * 22, 256), (cx + sgn * 200, 176),
                (bx + sgn * 30, 238)], PINK_D)
    # skull: round with cheek fluff
    p.el([cx - 232, 168, cx + 232, 580], ORANGE)
    for sgn in (-1, 1):  # cheek tufts, short and soft
        for i in range(3):
            y = 438 + i * 40
            p.poly([(cx + sgn * 198, y), (cx + sgn * 242, y + 22),
                    (cx + sgn * 192, y + 46)], ORANGE)
    p.el([cx - 204, 196, cx + 204, 552], ORANGE_L)
    # cream muzzle / chin patch
    p.el([cx - 128, 404, cx + 128, 562], CREAM)
    # forehead 'M' tabby mark
    p.line([(cx - 52, 300), (cx - 26, 252), (cx, 294), (cx + 26, 252),
            (cx + 52, 300)], ORANGE_D, 10)

    # ---- the denial face
    # raised innocent brows, arched high
    p.curve((cx - 168, 318), (cx - 108, 282), (cx - 44, 310), ORANGE_D, 11)
    p.curve((cx + 44, 310), (cx + 108, 282), (cx + 168, 318), ORANGE_D, 11)
    # huge round eyes, pupils slid hard sideways (away from the screen
    # evidence, toward the viewer-left) and shrunk: caught!
    for sgn in (-1, 1):
        ex, ey = cx + sgn * 104, 382
        p.el([ex - 62, ey - 66, ex + 62, ey + 66], (255, 255, 255), INK, 6)
        ix, iy = ex - 30, ey - 8          # iris shoved to the side
        p.el([ix - 34, iy - 40, ix + 34, iy + 40], (70, 168, 120))
        p.el([ix - 15, iy - 30, ix + 15, iy + 30], (30, 26, 24))
        p.el([ix - 20, iy - 34, ix + 2, iy - 12], (255, 255, 255))
        p.el([ix + 8, iy + 12, ix + 22, iy + 26], (255, 255, 255, 220))
        p.arc([ex - 62, ey - 66, ex + 62, ey + 66], 180, 360, INK, 8)
    # nose + tiny flat 'not me' mouth, slightly open in protest
    p.poly([(cx - 26, 452), (cx + 26, 452), (cx, 482)], PINK_D, INK, 4)
    p.curve((cx, 482), (cx, 496), (cx - 4, 504), INK, 5)
    p.el([cx - 17, 502, cx + 17, 536], (120, 52, 56), INK, 4)  # small 'o'
    p.el([cx - 10, 520, cx + 10, 534], PINK)
    p.curve((cx - 86, 500), (cx - 52, 522), (cx - 20, 514), INK, 5)
    p.curve((cx + 20, 514), (cx + 52, 522), (cx + 86, 500), INK, 5)
    # blush of the falsely accused + whiskers splayed in alarm
    p.el([cx - 206, 452, cx - 128, 500], (248, 150, 140, 140))
    p.el([cx + 128, 452, cx + 206, 500], (248, 150, 140, 140))
    for sgn in (-1, 1):
        for i, dy in enumerate((-26, 0, 26)):
            p.curve((cx + sgn * 84, 478 + dy // 2),
                    (cx + sgn * 190, 466 + dy),
                    (cx + sgn * 292, 452 + dy * 2), (255, 252, 244), 5)
    # sweat drop flying off: the panic behind the innocence
    p.poly([(cx + 238, 252), (cx + 264, 306), (cx + 212, 306)],
           (140, 220, 248), (90, 180, 220), 4)
    p.el([cx + 210, 288, cx + 266, 344], (140, 220, 248), (90, 180, 220), 4)
    p.el([cx + 224, 300, cx + 244, 326], (230, 250, 255))

    # tilted halo: butter wouldn't melt
    halo = Image.new("RGBA", (300 * S, 110 * S), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    hd.ellipse([8 * S, 24 * S, 292 * S, 94 * S], outline=GOLD + (235,),
               width=14 * S)
    hd.ellipse([8 * S, 20 * S, 292 * S, 88 * S],
               outline=(255, 232, 150, 235), width=6 * S)
    halo = halo.rotate(10, resample=Image.BICUBIC, expand=True)
    p.img.paste(halo, (int((cx - 158) * S), int(52 * S)), halo)
    p.d = ImageDraw.Draw(p.img, "RGBA")
    for sx, sy in [(cx - 196, 128), (cx + 210, 104)]:
        p.poly([(sx, sy - 17), (sx + 5, sy - 5), (sx + 17, sy), (sx + 5, sy + 5),
                (sx, sy + 17), (sx - 5, sy + 5), (sx - 17, sy),
                (sx - 5, sy - 5)], GOLD)

    # ---- left foreleg raised in a solemn oath, pad to viewer
    p.curve((392, 640), (268, 600), (222, 470), ORANGE_D, 76)
    p.curve((392, 640), (268, 600), (222, 470), ORANGE, 62)
    p.el([158, 356, 286, 484], ORANGE_L, ORANGE_D, 5)     # raised paw
    p.el([192, 420, 252, 468], PINK)                      # main pad
    for dx, dy in [(-42, -6), (-15, -26), (15, -26), (42, -6)]:
        p.el([222 + dx - 15, 404 + dy - 17, 222 + dx + 15, 404 + dy + 17],
             PINK, PINK_D, 3)
    for a in (200, 235, 270):  # oath motion arcs
        rad = math.radians(a)
        x0, y0 = 222 + math.cos(rad) * 96, 420 + math.sin(rad) * 96
        x1, y1 = 222 + math.cos(rad) * 122, 420 + math.sin(rad) * 122
        p.line([(x0, y0), (x1, y1)], GOLD, 6)

    # ---- right foreleg planted down, paw STILL pressing the hot key.
    # The paw sits left of the key's centre so the glowing red keycap
    # and its letter peek out from under the toes: caught in the act.
    hx, hy = hot
    px = hx - 74
    p.curve((656, 624), (664, 752), (px, hy - 34), ORANGE_D, 78)
    p.curve((656, 624), (664, 752), (px, hy - 34), ORANGE, 64)
    # paw squashed flat, toes spread over the key's left half
    p.el([px - 66, hy - 52, px + 66, hy + 40], ORANGE_L, ORANGE_D, 5)
    for dx in (-42, -14, 14, 42):
        p.el([px + dx - 16, hy + 8, px + dx + 16, hy + 44], ORANGE_L,
             ORANGE_D, 4)
        p.line([(px + dx, hy + 14), (px + dx, hy + 36)], ORANGE_D, 4)
    # impact starburst around the pressed key: it is happening NOW
    for a in range(0, 360, 36):
        rad = math.radians(a)
        if 190 < a < 350:
            continue  # upper rays would scratch across the belly
        x0, y0 = hx + math.cos(rad) * 88, hy + math.sin(rad) * 62
        x1, y1 = hx + math.cos(rad) * 118, hy + math.sin(rad) * 86
        p.line([(x0, y0), (x1, y1)], (255, 196, 64), 7)
    # two keycaps popped loose, flying off the board
    for kx, ky, rot, lab in [(806, 742, -18, "J"), (884, 806, 24, ";")]:
        cap = Image.new("RGBA", (76 * S, 76 * S), (0, 0, 0, 0))
        cd = ImageDraw.Draw(cap)
        cd.rounded_rectangle([4 * S, 10 * S, 72 * S, 72 * S], 12 * S,
                             fill=KEY_SIDE)
        cd.rounded_rectangle([4 * S, 4 * S, 72 * S, 64 * S], 12 * S,
                             fill=KEY, outline=KEY_D, width=3 * S)
        cd.text((38 * S, 36 * S), lab, font=p.font(34, mono=True),
                fill=(96, 104, 124), anchor="mm")
        cap = cap.rotate(rot, resample=Image.BICUBIC, expand=True)
        p.img.paste(cap, (int(kx * S), int(ky * S)), cap)
        p.d = ImageDraw.Draw(p.img, "RGBA")


def paint():
    p = Painter()
    # night-room wall gradient
    for i in range(64):
        t = i / 63
        col = tuple(int(WALL_T[j] + (WALL_B[j] - WALL_T[j]) * t)
                    for j in range(3))
        p.d.rectangle([0, i * 16 * S, W, (i + 1) * 16 * S], fill=col)
    # warm desk surface across the bottom
    p.poly([(0, 724), (1024, 724), (1024, 1024), (0, 1024)], DESK)
    p.line([(0, 724), (1024, 724)], DESK_L, 6)
    for x in range(-60, 1100, 170):
        p.line([(x, 730), (x - 46, 1024)], DESK_D, 4)
    p.glow([120, 640, 904, 1024], (255, 190, 110, 70), 70)
    # coffee mug shoved to the desk's left edge, puddle spreading:
    # collateral damage, drawn clear of the keyboard so it reads
    p.el([8, 792, 168, 840], (70, 44, 30, 190))
    p.rr([18, 688, 108, 796], 16, (232, 96, 96))
    p.rr([18, 688, 108, 720], 16, (248, 140, 140))
    p.arc([92, 706, 148, 772], -80, 80, (232, 96, 96), 12)
    p.el([30, 696, 96, 718], (92, 56, 36))

    draw_monitor(p)
    # soft shadow the cat casts on the desk / board
    p.el([250, 806, 790, 900], (0, 0, 0, 60))
    hot = draw_keyboard(p)
    draw_cat(p, hot)
    # foreground vignette to push the close-up feel
    p.glow([-260, -260, 1284, 760], (255, 255, 255, 26), 120)
    return p.img.resize((1024, 1024), Image.LANCZOS)


def main():
    out = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    img = paint()
    path = os.path.join(out, "entry.png")
    img.save(path, optimize=True)
    if os.path.getsize(path) > 1_048_576:  # gate: at most 1 MiB
        img.quantize(colors=256, method=Image.MEDIANCUT).save(
            path, optimize=True)
    print(path, img.size, os.path.getsize(path))


if __name__ == "__main__":
    main()
