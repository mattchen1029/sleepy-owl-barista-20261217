import math
import os
import struct
import zlib

W = H = 1024


class Canvas:
    def __init__(self):
        self.px = bytearray(W * H * 3)

    def rect(self, x0, y0, x1, y1, color):
        x0, x1 = max(0, int(x0)), min(W, int(x1))
        y0, y1 = max(0, int(y0)), min(H, int(y1))
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        for y in range(y0, y1):
            i = (y * W + x0) * 3
            self.px[i:i + len(row)] = row

    def ellipse(self, cx, cy, rx, ry, color):
        for y in range(max(0, int(cy - ry)), min(H, int(cy + ry) + 1)):
            t = (y - cy) / ry
            if abs(t) >= 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.rect(cx - dx, y, cx + dx, y + 1, color)

    def circle(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def polygon(self, pts, color):
        ys = [p[1] for p in pts]
        for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.rect(xs[i], y, xs[i + 1], y + 1, color)

    def line(self, x1, y1, x2, y2, width, color):
        dist = max(1.0, math.hypot(x2 - x1, y2 - y1))
        steps = int(dist / max(2.0, width / 3)) + 1
        for i in range(steps + 1):
            t = i / steps
            self.circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, width / 2, color)

    def polyline(self, pts, width, color):
        for a, b in zip(pts, pts[1:]):
            self.line(a[0], a[1], b[0], b[1], width, color)

    def arc(self, cx, cy, rx, ry, a0, a1, width, color):
        pts = []
        steps = 48
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
        self.polyline(pts, width, color)

    def heart(self, cx, cy, size, color, y_scale=1.0, tilt=0.0, droop=0.0):
        pts = []
        for i in range(90):
            t = 2 * math.pi * i / 90
            x = 16 * math.sin(t) ** 3
            y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
            # Crooked: the right lobe sags and the point wanders off-centre.
            sag = droop * max(0.0, x) / 16.0
            px = cx + (x + tilt * y) * size / 16.0
            py = cy + (-y + sag * 10) * size / 16.0 * y_scale
            if y < -8:  # pull the tip sideways for the lopsided payoff
                px += droop * size * 0.55
            pts.append((px, py))
        self.polygon(pts, color)

    def png(self):
        raw = bytearray()
        stride = W * 3
        for y in range(H):
            raw.append(0)
            raw += self.px[y * stride:(y + 1) * stride]

        def chunk(kind, data):
            return (struct.pack(">I", len(data)) + kind + data
                    + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

        ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
                + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
                + chunk(b"IEND", b""))


def draw():
    c = Canvas()
    cream = (252, 238, 214)
    peach = (248, 214, 176)
    # Warm cafe wall, gently graded.
    for y in range(H):
        t = y / H
        c.rect(0, y, W, y + 1, tuple(int(cream[i] + (peach[i] - cream[i]) * t) for i in range(3)))

    # Arched morning window behind the owl.
    c.rect(596, 120, 946, 560, (190, 220, 226))
    c.ellipse(771, 150, 175, 120, (190, 220, 226))
    c.circle(858, 218, 52, (255, 205, 105))
    c.ellipse(690, 545, 105, 55, (168, 205, 180))
    c.ellipse(860, 550, 95, 60, (145, 190, 164))
    c.rect(596, 120, 612, 560, (146, 96, 64))
    c.rect(930, 120, 946, 560, (146, 96, 64))
    c.rect(763, 60, 779, 560, (146, 96, 64))
    c.rect(596, 544, 946, 560, (146, 96, 64))

    # Hanging lamps and a string of warm bulbs.
    for x in (150, 470):
        c.line(x, 0, x, 92, 6, (110, 74, 52))
        c.polygon([(x - 58, 150), (x + 58, 150), (x + 26, 92), (x - 26, 92)], (214, 120, 84))
        c.circle(x, 158, 17, (255, 220, 140))
    for i in range(9):
        x = 70 + i * 52
        y = 178 + int(18 * math.sin(i / 8 * math.pi))
        c.circle(x, y, 7, (255, 196, 110))

    brown = (146, 96, 64)
    dark = (105, 66, 44)
    tan = (196, 144, 96)
    face = (250, 228, 190)
    teal = (58, 140, 140)
    teal_dark = (42, 110, 114)

    # Ear tufts, one flopped over with sleepiness.
    c.polygon([(252, 306), (282, 206), (348, 262)], dark)
    c.polygon([(514, 262), (574, 220), (560, 322)], dark)
    c.polygon([(560, 322), (574, 220), (606, 282)], tan)

    # Body and belly.
    c.ellipse(405, 545, 218, 285, brown)
    c.ellipse(405, 610, 152, 205, face)
    # Ruffled side feathers.
    for i in range(5):
        y = 430 + i * 62
        c.polygon([(196, y), (150, y + 34), (205, y + 58)], tan)
        c.polygon([(614, y), (656, y + 30), (606, y + 58)], tan)

    # Face discs.
    c.circle(322, 372, 96, face)
    c.circle(488, 372, 96, face)
    c.ellipse(405, 430, 78, 58, face)
    # A stray ruffled crest feather.
    c.polyline([(388, 272), (404, 240), (420, 264), (438, 240), (452, 268)], 11, dark)

    # Left eye fully shut; right eye half-shut and fighting it.
    c.arc(322, 378, 46, 30, math.pi * 0.08, math.pi * 0.92, 13, (70, 44, 32))
    c.ellipse(488, 378, 48, 42, (255, 252, 244))
    c.circle(494, 392, 19, (58, 38, 30))
    c.circle(500, 385, 6, (255, 255, 255))
    c.ellipse(488, 356, 52, 30, tan)          # heavy eyelid
    c.arc(488, 368, 50, 30, math.pi * 1.02, math.pi * 1.98, 11, (70, 44, 32))
    # Tiny beak and blush.
    c.polygon([(382, 428), (428, 428), (405, 462)], (240, 150, 62))
    # Tongue poking out in fierce, sleepy concentration.
    c.ellipse(434, 456, 17, 10, (244, 138, 150))
    c.ellipse(268, 448, 34, 19, (246, 170, 150))
    c.ellipse(544, 448, 34, 19, (246, 170, 150))

    # Sleepy Zzz drifting up-left.
    for cx, cy, s, wdt in ((176, 318, 20, 9), (134, 262, 27, 10), (88, 196, 36, 12)):
        c.polyline([(cx - s, cy - s), (cx + s, cy - s), (cx - s, cy + s), (cx + s, cy + s)],
                   wdt, (120, 140, 178))

    # Cafe apron with straps, pocket and a stitched heart.
    c.arc(405, 526, 82, 56, math.pi * 0.12, math.pi * 0.88, 15, teal_dark)
    c.polygon([(328, 558), (482, 558), (545, 838), (265, 838)], teal)
    c.rect(322, 558, 488, 584, teal_dark)
    c.polygon([(352, 712), (458, 712), (446, 796), (364, 796)], teal_dark)
    c.heart(405, 756, 30, (255, 240, 214), droop=0.25)

    # Left wing resting; right wing reaching out to the pitcher.
    c.polygon([(238, 520), (176, 610), (196, 756), (252, 790), (272, 620)], dark)
    c.polyline([(548, 548), (632, 500), (688, 462)], 70, brown)

    # Counter.
    c.rect(0, 800, W, 852, (170, 112, 72))
    c.rect(0, 852, W, H, (128, 82, 54))
    for x in range(60, W, 150):
        c.rect(x, 872, x + 96, 986, (142, 94, 62))

    # Tilted milk pitcher in the owl's wing.
    steel = (168, 186, 192)
    steel_dark = (118, 140, 150)
    c.polygon([(650, 408), (782, 462), (748, 582), (632, 530)], steel)
    c.polygon([(782, 462), (838, 498), (764, 528)], steel_dark)   # spout
    c.ellipse(714, 436, 70, 25, (244, 248, 248))                 # milk surface
    c.arc(648, 482, 44, 58, math.pi * 0.55, math.pi * 1.5, 17, steel_dark)  # handle
    c.polyline([(682, 462), (664, 528)], 12, (205, 220, 224))    # shine
    # Wing tip gripping the handle, drawn over the pitcher so the pour reads.
    c.ellipse(632, 484, 27, 42, dark)
    c.polyline([(624, 458), (614, 492)], 10, tan)

    # The careful milk stream, wobbling as it falls.
    stream = [(824, 508), (810, 556), (794, 604), (782, 650), (776, 688)]
    for i, (a, b) in enumerate(zip(stream, stream[1:])):
        c.line(a[0], a[1], b[0], b[1], 17 - i * 2, (255, 252, 244))

    # Big ceramic mug in the foreground.
    c.ellipse(768, 838, 196, 34, (226, 196, 164))                # saucer
    c.arc(934, 762, 62, 66, -math.pi * 0.45, math.pi * 0.5, 30, (196, 84, 72))
    c.polygon([(592, 700), (944, 700), (918, 836), (618, 836)], (214, 96, 80))
    c.ellipse(768, 836, 150, 30, (196, 84, 72))
    c.ellipse(768, 700, 178, 52, (250, 240, 224))                # rim
    c.ellipse(768, 700, 160, 43, (122, 74, 44))                  # coffee
    # The hilariously crooked heart: one proud lobe, one sagging, tip off-centre.
    c.heart(752, 698, 76, (214, 164, 110), y_scale=0.56, tilt=0.08, droop=0.55)
    c.heart(752, 698, 70, (255, 246, 226), y_scale=0.56, tilt=0.08, droop=0.55)
    c.circle(852, 714, 11, (255, 246, 226))                      # stray foam blob

    return c


def main():
    data = draw().png()
    try:
        os.makedirs("/output", exist_ok=True)
        path = "/output/entry.png"
    except OSError:
        os.makedirs("output", exist_ok=True)
        path = "output/entry.png"
    with open(path, "wb") as f:
        f.write(data)
    print(f"wrote {path}: {W}x{H} PNG, {len(data)} bytes")


if __name__ == "__main__":
    main()
