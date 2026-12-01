#!/usr/bin/env python3
"""Tiny Robot Coffee Buddy — programmatic illustration, deterministic."""
import math
import os
from PIL import Image, ImageDraw

W, H = 1024, 1024
OUT = "/output/entry.png"

def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def main():
    img = Image.new("RGB", (W, H), (255, 243, 224))
    d = ImageDraw.Draw(img, "RGBA")

    # Warm gradient background: peach top -> cream bottom
    top, bot = (255, 214, 170), (255, 246, 230)
    for y in range(H):
        d.line([(0, y), (W, y)], fill=lerp(top, bot, y / H))

    # Soft sun glow behind robot
    d.ellipse([212, 120, 812, 720], fill=(255, 226, 170, 120))
    d.ellipse([262, 170, 762, 670], fill=(255, 236, 195, 120))

    # Bunting flags
    cols = [(244, 114, 182), (251, 191, 36), (52, 211, 153), (96, 165, 250), (248, 113, 113)]
    for i, x in enumerate(range(40, 1024, 110)):
        y = 60 + int(18 * math.sin(i * 1.3))
        d.polygon([(x, y), (x + 70, y), (x + 35, y + 62)], fill=cols[i % len(cols)])

    # Table
    d.rounded_rectangle([120, 760, 904, 820], radius=28, fill=(146, 90, 52))
    d.rectangle([170, 820, 220, 980], fill=(120, 72, 40))
    d.rectangle([804, 820, 854, 980], fill=(120, 72, 40))
    d.ellipse([330, 745, 694, 790], fill=(0, 0, 0, 28))  # shadow

    # --- Robot body (round, cream/teal) ---
    cx, cy = 512, 520
    # feet
    d.ellipse([cx - 150, cy + 210, cx - 30, cy + 262], fill=(71, 85, 105))
    d.ellipse([cx + 30, cy + 210, cx + 150, cy + 262], fill=(71, 85, 105))
    # body
    d.ellipse([cx - 210, cy - 60, cx + 210, cy + 240], fill=(45, 212, 191), outline=(13, 148, 136), width=8)
    # belly panel
    d.ellipse([cx - 130, cy + 60, cx + 130, cy + 210], fill=(240, 253, 250))
    # heart light on belly
    hx, hy, s = cx, cy + 128, 42
    heart = [(hx, hy + s * 0.9), (hx - s, hy - s * 0.1), (hx - s * 0.55, hy - s * 0.75),
             (hx, hy - s * 0.3), (hx + s * 0.55, hy - s * 0.75), (hx + s, hy - s * 0.1)]
    d.polygon(heart, fill=(244, 63, 94))
    # buttons
    for i, c in enumerate([(251, 191, 36), (244, 114, 182), (96, 165, 250)]):
        bx = cx - 60 + i * 60
        d.ellipse([bx - 16, cy + 170, bx + 16, cy + 202], fill=c, outline=(255, 255, 255), width=3)

    # --- Head (dome) ---
    d.rounded_rectangle([cx - 190, cy - 330, cx + 190, cy - 40], radius=90,
                        fill=(240, 253, 250), outline=(13, 148, 136), width=8)
    # face screen
    d.rounded_rectangle([cx - 150, cy - 290, cx + 150, cy - 90], radius=60, fill=(30, 41, 59))
    # happy closed eyes (arcs)
    d.arc([cx - 110, cy - 235, cx - 30, cy - 165], start=200, end=340, fill=(94, 234, 212), width=12)
    d.arc([cx + 30, cy - 235, cx + 110, cy - 165], start=200, end=340, fill=(94, 234, 212), width=12)
    # smile
    d.arc([cx - 42, cy - 190, cx + 42, cy - 120], start=15, end=165, fill=(94, 234, 212), width=10)
    # cheeks
    d.ellipse([cx - 140, cy - 175, cx - 88, cy - 135], fill=(251, 113, 133, 200))
    d.ellipse([cx + 88, cy - 175, cx + 140, cy - 135], fill=(251, 113, 133, 200))
    # ears / side caps
    d.rounded_rectangle([cx - 228, cy - 230, cx - 186, cy - 140], radius=16, fill=(251, 191, 36), outline=(217, 119, 6), width=4)
    d.rounded_rectangle([cx + 186, cy - 230, cx + 228, cy - 140], radius=16, fill=(251, 191, 36), outline=(217, 119, 6), width=4)
    # antenna with heart tip
    d.line([(cx, cy - 330), (cx, cy - 400)], fill=(71, 85, 105), width=10)
    ax, ay, s2 = cx, cy - 428, 30
    tip = [(ax, ay + s2 * 0.9), (ax - s2, ay - s2 * 0.1), (ax - s2 * 0.55, ay - s2 * 0.75),
           (ax, ay - s2 * 0.3), (ax + s2 * 0.55, ay - s2 * 0.75), (ax + s2, ay - s2 * 0.1)]
    d.polygon(tip, fill=(244, 63, 94), outline=(190, 18, 60))

    # --- Arms: left waving, right holding tray with coffee ---
    d.line([(cx - 200, cy + 60), (cx - 300, cy - 60)], fill=(13, 148, 136), width=34)
    d.ellipse([cx - 338, cy - 108, cx - 262, cy - 32], fill=(240, 253, 250), outline=(13, 148, 136), width=6)
    d.line([(cx + 200, cy + 80), (cx + 310, cy + 130)], fill=(13, 148, 136), width=34)
    d.ellipse([cx + 282, cy + 102, cx + 348, cy + 168], fill=(240, 253, 250), outline=(13, 148, 136), width=6)

    # Tray + coffee cup on right hand
    tx, ty = cx + 315, cy + 96
    d.ellipse([tx - 120, ty - 14, tx + 120, ty + 22], fill=(100, 116, 139), outline=(71, 85, 105), width=4)
    # cup
    d.polygon([(tx - 58, ty - 96), (tx + 58, ty - 96), (tx + 44, ty - 10), (tx - 44, ty - 10)],
              fill=(255, 255, 255), outline=(203, 213, 225), width=4)
    d.ellipse([tx - 58, ty - 110, tx + 58, ty - 82], fill=(120, 53, 15))       # coffee surface
    d.ellipse([tx - 34, ty - 104, tx + 6, ty - 88], fill=(180, 83, 9))          # crema swirl
    d.arc([tx + 48, ty - 88, tx + 100, ty - 28], start=270, end=90, fill=(203, 213, 225), width=10)  # handle
    d.polygon([(tx - 12, ty - 58), (tx - 26, ty - 44), (tx - 12, ty - 34), (tx + 2, ty - 44)], fill=(244, 63, 94))  # tiny heart on cup
    # steam curls
    for dx, ph in [(-30, 0.0), (0, 1.2), (30, 2.4)]:
        pts = [(tx + dx + int(14 * math.sin(ph + t * 0.55)), ty - 118 - t * 9) for t in range(12)]
        d.line(pts, fill=(148, 163, 184, 200), width=7)

    # Second small cup on table (for the human friend)
    sx, sy = 250, 700
    d.polygon([(sx - 42, sy), (sx + 42, sy), (sx + 32, sy + 56), (sx - 32, sy + 56)],
              fill=(254, 215, 170), outline=(217, 119, 6), width=4)
    d.ellipse([sx - 42, sy - 10, sx + 42, sy + 12], fill=(120, 53, 15))
    pts = [(sx + int(10 * math.sin(t * 0.6)), sy - 18 - t * 8) for t in range(9)]
    d.line(pts, fill=(148, 163, 184, 180), width=6)
    # cookie plate
    d.ellipse([700, 716, 820, 752], fill=(226, 232, 240), outline=(148, 163, 184), width=3)
    d.ellipse([724, 692, 792, 736], fill=(217, 164, 65), outline=(180, 83, 9), width=3)
    for px, py in [(742, 706), (762, 700), (754, 720), (774, 714)]:
        d.ellipse([px, py, px + 9, py + 9], fill=(69, 26, 3))

    # Speech bubble: tiny heart (robot says hi without text rendering)
    bx, by = 168, 210
    d.rounded_rectangle([bx - 78, by - 56, bx + 78, by + 56], radius=30, fill=(255, 255, 255), outline=(203, 213, 225), width=4)
    d.polygon([(bx + 52, by + 48), (bx + 88, by + 84), (bx + 20, by + 54)], fill=(255, 255, 255))
    s3 = 34
    bub = [(bx, by + s3 * 0.9), (bx - s3, by - s3 * 0.1), (bx - s3 * 0.55, by - s3 * 0.75),
           (bx, by - s3 * 0.3), (bx + s3 * 0.55, by - s3 * 0.75), (bx + s3, by - s3 * 0.1)]
    d.polygon(bub, fill=(244, 114, 182))

    # Sparkles
    for px, py, r in [(180, 300, 16), (850, 260, 20), (880, 520, 14), (150, 560, 12), (760, 150, 12)]:
        d.polygon([(px, py - r), (px + r * 0.3, py - r * 0.3), (px + r, py), (px + r * 0.3, py + r * 0.3),
                   (px, py + r), (px - r * 0.3, py + r * 0.3), (px - r, py), (px - r * 0.3, py - r * 0.3)],
                  fill=(251, 191, 36))

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    img.save(OUT, "PNG", optimize=True)
    print(f"wrote {OUT} ({os.path.getsize(OUT)} bytes, {img.size[0]}x{img.size[1]})")

if __name__ == "__main__":
    main()
