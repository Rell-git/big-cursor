"""Usage: python make_png.py THEME SIZE  (writes ./png and ./build.toml)"""
import math, pathlib, sys, cairosvg

theme, size = sys.argv[1], int(sys.argv[2])
colors = ["ff1a1a", "ffff1a", "1aff1a", "1affff", "1a1aff", "ff1aff"]   # rainbow
FRAMES = 12
OUT = pathlib.Path("png"); OUT.mkdir(exist_ok=True)

POINTER = "M4.037 4.688a.495.495 0 0 1 .651-.651l16 6.5a.5.5 0 0 1-.063.947l-6.124 1.58a2 2 0 0 0-1.438 1.435l-1.579 6.126a.5.5 0 0 1-.947.063z"
HAND = "M22 14a8 8 0 0 1-8 8 M18 11v-1a2 2 0 0 0-2-2a2 2 0 0 0-2 2 M14 10V9a2 2 0 0 0-2-2a2 2 0 0 0-2 2v1 M10 9.5V4a2 2 0 0 0-2-2a2 2 0 0 0-2 2v10 M18 11a2 2 0 1 1 4 0v3a8 8 0 0 1-8 8h-2c-2.8 0-4.5-.86-5.99-2.34l-3.6-3.6a2 2 0 0 1 2.83-2.82L7 15"
TEXT = "M17 22h-1a4 4 0 0 1-4-4V6a4 4 0 0 1 4-4h1 M7 22h1a4 4 0 0 0 4-4v-1 M7 2h1a4 4 0 0 1 4 4v1"
ARC = "M21 12a9 9 0 1 1-6.219-8.56"

def color_at(t):
    x = (t % 1) * len(colors)
    a, b = colors[int(x)], colors[(int(x) + 1) % len(colors)]
    f = x - int(x)
    return "#" + "".join(f"{round(int(a[i:i+2], 16) * (1-f) + int(b[i:i+2], 16) * f):02x}" for i in (0, 2, 4))

def save(name, shift, body):
    stops = "".join(f'<stop offset="{k/8}" stop-color="{color_at(k/8 + shift)}"/>' for k in range(9))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke-linecap="round" stroke-linejoin="round">'
           f'<defs><linearGradient id="g" gradientUnits="userSpaceOnUse" x1="2" y1="2" x2="22" y2="22">{stops}</linearGradient></defs>{body}</svg>')
    cairosvg.svg2png(bytestring=svg.encode(), write_to=str(OUT / f"{name}.png"), output_width=size, output_height=size)

def line(d, width, extra=""):
    return f'<path d="{d}" {extra} stroke="url(#g)" stroke-width="{width}"/><path d="{d}" {extra} stroke="black" stroke-width="2"/>'

def write(name, body):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke-linecap="round" stroke-linejoin="round">{body}</svg>'
    cairosvg.svg2png(bytestring=svg.encode(), write_to=str(OUT / f"{name}.png"), output_width=size, output_height=size)

# ---------- fire: flickering flame tongues behind a black shape ----------
def flames(points, t):
    out = ""
    for color, scale in (("#e11d00", 1.0), ("#ff7a00", 0.7), ("#ffe14a", 0.4)):
        for n, (x, y) in enumerate(points):
            w = 2 * math.pi * (t + n * 0.37)
            h = (5.4 + 2.0 * math.sin(w) + 0.7 * math.sin(2 * w + n)) * scale
            r = 1.9 * scale
            tx = x + 1.3 * math.sin(w + 1.5)
            out += (f'<path fill="{color}" d="M{x-r} {y}C{x-r} {y-h*0.5} {tx} {y-h*0.6} {tx} {y-h}'
                    f'C{tx+r*0.4} {y-h*0.55} {x+r} {y-h*0.45} {x+r} {y}A{r} {r} 0 0 1 {x-r} {y}Z"/>')
    return out

# outlines the flames rise from (same 24 grid as the shapes)
OUTLINES = {
    "pointer": [(4, 4.5), (20.5, 11), (13, 13), (11, 20.5), (4, 4.5)],
    "hand": [(6, 4), (10, 4), (10, 9), (22, 12), (21, 18), (14, 22), (9, 21), (3, 15), (6, 13), (6, 4)],
    "text": [(7, 3), (17, 3), (12, 7), (12, 17), (17, 21), (7, 21)],
    "wait": [(12 + 9 * math.cos(k * math.pi / 6), 12 + 9 * math.sin(k * math.pi / 6)) for k in range(13)],
}
FIT = "translate(1.5 6) scale(0.72)"   # shrink the shape so flames have room above it

def along(points, step=2.4):
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        n = max(1, round(math.dist((x1, y1), (x2, y2)) / step))
        for k in range(n):
            x, y = x1 + (x2 - x1) * k / n, y1 + (y2 - y1) * k / n
            yield 1.5 + x * 0.72, 6 + y * 0.72

def draw_fire(i):
    t = i / FRAMES
    for name, d, extra in (("pointer", POINTER, ""), ("hand", HAND, ""), ("text", TEXT, ""),
                           ("wait", ARC, f'transform="rotate({i*30} 12 12)"')):
        pts = list(along(OUTLINES[name]))
        glow = f'<g transform="{FIT}"><path d="{d}" {extra} stroke="#e11d00" stroke-width="6"/></g>'
        edge = "#ffd23a"
        if name == "pointer":
            top = f'<g transform="{FIT}"><path d="{d}" fill="black" stroke="{edge}" stroke-width="1.3"/></g>'
        else:
            top = (f'<g transform="{FIT}"><path d="{d}" {extra} stroke="{edge}" stroke-width="3.6"/>'
                   f'<path d="{d}" {extra} stroke="black" stroke-width="2"/></g>')
        write(f"{name}-{i:02d}", glow + flames(pts, t) + top)

# ---------- hand: a cartoon human hand ----------
SKIN, EDGE = "#f1b98f", "#3b1f14"

def limbs(parts):
    line = lambda p, c, extra: f'<path d="M{p[0]} {p[1]}L{p[2]} {p[3]}" stroke="{c}" stroke-width="{p[4]+extra}"/>'
    return "".join(line(p, EDGE, 1.2) + line(p, SKIN, 0) for p in parts)

def pointing(wiggle, press=0):
    body = [(13, 19, 13.5, 22, 6), (11.5, 16, 15.5, 16, 6.5)]
    fingers = [(13.3, 11.5 + wiggle, 13.3, 15, 3), (16, 12.3 - wiggle, 16, 15.5, 3), (18.4, 13.3 + wiggle, 17.8, 16.5, 2.6)]
    thumb = [(10, 18, 6.3, 14 + wiggle, 3.2)]
    index = [(10.3, 4 + press, 10.3, 15, 3.5)]
    nail = f'<path d="M10.3 {4+press}v1.2" stroke="#ffe3d3" stroke-width="1.7"/>'
    palm = f'<path d="M10.5 14.5h7v3.5l-2 2h-4z" fill="{SKIN}" stroke="{SKIN}" stroke-width="1.5"/>'
    return limbs(body + thumb + fingers + index) + palm + nail

TILT = "translate(12 12) scale(0.9) rotate(-30) translate(-12 -12)"

def fingertip():   # where the index finger ends up after TILT, on a 256 grid
    x, y, a = (10.3 - 12) * 0.9, (2.3 - 12) * 0.9, math.radians(-30)
    return (round((12 + x * math.cos(a) - y * math.sin(a)) * 256 / 24),
            round((12 + x * math.sin(a) + y * math.cos(a)) * 256 / 24))

def draw_hand(i):
    w = math.sin(2 * math.pi * i / FRAMES)
    write(f"pointer-{i:02d}", f'<g transform="{TILT}">{pointing(0.5 * w)}</g>')
    write(f"hand-{i:02d}", f'<g transform="{TILT}">{pointing(0, 1.6 * max(w, 0))}</g>')   # tapping
    write(f"text-{i:02d}", f'<path d="{TEXT}" stroke="{SKIN}" stroke-width="4"/><path d="{TEXT}" stroke="{EDGE}" stroke-width="1.6"/>')
    open_hand = [(12, 20, 12, 22, 5.5), (10.5, 16, 13.5, 16, 7), (8.8, 13, 7.6, 6, 2.6), (11.2, 12, 11, 3.5, 2.6),
                 (13.6, 12, 14.2, 4.5, 2.6), (15.6, 13.5, 17.6, 8, 2.4), (9, 17.5, 4.5, 13.5, 2.8)]
    write(f"wait-{i:02d}", f'<g transform="rotate({18*w} 12 21)">{limbs(open_hand)}'
          f'<path d="M9 13.5h6.5v4l-2 1.5H10z" fill="{SKIN}" stroke="{SKIN}" stroke-width="1.5"/></g>')

# ---------- dragon: wagging tail, fire breath on links, flapping wings while loading ----------
CYAN, DEEP, INK = "#2ee6ea", "#127f86", "#06141c"

def poly(points, fill, width=0.5):
    d = "M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in points) + "Z"
    return f'<path d="{d}" fill="{fill}" stroke="{INK}" stroke-width="{width}"/>'

def bezier(p, u):
    return tuple((1-u)**3*p[0][k] + 3*(1-u)**2*u*p[1][k] + 3*(1-u)*u*u*p[2][k] + u**3*p[3][k] for k in (0, 1))

def body(path, t, thick, wag):
    """Tapered body with back spikes; the wave grows toward the tail."""
    pts = []
    for n in range(61):
        u = n / 60
        x, y = bezier(path, u)
        s = wag * u * u * math.sin(2 * math.pi * t - u * 4)
        pts.append((x - s * 0.7, y + s * 0.7, thick * (1 - u) + 0.55))
    out = ""
    for n in range(6, 52, 8):
        (x, y, r), (nx, ny, _) = pts[n], pts[n + 3]
        dx, dy = nx - x, ny - y
        k = math.hypot(dx, dy) or 1
        px, py = dy / k, -dx / k   # points out of the back
        out += poly([(x, y), (x + px * (r + 1.5) + dx * 0.5, y + py * (r + 1.5) + dy * 0.5), (nx, ny)], DEEP, 0.3)
    out += "".join(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r+0.3:.2f}" fill="{INK}"/>' for x, y, r in pts)
    out += "".join(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{CYAN}"/>' for x, y, r in pts)
    (x, y, _), (bx, by, _) = pts[-1], pts[-6]
    k = math.hypot(x - bx, y - by) or 1
    dx, dy = (x - bx) / k, (y - by) / k
    return out + poly([(x + dx * 2.2, y + dy * 2.2), (x - dy * 1.3, y + dx * 1.3), (x + dy * 1.3, y - dx * 1.3)], CYAN, 0.3)

def head(x, y, scale=1.0, jaw=0.0):
    """Head seen from the side; (x, y) is the snout tip, facing up-left."""
    shapes = poly([(5, -1.6), (11.5, -4.2), (7.5, -0.6)], DEEP) + poly([(5.5, 1.6), (11, 4.4), (6.5, 2.8)], DEEP)
    shapes += poly([(0.4, 0.3 + jaw), (4.5, 1 + jaw * 0.5), (7, 2.6), (3.5, 2.2 + jaw)], DEEP)   # lower jaw
    shapes += poly([(0, 0), (2.8, -1.5), (5.6, -2.6), (8, -1), (7.6, 2), (4.5, 1)], CYAN)
    shapes += f'<circle cx="4.7" cy="-0.9" r="0.75" fill="{INK}"/><circle cx="4.5" cy="-1.1" r="0.28" fill="#fff"/>'
    return f'<g transform="translate({x} {y}) rotate(45) scale({scale})">{shapes}</g>'

def wing(x, y, angle, mirror=1, scale=1.0):
    shape = [(0, 0), (3, -5), (9.5, -7), (8.2, -3.6), (9, -1), (6.4, -1.8), (6.2, 1.2), (3.8, -0.4), (2.4, 2)]
    bones = "".join(f'<path d="M0 0L{a} {b}" stroke="{CYAN}" stroke-width="0.6"/>' for a, b in ((9.5, -7), (9, -1), (6.2, 1.2)))
    return (f'<g transform="translate({x} {y}) scale({mirror * scale} {scale}) rotate({angle:.1f})">'
            f'{poly(shape, DEEP)}{bones}</g>')

def draw_dragon(i):
    t = i / FRAMES
    w = math.sin(2 * math.pi * t)

    # arrow: snout is the click point, tail wags
    path = [(6.5, 7), (15, 9), (6, 18), (18, 18.5)]
    write(f"pointer-{i:02d}", wing(10, 10.5, -8 + 14 * w, scale=0.85) + body(path, t, 2.1, 3) + head(2, 2))

    # link: flames shoot from the mouth, the flame tip is the click point
    fire = ""
    for color, k in (("#e11d00", 1.0), ("#ff7a00", 0.7), ("#ffe14a", 0.4)):
        j = 0.7 * math.sin(4 * math.pi * t + k * 5)   # flicker
        side = [(10, 10), (10 - 2 * k, 10 + k), (7, 7 + 4.5 * k + j), (6, 6 + 1.5 * k), (3.5, 3.5 + 3.5 * k - j), (2, 2)]
        other = [(y, x) for x, y in reversed(side[1:-1])]
        fire += poly(side + other, color, 0)
    tail = [(14, 14.5), (21, 15), (14, 21), (21, 21)]
    write(f"hand-{i:02d}", fire + body(tail, t, 1.8, 1.6) + head(9.6, 9.6, 0.85, jaw=1.6))

    # loading: front view, both wings flapping, tail swinging
    flap = 22 * w - 4
    swing = 3.5 * w
    front = wing(10.5, 12, flap, -1, 0.9) + wing(13.5, 12, flap, 1, 0.9)
    front += (f'<path d="M12 15C12 19 {12+swing} 19 {12+swing*1.4:.2f} 22" stroke="{INK}" stroke-width="2.6"/>'
              f'<path d="M12 15C12 19 {12+swing} 19 {12+swing*1.4:.2f} 22" stroke="{CYAN}" stroke-width="1.8"/>')
    front += f'<ellipse cx="12" cy="13" rx="2.6" ry="4" fill="{CYAN}" stroke="{INK}" stroke-width="0.5"/>'
    front += poly([(10.5, 6), (8, 2.5), (11.5, 5)], DEEP) + poly([(13.5, 6), (16, 2.5), (12.5, 5)], DEEP)
    front += poly([(12, 11), (9.3, 7.5), (10.2, 4.8), (13.8, 4.8), (14.7, 7.5)], CYAN)
    front += f'<circle cx="10.8" cy="7" r="0.6" fill="{INK}"/><circle cx="13.2" cy="7" r="0.6" fill="{INK}"/>'
    write(f"wait-{i:02d}", front)

    write(f"text-{i:02d}", f'<path d="{TEXT}" stroke="{INK}" stroke-width="3.8"/><path d="{TEXT}" stroke="{CYAN}" stroke-width="2"/>')

for i in range(FRAMES):
    if theme == "fire":
        draw_fire(i); continue
    if theme == "hand":
        draw_hand(i); continue
    if theme == "dragon":
        draw_dragon(i); continue
    s = i / FRAMES
    save(f"pointer-{i:02d}", s, f'<path d="{POINTER}" fill="black" stroke="url(#g)" stroke-width="1.8"/>')
    save(f"hand-{i:02d}", s, line(HAND, 4))
    save(f"text-{i:02d}", s, line(TEXT, 4))
    save(f"wait-{i:02d}", s, line(ARC, 4.5, f'transform="rotate({i*30} 12 12)"'))

title = f"Zed-{theme.title()}"
toml = f'''[theme]
name = "{title}"
comment = "Big {theme} cursor"
website = "https://github.com/Rell-git/big-cursor"

[config]
bitmaps_dir = "png"
out_dir = "dist"
platforms = ["x11"]

[cursors.fallback_settings]
x11_sizes = [{size}]
x11_delay = {70 if theme == "fire" else 80}
'''
# name, x11 name, hotspot (on a 256 grid), aliases
for name, x11, x, y, links in [
    ("pointer", "left_ptr", 43, 43, ["default", "arrow", "top_left_arrow"]),
    ("hand", "hand2", 85, 22, ["pointer", "hand1", "pointing_hand"]),
    ("text", "xterm", 128, 128, ["text", "ibeam"]),
    ("wait", "watch", 128, 128, ["wait"]),
]:
    if theme == "hand" and name in ("pointer", "hand"):
        x, y = fingertip()
    if theme == "dragon" and name in ("pointer", "hand"):
        x, y = 21, 21   # (2, 2) on the 24 grid
    if theme == "fire":   # follow the shrunken shape
        x, y = round((1.5 + x * 24 / 256 * 0.72) * 256 / 24), round((6 + y * 24 / 256 * 0.72) * 256 / 24)
    toml += f'''
[cursors.{name}]
png = "{name}-*.png"
x_hotspot = {x * size // 256}
y_hotspot = {y * size // 256}
x11_name = "{x11}"
x11_symlinks = {links}
'''
import extras
toml += extras.build(globals())
pathlib.Path("build.toml").write_text(toml)