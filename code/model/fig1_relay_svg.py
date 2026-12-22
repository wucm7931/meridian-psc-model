# -*- coding: utf-8 -*-
"""Figure 1: the relay unit, and the lattice it builds.

Panel A  the closed loop of one unit (four nodes, four arcs, the loop-gain
         condition), plus the chain glyph.
Panel B  the 2D lattice at the anatomical lateral weight: recruitment stays
         one lattice site wide.  Inset: recruited width vs lateral weight w,
         showing the step at w* = 0.689 and the anatomical w = 4.6e-31.

Numbers come from py/lattice_2d.py (same model, same parameters:
gamma=0.9, d0=0.5, zeta=0.294, Lambda=16/6.8=2.3529, lambda=272 um,
Delta=1.9 cm).

Pure stdlib -> images/fig01_relay.svg (the vector base map for Figure 1)
"""
import math
import os

import lattice_2d as L

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "images", "fig01_relay.svg")

INK = "#1a1a1a"
MID = "#555555"
LIGHT = "#999999"
HOT = "#1f3b73"
COLD = "#f4f4f4"
EDGE = "#d9d9d9"
ACC = "#b4472b"

FONT = "Arial, Helvetica, sans-serif"
parts = []


def add(s):
    parts.append(s)


def text(x, y, s, size=11, weight="normal", anchor="start", fill=INK, style="normal"):
    add(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" font-size="{size}" '
        f'font-weight="{weight}" text-anchor="{anchor}" fill="{fill}" '
        f'font-style="{style}">{s}</text>')


def rect(x, y, w, h, fill="none", stroke=INK, sw=1.2, rx=6, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')


def line(x1, y1, x2, y2, stroke=MID, sw=1.2, dash=None, marker=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    m = f' marker-end="url(#{marker})"' if marker else ""
    add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
        f'stroke="{stroke}" stroke-width="{sw}"{d}{m}/>')


def poly(points, stroke=MID, sw=1.2, marker=None, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    m = f' marker-end="url(#{marker})"' if marker else ""
    p = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    add(f'<polyline points="{p}" fill="none" stroke="{stroke}" stroke-width="{sw}"{d}{m}/>')


# ----------------------------------------------------------------- canvas
W, H = 1080, 470
add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
    f'viewBox="0 0 {W} {H}">')
add('<defs>')
for name, color in [("arr", MID), ("arrk", INK), ("arrac", ACC)]:
    add(f'<marker id="{name}" viewBox="0 0 10 10" refX="9" refY="5" '
        f'markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        f'<path d="M 0 0 L 10 5 L 0 10 z" fill="{color}"/></marker>')
add('</defs>')
add(f'<rect width="{W}" height="{H}" fill="white"/>')

# =================================================================== panel A
text(24, 30, "A  One relay unit", 15, "bold")

nodes = {
    "u":   (200, 122, "wall K\u207a at site i", "concentration u"),
    "S":   (430, 122, "afferent drive S", "sensory terminal"),
    "symp": (430, 300, "sympathetic outflow", "\u2193 NA"),
    "flux": (200, 300, "K\u207a efflux at site i+1", "rate \u03c3"),
}
NW, NH = 164, 44
for cx, cy, main, sub in nodes.values():
    rect(cx - NW / 2, cy - NH / 2, NW, NH, fill="white", stroke=INK, sw=1.3)
    text(cx, cy - 2, main, 11, "bold", "middle")
    text(cx, cy + 14, sub, 9.5, "normal", "middle", MID)

# arcs
line(200 + NW / 2, 122, 430 - NW / 2, 122, INK, 1.4, marker="arrk")
text(315, 114, "u > u*", 9.5, "normal", "middle", ACC)

line(430, 122 + NH / 2, 430, 300 - NH / 2, INK, 1.4, marker="arrk")
text(440, 208, "spinal relay", 9.5, "normal", "start", MID)
text(440, 221, "(no gain)", 9.5, "normal", "start", MID)

line(430 - NW / 2, 300, 200 + NW / 2, 300, INK, 1.4, marker="arrk")
text(311, 287, "BKCa opens", 8.5, "normal", "middle", MID)

line(200, 300 - NH / 2, 200, 122 + NH / 2, INK, 1.4, marker="arrk")
text(120, 200, "closes the loop", 9.5, "normal", "middle", MID)
text(120, 213, "at the next", 9.5, "normal", "middle", MID)
text(120, 226, "unit", 9.5, "normal", "middle", MID)

text(315, 196, "\u039b m(S) > 1", 16, "bold", "middle", INK)
text(315, 218, "\u039b = a\u00b7Pmax / u*", 10.5, "normal", "middle", MID)
text(315, 234, "loop gain must exceed unity", 9.5, "normal", "middle", LIGHT)

# chain glyph
ych = 400
xs = [70, 150, 230, 310, 390, 470]
line(xs[0], ych, xs[-1], ych, LIGHT, 1.6)
for i, x in enumerate(xs):
    r = 6 if i in (2, 3) else 4
    fill = HOT if i in (2, 3) else "#ffffff"
    add(f'<circle cx="{x}" cy="{ych}" r="{r}" fill="{fill}" stroke="{HOT}" stroke-width="1.4"/>')
text(xs[2], ych + 26, "unit i", 9.5, "normal", "middle", INK)
text(xs[3], ych + 26, "unit i+1", 9.5, "normal", "middle", INK)
add(f'<line x1="{xs[2]}" y1="{ych-16}" x2="{xs[3]}" y2="{ych-16}" stroke="{INK}" '
    f'stroke-width="1" marker-start="url(#arr)" marker-end="url(#arr)"/>')
text((xs[2] + xs[3]) / 2, ych - 22, "L", 11, "bold", "middle", INK)
text(24, ych + 48, "L \u2248 1\u20132 cm between units;  lateral coupling e^(\u2212\u0394/\u03bb)",
     9.5, "normal", "start", MID)

# =================================================================== panel B
text(600, 30, "B  Recruitment in the lattice", 15, "bold")

NCOL, NROW, CW, CH = 9, 41, 11, 9
gx, gy = 632, 78
S = L.run_2d(n_cols=NCOL, n_rows=NROW, seed_row=20, w=4.605e-31)

for i in range(NROW):
    for j in range(NCOL):
        v = S[i][j]
        if v > 0.5:
            fill = HOT
            op = 1.0
        elif v > 0.02:
            fill = "#9aa7c2"
            op = 1.0
        else:
            fill = COLD
            op = 1.0
        add(f'<rect x="{gx + j*CW:.1f}" y="{gy + i*CH:.1f}" width="{CW}" height="{CH}" '
            f'fill="{fill}" opacity="{op}" stroke="{EDGE}" stroke-width="0.4"/>')

# source marker
add(f'<circle cx="{gx + 4*CW + CW/2:.1f}" cy="{gy + 20*CH + CH/2:.1f}" r="4.2" '
    f'fill="white" stroke="{ACC}" stroke-width="1.6"/>')
text(gx + 5 * CW + 1, gy + 20 * CH - 1, "needle", 8.5, "normal", "start", ACC)
text(gx + 4 * CW + CW / 2, gy + 20 * CH + CH / 2 + 3, "\u2605", 6, "normal", "middle", ACC)

text(gx + 4 * CW + CW / 2, gy - 10, "\u2193 propagation", 9, "normal", "middle", MID)
add(f'<text x="{gx-12}" y="{gy + NROW*CH/2}" font-family="{FONT}" font-size="9" '
    f'text-anchor="middle" fill="{MID}" transform="rotate(-90 {gx-12} {gy + NROW*CH/2})">'
    f'along meridian (L = 1 cm)</text>')
text(gx + NCOL * CW / 2, gy + NROW * CH + 20, "across (\u0394 = 1.9 cm)", 9, "normal", "middle", MID)

text(gx, gy + NROW * CH + 44, "one site wide, 21 sites recruited", 10, "bold", "start", INK)
text(gx, gy + NROW * CH + 60, "(blue = recruited, S > 0.5)", 9, "normal", "start", LIGHT)

# --- inset: the spacing at which lateral spread would be possible
ia, ib = 790, 1046
ay = 372
text(ia, 96, "lateral spread needs \u0394 \u2264 101 \u00b5m", 10.5, "bold", "start", INK)
text(ia, 112, "actual meridian spacing is 19\u201345 mm", 9.5, "normal", "start", MID)

x0, x1 = ia + 8, ib - 8          # 10 um .. 100 mm on log10 scale


def dpos(d_um):
    return x0 + (math.log10(d_um) - 1) / 4.0 * (x1 - x0)


line(x0, ay, x1, ay, MID, 1.2)
for d in (10, 100, 1000, 10000, 100000):
    line(dpos(d), ay, dpos(d), ay + 5, MID, 1.0)
    lab = f"{d/1000:g} mm" if d >= 1000 else f"{d:g} \u00b5m"
    text(dpos(d), ay + 17, lab, 8.5, "normal", "middle", MID)
text((x0 + x1) / 2, ay + 32, "spacing between parallel relay lines", 8.5, "normal", "middle", LIGHT)

# allowed zone
line(dpos(10), ay - 6, dpos(101.2), ay - 6, "#2f7d4f", 5)
text(dpos(10) + 2, ay - 14, "spread possible", 9, "normal", "start", "#2f7d4f")

# actual band 19-45 mm
add(f'<rect x="{dpos(19000):.1f}" y="{ay-16}" width="{dpos(45000)-dpos(19000):.1f}" '
    f'height="10" fill="{ACC}" opacity="0.85"/>')
text((dpos(19000) + dpos(45000)) / 2, ay - 22, "actual", 9, "normal", "middle", ACC)
line(dpos(19000), ay - 2, dpos(19000), ay - 14, ACC, 0.8, dash="2,2")
line(dpos(45000), ay - 2, dpos(45000), ay - 14, ACC, 0.8, dash="2,2")

# gap arrow
gy2 = ay - 40
line(dpos(101.2), gy2, dpos(19000), gy2, INK, 1.0, marker="arr")
text((dpos(101.2) + dpos(19000)) / 2, gy2 - 6, "247\u2013445\u00d7 too far apart",
     9, "normal", "middle", INK)

add("</svg>")

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8", newline="") as f:
    f.write("\n".join(parts))

print("wrote", OUT)
print("width at anatomical w:", L.extent(S)[1])