#!/usr/bin/env python3
"""Draw the Cutest Dog Picture Showdown entry, 100% programmatically.

A golden puppy portrait: big glossy eyes, one ear up and one flopped,
a small butterfly resting on its nose, warm sunset glow behind it.
Rendered at 2x and downscaled for clean edges. Deterministic: the same
bytes on every run (fixed palette, fixed geometry, no randomness).
"""

from PIL import Image, ImageDraw, ImageFilter

S = 2  # supersample factor
W, H = 1024 * S, 1024 * S


def sc(v):
    return int(v * S)


# Palette (1024-space values are scaled by S at draw time)
CREAM_TOP = (255, 243, 224, 255)
PEACH_BOT = (255, 222, 190, 255)
GLOW = (255, 232, 170, 255)
SAGE = (178, 198, 158, 255)
SAGE_DK = (150, 175, 132, 255)
FUR = (240, 192, 120, 255)
FUR_DK = (217, 164, 91, 255)
FUR_LT = (250, 214, 150, 255)
CREAM = (251, 235, 211, 255)
EAR_IN = (233, 183, 128, 255)
NOSE = (74, 52, 40, 255)
EYE = (58, 40, 30, 255)
MOUTH = (120, 84, 60, 255)
TONGUE = (240, 140, 150, 255)
TONGUE_DK = (228, 118, 130, 255)
BLUSH = (244, 150, 140, 110)
BFLY = (245, 162, 92, 255)
BFLY_DK = (214, 120, 52, 255)
BFLY_BODY = (90, 62, 44, 255)


def ellipse(d, box, **kw):
    d.ellipse([sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3])], **kw)


def poly(d, pts, **kw):
    d.polygon([(sc(x), sc(y)) for x, y in pts], **kw)


def arc(d, box, start, end, **kw):
    d.arc([sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3])], start, end, **kw)


def line(d, pts, **kw):
    d.line([(sc(x), sc(y)) for x, y in pts], **kw)


def main():
    # ---- background: vertical gradient ----
    bg = Image.new("RGB", (W, H))
    px = bg.load()
    for y in range(H):
        t = y / H
        r = int(CREAM_TOP[0] + (PEACH_BOT[0] - CREAM_TOP[0]) * t)
        g = int(CREAM_TOP[1] + (PEACH_BOT[1] - CREAM_TOP[1]) * t)
        b = int(CREAM_TOP[2] + (PEACH_BOT[2] - CREAM_TOP[2]) * t)
        for x in range(W):
            px[x, y] = (r, g, b)
    img = bg.convert("RGBA")

    # ---- soft glow behind the head ----
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    ellipse(gd, (180, 110, 844, 780), fill=(255, 232, 170, 170))
    glow = glow.filter(ImageFilter.GaussianBlur(sc(90)))
    img = Image.alpha_composite(img, glow)

    # ---- bokeh dots (muted, blurred, kept off the face) ----
    bok = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bok)
    dots = [
        (120, 150, 46, (255, 214, 160, 120)),
        (905, 130, 58, (244, 183, 168, 110)),
        (70, 420, 34, (190, 208, 170, 110)),
        (950, 400, 40, (255, 214, 160, 100)),
        (170, 720, 30, (244, 183, 168, 90)),
        (870, 730, 36, (190, 208, 170, 100)),
        (300, 90, 26, (255, 236, 200, 120)),
        (720, 80, 30, (255, 214, 160, 110)),
    ]
    for cx, cy, r, col in dots:
        ellipse(bd, (cx - r, cy - r, cx + r, cy + r), fill=col)
    bok = bok.filter(ImageFilter.GaussianBlur(sc(18)))
    img = Image.alpha_composite(img, bok)

    # ---- ground band ----
    gnd = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd2 = ImageDraw.Draw(gnd)
    ellipse(gd2, (-260, 860, 1284, 1240), fill=SAGE)
    # a few small flowers at the edges of the ground
    for fx, fy, pet in [(120, 930, (250, 225, 230, 255)),
                        (905, 940, (255, 240, 220, 255)),
                        (210, 975, (250, 228, 214, 255))]:
        for dx, dy in [(0, -14), (13, -4), (8, 11), (-8, 11), (-13, -4)]:
            ellipse(gd2, (fx + dx - 9, fy + dy - 9, fx + dx + 9, fy + dy + 9), fill=pet)
        ellipse(gd2, (fx - 8, fy - 8, fx + 8, fy + 8), fill=(245, 190, 90, 255))
    img = Image.alpha_composite(img, gnd)

    d = ImageDraw.Draw(img)

    # ---- chest / body ----
    ellipse(d, (232, 660, 792, 1120), fill=FUR)
    # lighter chest ruff
    ellipse(d, (342, 700, 682, 1060), fill=FUR_LT)
    # ruff scallops
    for cx in (400, 470, 540, 610):
        ellipse(d, (cx - 52, 780, cx + 52, 900), fill=FUR_LT)
    # fur strokes on chest
    for x0, y0, x1, y1 in [(420, 880, 400, 950), (500, 890, 496, 960),
                           (580, 890, 596, 955), (455, 860, 445, 920),
                           (545, 860, 555, 920)]:
        line(d, [(x0, y0), (x1, y1)], fill=FUR_DK, width=sc(5))

    # ---- ears (behind head) ----
    # left ear: long flop hanging clearly outside the head silhouette
    poly(d, [(148, 330), (248, 258), (312, 330), (302, 560), (252, 684),
             (178, 622), (148, 450)], fill=FUR_DK)
    ellipse(d, (182, 340, 288, 580), fill=EAR_IN)
    # right ear: perked up and out, larger so the dog read is unmistakable
    poly(d, [(660, 310), (735, 160), (820, 195), (850, 330), (790, 440),
             (700, 410)], fill=FUR)
    poly(d, [(702, 300), (740, 206), (792, 224), (800, 330), (742, 392)],
         fill=EAR_IN)

    # ---- head ----
    ellipse(d, (212, 218, 812, 790), fill=FUR)
    # forehead tuft
    for pts in [[(452, 240), (478, 178), (500, 238)],
                [(500, 238), (528, 172), (550, 240)],
                [(548, 240), (578, 186), (594, 244)]]:
        poly(d, pts, fill=FUR_LT)

    # ---- muzzle ----
    ellipse(d, (330, 500, 694, 730), fill=CREAM)
    # muzzle shading under the nose
    ellipse(d, (400, 560, 624, 700), fill=(247, 226, 196, 255))

    # ---- nose ----
    poly(d, [(462, 528), (562, 528), (544, 578), (480, 578)], fill=NOSE)
    ellipse(d, (462, 522, 562, 566), fill=NOSE)
    ellipse(d, (480, 530, 500, 544), fill=(150, 120, 105, 255))

    # ---- mouth + tongue ----
    line(d, [(512, 578), (512, 600)], fill=MOUTH, width=sc(6))
    arc(d, (452, 580, 512, 646), 90, 180, fill=MOUTH, width=sc(6))
    arc(d, (512, 580, 572, 646), 0, 90, fill=MOUTH, width=sc(6))
    # tongue peeking below the smile
    ellipse(d, (484, 640, 540, 706), fill=TONGUE)
    line(d, [(512, 652), (512, 694)], fill=TONGUE_DK, width=sc(4))

    # ---- eyes: big, glossy, looking slightly up ----
    for cx in (388, 636):
        ellipse(d, (cx - 56, 386, cx + 56, 498), fill=EYE)
        ellipse(d, (cx - 34, 396, cx + 2, 436), fill=(255, 255, 255, 255))
        ellipse(d, (cx + 18, 448, cx + 38, 470), fill=(255, 255, 255, 220))
        # upper lid line
        arc(d, (cx - 62, 380, cx + 62, 500), 200, 340, fill=FUR_DK,
            width=sc(7))
    # brow tufts
    for cx in (388, 636):
        arc(d, (cx - 52, 330, cx + 52, 400), 200, 340, fill=FUR_LT,
            width=sc(9))

    # ---- blush (soft, blurred) ----
    bl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bld = ImageDraw.Draw(bl)
    ellipse(bld, (258, 520, 348, 580), fill=BLUSH)
    ellipse(bld, (676, 520, 766, 580), fill=BLUSH)
    bl = bl.filter(ImageFilter.GaussianBlur(sc(16)))
    img = Image.alpha_composite(img, bl)
    d = ImageDraw.Draw(img)

    # ---- butterfly resting on the nose bridge, clear of the nose ----
    bx, by = 512, 462
    # wings (behind body)
    poly(d, [(bx - 6, by - 4), (bx - 52, by - 42), (bx - 46, by + 4),
             (bx - 8, by + 6)], fill=BFLY)
    poly(d, [(bx + 6, by - 4), (bx + 52, by - 42), (bx + 46, by + 4),
             (bx + 8, by + 6)], fill=BFLY)
    poly(d, [(bx - 5, by + 6), (bx - 34, by + 26), (bx - 6, by + 24)],
         fill=BFLY_DK)
    poly(d, [(bx + 5, by + 6), (bx + 34, by + 26), (bx + 6, by + 24)],
         fill=BFLY_DK)
    # wing dots
    ellipse(d, (bx - 42, by - 32, bx - 28, by - 18),
            fill=(255, 240, 220, 255))
    ellipse(d, (bx + 28, by - 32, bx + 42, by - 18),
            fill=(255, 240, 220, 255))
    # body + antennae
    ellipse(d, (bx - 6, by - 10, bx + 6, by + 20), fill=BFLY_BODY)
    arc(d, (bx - 18, by - 28, bx - 2, by - 6), 300, 90, fill=BFLY_BODY,
        width=sc(4))
    arc(d, (bx + 2, by - 28, bx + 18, by - 6), 270, 60, fill=BFLY_BODY,
        width=sc(4))

    # ---- finish: downscale, save ----
    img = img.convert("RGB").resize((1024, 1024), Image.LANCZOS)
    img.save("entry.png", optimize=True)
    return img


if __name__ == "__main__":
    main()
