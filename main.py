import math
import os
import struct
import zlib

W = 1024
H = 1024
buf = bytearray(W * H * 3)


def set_pixel(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = color[0]
        buf[i + 1] = color[1]
        buf[i + 2] = color[2]


def fill_rect(x0, y0, x1, y1, color):
    if x0 > x1:
        x0, x1 = x1, x0
    if y0 > y1:
        y0, y1 = y1, y0
    x0 = max(0, x0)
    y0 = max(0, y0)
    x1 = min(W - 1, x1)
    y1 = min(H - 1, y1)
    r, g, b = color
    for y in range(y0, y1 + 1):
        base = y * W * 3
        for x in range(x0, x1 + 1):
            i = base + x * 3
            buf[i] = r
            buf[i + 1] = g
            buf[i + 2] = b


def fill_circle(cx, cy, r, color):
    r2 = r * r
    for y in range(cy - r, cy + r + 1):
        dy = y - cy
        for x in range(cx - r, cx + r + 1):
            dx = x - cx
            if dx * dx + dy * dy <= r2:
                set_pixel(x, y, color)


def fill_ellipse(cx, cy, rx, ry, color):
    if rx <= 0 or ry <= 0:
        return
    for y in range(cy - ry, cy + ry + 1):
        dy = (y - cy) / ry
        for x in range(cx - rx, cx + rx + 1):
            dx = (x - cx) / rx
            if dx * dx + dy * dy <= 1.0:
                set_pixel(x, y, color)


def fill_polygon(points, color):
    if len(points) < 3:
        return
    ys = [p[1] for p in points]
    y_min = max(0, min(ys))
    y_max = min(H - 1, max(ys))
    n = len(points)
    for y in range(y_min, y_max + 1):
        nodes = []
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if y0 == y1:
                continue
            if (y0 <= y < y1) or (y1 <= y < y0):
                x = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
                nodes.append(x)
        nodes.sort()
        for k in range(0, len(nodes) - 1, 2):
            xa = int(round(nodes[k]))
            xb = int(round(nodes[k + 1]))
            if xa > xb:
                xa, xb = xb, xa
            for x in range(xa, xb + 1):
                set_pixel(x, y, color)


def draw_thick_line(x0, y0, x1, y1, thickness, color):
    dist = math.hypot(x1 - x0, y1 - y0)
    steps = max(1, int(dist * 2) + 1)
    r = max(1, thickness // 2)
    for s in range(steps + 1):
        t = s / steps
        x = int(round(x0 + (x1 - x0) * t))
        y = int(round(y0 + (y1 - y0) * t))
        fill_circle(x, y, r, color)


def draw_arc(cx, cy, radius, start_deg, end_deg, thickness, color):
    steps = 24
    prev = None
    for s in range(steps + 1):
        ang = math.radians(start_deg + (end_deg - start_deg) * s / steps)
        x = int(round(cx + radius * math.cos(ang)))
        y = int(round(cy + radius * math.sin(ang)))
        if prev is not None:
            draw_thick_line(prev[0], prev[1], x, y, thickness, color)
        prev = (x, y)


def draw_heart(cx, cy, size, color):
    fill_circle(cx - size // 2, cy - size // 4, size // 2, color)
    fill_circle(cx + size // 2, cy - size // 4, size // 2, color)
    fill_polygon(
        [(cx - size, cy - size // 6), (cx + size, cy - size // 6), (cx, cy + size)],
        color,
    )


def draw_sparkle(cx, cy, size, color):
    fill_polygon(
        [(cx, cy - size), (cx + size // 4, cy - size // 4), (cx + size, cy),
         (cx + size // 4, cy + size // 4), (cx, cy + size),
         (cx - size // 4, cy + size // 4), (cx - size, cy),
         (cx - size // 4, cy - size // 4)],
        color,
    )


def draw_steam(cx, cy, height, color):
    prev = None
    steps = 20
    for s in range(steps + 1):
        t = s / steps
        x = int(round(cx + 10 * math.sin(t * math.pi * 2.2)))
        y = int(round(cy - height * t))
        if prev is not None:
            draw_thick_line(prev[0], prev[1], x, y, 5, color)
        prev = (x, y)


def png_chunk(typ, data):
    crc = zlib.crc32(typ + data) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + typ + data + struct.pack(">I", crc)


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        start = y * W * 3
        raw.extend(buf[start:start + W * 3])
    compressed = zlib.compress(bytes(raw), 9)
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    data = (
        b"\x89PNG\r\n\x1a\n"
        + png_chunk(b"IHDR", ihdr)
        + png_chunk(b"IDAT", compressed)
        + png_chunk(b"IEND", b"")
    )
    with open(path, "wb") as f:
        f.write(data)


def lerp(a, b, t):
    return int(round(a + (b - a) * t))


def main():
    # Warm peach-to-cream vertical gradient background
    top = (255, 205, 150)
    bottom = (255, 244, 214)
    for y in range(H):
        t = y / (H - 1)
        color = (lerp(top[0], bottom[0], t), lerp(top[1], bottom[1], t), lerp(top[2], bottom[2], t))
        fill_rect(0, y, W - 1, y, color)

    # Soft glow circle behind robot
    fill_circle(512, 472, 352, (255, 230, 168))
    fill_circle(512, 470, 310, (255, 238, 190))
    fill_circle(512, 470, 270, (255, 243, 205))

    # Wooden table near bottom
    fill_rect(0, 770, W - 1, H - 1, (168, 110, 66))
    fill_rect(0, 770, W - 1, 786, (188, 128, 80))
    for yy in (830, 890, 950):
        fill_rect(0, yy, W - 1, yy + 4, (145, 92, 52))

    teal = (45, 180, 170)
    teal_dark = (32, 145, 138)
    cream = (255, 250, 230)
    dark = (35, 45, 65)
    yellow = (255, 205, 60)
    pink = (255, 120, 150)
    white = (255, 255, 255)
    brown = (110, 66, 38)

    # Waving arm (viewer left), behind body
    draw_thick_line(360, 600, 285, 495, 34, teal_dark)
    fill_circle(280, 485, 28, teal)
    draw_thick_line(280, 485, 258, 440, 10, teal_dark)
    draw_thick_line(280, 485, 282, 435, 10, teal_dark)
    draw_thick_line(280, 485, 305, 445, 10, teal_dark)

    # Arm holding tray (viewer right), behind tray
    draw_thick_line(665, 610, 755, 565, 34, teal_dark)
    fill_circle(758, 562, 24, teal)

    # Round teal robot body
    fill_ellipse(512, 635, 175, 155, teal)
    # Feet
    fill_ellipse(445, 782, 48, 18, teal_dark)
    fill_ellipse(580, 782, 48, 18, teal_dark)
    # Cream belly panel
    fill_ellipse(512, 655, 105, 88, cream)
    # Small pink heart light on belly
    draw_heart(512, 645, 26, pink)
    fill_circle(512, 700, 8, yellow)

    # Antenna with heart tip (behind head top)
    draw_thick_line(512, 255, 512, 185, 10, (120, 125, 140))
    draw_heart(512, 165, 28, pink)

    # Yellow ear caps
    fill_circle(330, 385, 30, yellow)
    fill_circle(694, 385, 30, yellow)
    fill_circle(330, 385, 16, (255, 180, 40))
    fill_circle(694, 385, 16, (255, 180, 40))

    # Dome head in cream
    fill_ellipse(512, 385, 185, 145, cream)
    fill_ellipse(512, 385, 185, 145, cream)

    # Dark face screen
    fill_ellipse(512, 395, 135, 98, dark)

    # Happy closed arc eyes (arcs via short line segments)
    draw_arc(462, 390, 24, 180, 360, 7, (140, 240, 230))
    draw_arc(562, 390, 24, 180, 360, 7, (140, 240, 230))
    # Smile
    draw_arc(512, 408, 32, 20, 160, 7, (140, 240, 230))

    # Rosy cheeks
    fill_ellipse(425, 425, 20, 13, (255, 150, 160))
    fill_ellipse(599, 425, 20, 13, (255, 150, 160))

    # Tray with white coffee cup
    fill_ellipse(785, 558, 95, 18, (150, 150, 160))
    fill_ellipse(785, 552, 95, 16, (190, 190, 200))
    # Cup body (trapezoid)
    fill_polygon([(735, 460), (835, 460), (822, 545), (748, 545)], white)
    # Coffee surface
    fill_ellipse(785, 460, 50, 13, brown)
    fill_ellipse(785, 460, 38, 9, (140, 90, 55))
    # Handle
    draw_arc(845, 500, 24, -80, 80, 9, white)
    # Steam curls
    draw_steam(765, 445, 55, (170, 200, 215))
    draw_steam(805, 445, 65, (170, 200, 215))

    # Small second cup on table
    fill_polygon([(262, 800), (332, 800), (324, 855), (270, 855)], white)
    fill_ellipse(297, 800, 35, 9, brown)
    draw_arc(338, 826, 15, -80, 80, 7, white)
    draw_steam(297, 788, 35, (170, 200, 215))

    # Cookie on table
    fill_circle(725, 845, 42, (205, 155, 95))
    fill_circle(725, 845, 36, (220, 172, 112))
    for (dx, dy) in [(-14, -10), (10, -16), (16, 8), (-8, 14), (2, 0)]:
        fill_circle(725 + dx, 845 + dy, 6, brown)

    # Yellow sparkles
    draw_sparkle(180, 200, 28, yellow)
    draw_sparkle(855, 180, 34, yellow)
    draw_sparkle(880, 330, 22, yellow)
    draw_sparkle(150, 380, 20, yellow)
    draw_sparkle(820, 680, 20, yellow)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
