"""Draw the world's worst alarm clock failing to wake an orange cat.

Pure PIL vector-style shapes, supersampled 2x then downscaled.
Writes entry.png (1024x1024, no text anywhere) to ENTRY_OUTPUT_DIR
or /output.
"""

import math
import os
from pathlib import Path

from PIL import Image, ImageDraw

S = 2  # supersample factor
W = H = 1024


def sc(points):
    return [(x * S, y * S) for x, y in points]


def ellipse(d, box, **kw):
    d.ellipse([v * S for v in box], **kw)


def line(d, points, fill, width):
    d.line(sc(points), fill=fill, width=width * S, joint="curve")


def arc(d, box, start, end, fill, width):
    d.arc([v * S for v in box], start, end, fill=fill, width=width * S)


def poly(d, points, **kw):
    d.polygon(sc(points), **kw)


def thick_curve(d, points, fill, width):
    """Smooth polyline through points (Catmull-Rom sampling)."""
    pts = [points[0]] + points + [points[-1]]
    smooth = []
    for i in range(len(pts) - 3):
        p0, p1, p2, p3 = pts[i : i + 4]
        for t in [j / 16 for j in range(16)]:
            t2, t3 = t * t, t * t * t
            x = 0.5 * (
                2 * p1[0]
                + (-p0[0] + p2[0]) * t
                + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3
            )
            y = 0.5 * (
                2 * p1[1]
                + (-p0[1] + p2[1]) * t
                + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3
            )
            smooth.append((x, y))
    smooth.append(points[-1])
    line(d, smooth, fill, width)
    r = width / 2
    for x, y in (smooth[0], smooth[-1]):
        ellipse(d, [x - r, y - r, x + r, y + r], fill=fill)


INK = (38, 34, 54)
WALL = (43, 52, 92)
FLOOR = (74, 58, 84)
RUG = (122, 74, 110)
RUG2 = (146, 92, 128)
CAT = (245, 150, 52)
CAT_DARK = (214, 110, 30)
CAT_LIGHT = (255, 196, 120)
CREAM = (255, 238, 205)
CLOCK = (226, 72, 72)
CLOCK_DARK = (178, 44, 52)
METAL = (196, 204, 220)
YELLOW = (255, 205, 66)
TEAL = (64, 190, 196)


def draw_room(d):
    d.rectangle([0, 0, W * S, 700 * S], fill=WALL)
    d.rectangle([0, 700 * S, W * S, H * S], fill=FLOOR)
    # window with moon, top right
    d.rounded_rectangle(
        [742 * S, 64 * S, 952 * S, 300 * S], radius=18 * S,
        fill=(24, 30, 64), outline=INK, width=8 * S,
    )
    ellipse(d, [858, 92, 922, 156], fill=(250, 240, 200))
    ellipse(d, [838, 84, 900, 146], fill=(24, 30, 64))
    for x, y in [(782, 110), (812, 196), (770, 252), (906, 228)]:
        ellipse(d, [x - 5, y - 5, x + 5, y + 5], fill=(255, 244, 190))
    line(d, [(847, 64), (847, 300)], INK, 7)
    # rug
    ellipse(d, [90, 742, 960, 968], fill=RUG, outline=INK, width=7)
    ellipse(d, [150, 776, 900, 938], fill=RUG2)
    ellipse(d, [226, 806, 826, 908], fill=RUG)


def draw_cat(d):
    # tail curling around the front
    thick_curve(
        d,
        [(858, 700), (920, 790), (860, 866), (730, 884), (640, 862)],
        CAT, 54,
    )
    for x, y in [(905, 800), (845, 862), (745, 882)]:
        thick_curve(d, [(x - 14, y - 22), (x + 6, y + 20)], CAT_DARK, 13)
    # big round sleeping body
    ellipse(d, [470, 520, 918, 884], fill=CAT, outline=INK, width=8)
    ellipse(d, [560, 680, 850, 872], fill=CAT_LIGHT)
    # back stripes
    for x in (600, 672, 744, 812):
        thick_curve(d, [(x, 540), (x - 8, 606)], CAT_DARK, 17)
    # hind paw sticking out
    ellipse(d, [790, 812, 922, 884], fill=CAT, outline=INK, width=7)
    for x in (852, 882):
        line(d, [(x, 828), (x, 856)], INK, 6)
    # head resting on the left side of the body, facing the clock
    # ears
    poly(d, [(452, 512), (470, 408), (548, 478)], fill=CAT, outline=INK, width=7)
    poly(d, [(596, 462), (668, 392), (680, 500)], fill=CAT, outline=INK, width=7)
    poly(d, [(472, 488), (482, 440), (520, 476)], fill=(250, 170, 170))
    poly(d, [(622, 462), (656, 424), (662, 478)], fill=(250, 170, 170))
    ellipse(d, [420, 452, 700, 716], fill=CAT, outline=INK, width=8)
    # forehead stripes
    for x in (516, 560, 604):
        thick_curve(d, [(x, 462), (x, 506)], CAT_DARK, 13)
    # muzzle
    ellipse(d, [492, 606, 628, 696], fill=CREAM)
    poly(d, [(546, 616), (576, 616), (561, 636)], fill=(232, 110, 130), outline=INK, width=4)
    arc(d, [522, 620, 562, 656], 15, 160, INK, 6)
    arc(d, [560, 620, 600, 656], 20, 165, INK, 6)
    # closed sleeping eyes (peaceful downward curves)
    arc(d, [462, 540, 528, 592], 20, 160, INK, 9)
    arc(d, [596, 540, 662, 592], 20, 160, INK, 9)
    # whiskers drooping
    for pts in [
        [(500, 636), (420, 652)],
        [(502, 656), (428, 688)],
        [(622, 636), (700, 648)],
        [(620, 656), (692, 686)],
    ]:
        line(d, pts, (255, 244, 220), 5)
    # front paw pressed over the near ear: not listening, face clear
    thick_curve(d, [(618, 712), (520, 700), (452, 620), (444, 540)], INK, 64)
    thick_curve(d, [(618, 712), (520, 700), (452, 620), (444, 540)], CAT, 52)
    ellipse(d, [402, 468, 494, 556], fill=CAT, outline=INK, width=7)
    for x in (432, 458):
        line(d, [(x, 488), (x - 4, 516)], INK, 6)
    # sleep bubbles rising clear of the megaphone blast
    for x, y, r in [(806, 446, 16), (852, 392, 24), (898, 330, 33)]:
        ellipse(
            d, [x - r, y - r, x + r, y + r],
            outline=(190, 214, 255), width=6,
        )


def draw_clock(d):
    cx, cy, r = 262, 520, 168
    # exhausted legs, one kicked out
    thick_curve(d, [(196, 662), (168, 772), (128, 806)], INK, 26)
    thick_curve(d, [(330, 662), (398, 748), (466, 742)], INK, 26)
    ellipse(d, [76, 792, 168, 838], fill=CLOCK_DARK, outline=INK, width=7)
    ellipse(d, [438, 716, 530, 762], fill=CLOCK_DARK, outline=INK, width=7)
    # drooping bells (too tired to ring properly)
    ellipse(d, [96, 318, 238, 420], fill=YELLOW, outline=INK, width=8)
    ellipse(d, [300, 300, 442, 402], fill=YELLOW, outline=INK, width=8)
    line(d, [(196, 392), (224, 440)], INK, 16)
    line(d, [(336, 384), (306, 436)], INK, 16)
    ellipse(d, [252, 322, 284, 354], fill=METAL, outline=INK, width=6)
    # wobble / ringing motion arcs around bells
    for box, a0, a1 in [
        ([64, 286, 270, 452], 130, 215),
        ([38, 262, 296, 476], 135, 210),
        ([272, 268, 478, 434], -35, 50),
        ([246, 244, 504, 458], -30, 45),
    ]:
        arc(d, box, a0, a1, YELLOW, 10)
    # body
    ellipse(d, [cx - r, cy - r, cx + r, cy + r], fill=CLOCK, outline=INK, width=9)
    ellipse(d, [cx - r + 30, cy - r + 30, cx + r - 30, cy + r - 30],
            fill=CREAM, outline=INK, width=6)
    # tick marks, no numerals
    for i in range(12):
        a = math.radians(i * 30)
        x1, y1 = cx + 108 * math.sin(a), cy - 108 * math.cos(a)
        x2, y2 = cx + 124 * math.sin(a), cy - 124 * math.cos(a)
        line(d, [(x1, y1), (x2, y2)], INK, 8 if i % 3 == 0 else 5)
    # hands pointing up, trembling double-exposure
    for dx in (-7, 7):
        line(d, [(cx + dx, cy), (cx + dx, cy - 96)], (150, 150, 170), 10)
    line(d, [(cx, cy), (cx, cy - 96)], INK, 13)
    line(d, [(cx, cy), (cx + 66, cy + 40)], INK, 11)
    ellipse(d, [cx - 13, cy - 13, cx + 13, cy + 13], fill=CLOCK_DARK, outline=INK, width=5)
    # strained squeezed-shut eyes above the hands
    line(d, [(cx - 86, cy - 66), (cx - 44, cy - 44)], INK, 10)
    line(d, [(cx - 86, cy - 44), (cx - 44, cy - 66)], INK, 10)
    line(d, [(cx + 44, cy - 66), (cx + 86, cy - 44)], INK, 10)
    line(d, [(cx + 44, cy - 44), (cx + 86, cy - 66)], INK, 10)
    # wide-open shouting mouth
    ellipse(d, [cx - 42, cy + 58, cx + 42, cy + 122], fill=(120, 30, 44), outline=INK, width=7)
    ellipse(d, [cx - 26, cy + 92, cx + 26, cy + 120], fill=(240, 120, 140))
    # sweat drops flying off
    for x, y in [(96, 470), (70, 548), (462, 300)]:
        poly(
            d,
            [(x, y - 26), (x - 15, y + 12), (x + 15, y + 12)],
            fill=TEAL, outline=INK, width=4,
        )
        ellipse(d, [x - 15, y - 2, x + 15, y + 24], fill=TEAL, outline=INK, width=4)
    # arm holding a megaphone aimed down at the cat's covered ear
    thick_curve(d, [(404, 540), (462, 478), (486, 428)], INK, 24)
    poly(
        d,
        [(468, 398), (586, 330), (612, 442), (492, 464)],
        fill=TEAL, outline=INK, width=8,
    )
    ellipse(d, [576, 322, 640, 450], fill=(140, 226, 232), outline=INK, width=8)
    ellipse(d, [594, 352, 628, 420], fill=(36, 110, 120))
    # sound arcs blasting from the megaphone, bouncing off the paw
    for box, a0, a1 in [
        ([626, 340, 716, 432], -55, 55),
        ([640, 316, 762, 456], -55, 55),
        ([654, 292, 808, 480], -55, 55),
    ]:
        arc(d, box, a0, a1, YELLOW, 12)
    # other arm shoving the cat's belly with all its might
    thick_curve(d, [(118, 580), (70, 676), (150, 756), (330, 792), (478, 788)], INK, 24)
    ellipse(d, [462, 756, 540, 820], fill=METAL, outline=INK, width=7)
    for x in (486, 508):
        line(d, [(x, 772), (x, 800)], INK, 6)


def main() -> None:
    img = Image.new("RGB", (W * S, H * S), WALL)
    d = ImageDraw.Draw(img)
    draw_room(d)
    draw_cat(d)
    draw_clock(d)
    img = img.resize((W, H), Image.LANCZOS)
    output_dir = Path(os.environ.get("ENTRY_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    img.save(output_dir / "entry.png", format="PNG", optimize=True)


if __name__ == "__main__":
    main()
