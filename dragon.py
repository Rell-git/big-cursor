"""Ice dragon cursor set (64x64 SVG).
python dragon.py         -> writes svg/dragon/*.svg
python dragon.py SIZE    -> also writes ./png and ./build.toml for build.sh
"""
import math, pathlib, sys

FRAMES = 16
EDGE = "#0a4654"

def grad(i, *stops, kind="linear", attrs='x1="0" y1="0" x2="1" y2="1"'):
    body = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops)
    return f'<{kind}Gradient id="{i}" {attrs if kind == "linear" else ""}>{body}</{kind}Gradient>'

DEFS = "<defs>" + "".join((
    grad("skin", (0, "#e6fdff", 1), (.4, "#35dbe3", 1), (1, "#0b6577", 1)),
    grad("dark", (0, "#2bb8c6", 1), (1, "#084455", 1)),
    grad("wing", (0, "#a6f6fa", .92), (1, "#0f7f99", .62)),
    grad("ice", (0, "#ffffff", 1), (1, "#8fe9f2", 1)),
    grad("outer", (0, "#16a6d9", 1), (1, "#1542b8", 1), attrs='x1="0" y1="0" x2="1" y2="0"'),
    grad("mid", (0, "#c9fffb", 1), (1, "#14d3c4", 1), attrs='x1="0" y1="0" x2="1" y2="0"'),
    grad("core", (0, "#ffffff", 1), (1, "#b5f6ff", 1), attrs='x1="0" y1="0" x2="1" y2="0"'),
    grad("glow", (0, "#ffffff", 1), (.35, "#7ff6ff", .9), (1, "#19c8e0", 0), kind="radial"),
)) + "</defs>"

def path(d, fill="url(#skin)", stroke=EDGE, w=1.2, extra=""):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" {extra}/>'

def line(d, color="#d9fdff", w=.9, opacity=.8):
    return path(d, "none", color, w, f'opacity="{opacity}"')

def g(content, transform):
    return f'<g transform="{transform}">{content}</g>'

def glow(x, y, r, opacity=1):
    return f'<circle cx="{x}" cy="{y}" r="{r:.2f}" fill="url(#glow)" opacity="{opacity}"/>'

# ---------- dragon in side profile ----------
def head(jaw=0, mouth=False, blast=""):
    """Local coords: snout tip at (0,0), skull runs toward +x."""
    horns = (path("M21-8C27-14 35-16 44-13C37-12 33-9 29-4Z", "url(#ice)") +
             path("M27-4C32-7 37-6 41-2C36-3 33-1 30 2Z", "url(#ice)"))
    throat = (path("M2 2C9 1 17 1 23 2L21 7C14 8 7 6 2 2Z", "#06303c") + glow(16, 4.5, 8)) if mouth else ""
    lower = path("M3 2.5C9 3.5 16 3 23 2C24 6 21 8.5 17 8.5C11 8.5 6 6 3 2.5Z", "url(#dark)")
    upper = path("M0 0C1-4 5-5 10-5.5C13-9 18-11.5 23-10.5C28-9.5 31-6 31.5-1C28 2 24 3.5 20 3C14 2 7 3 1.5 2.5C.5 2 0 1 0 0Z")
    face = (line("M11-4C14-7.5 19-9 23-8") + line("M5-1.5C9 0 14 .5 19 0", EDGE, .8, .7) +
            path("M13-4.5C15.5-7 19-7 21-5.5C18.5-3.5 15.5-3 13-4.5Z", "#fff7b0", EDGE, .9) +
            path("M17.6-6.1C18.4-5 18.2-4.3 17.4-3.7C16.9-4.6 17-5.4 17.6-6.1Z", EDGE, "none", 0) +
            path("M3.5-2.8C4.5-3.6 5.8-3.4 6-2.6C5-2 4.2-2.1 3.5-2.8Z", EDGE, "none", 0))
    return horns + throat + g(lower, f"rotate({-jaw} 22 3)") + blast + upper + face

def body(t):
    s = 2.4 * math.sin(2 * math.pi * t)
    d = (f"M22 15C34 17 45 25 45 36C45 44 40 49 45 53C49 56 {54+s:.1f} 54 {59+s:.1f} {48-s:.1f}"
         f"C{61+s:.1f} {58-s:.1f} 51 64 42 60C31 55 35 45 30 38C27 32 22 28 17 21Z")
    belly = line("M19 22C26 28 31 33 33 40C35 47 34 53 44 58", "#effeff", 1.4, .75)
    fins = "".join(path(d, "url(#dark)") for d in (
        "M37 22C42 20 45 22 46 26C43 25 42 26 41 27Z", "M44 32C48 32 50 35 49 39C47 37 46 37 45 38Z"))
    return fins + path(d) + belly

def wing(t, lift=0):
    angle = lift + 5 * math.sin(2 * math.pi * t)
    membrane = path("M36 31C37 18 46 7 61 4C57 10 57 15 60 21C55 19 51 22 52 28C48 26 44 29 44 36C41 35 38 34 36 31Z",
                    "url(#wing)")
    ribs = line("M37 31C42 19 50 10 60 5") + line("M38 31C45 23 52 19 59 21") + line("M39 32C43 28 47 27 51 28")
    return g(membrane + ribs, f"rotate({angle:.1f} 37 31)")

def default(t):
    return body(t) + wing(t) + g(head(), "translate(4 4) rotate(45)")

def breath(t):
    a = 2 * math.pi * t
    w, v = 1.6 * math.sin(a * 2), 1.3 * math.cos(a * 2)
    outer = path(f"M0-1.5C6-3 9-{8+w:.1f} 16-7C20-6 22-{10+v:.1f} 27-8C24-5 25-3 29 {w:.1f}C25 2 24 5 27 {8+w:.1f}"
                 f"C21 7 19 {10-v:.1f} 14 7C9 5 6 3 0 1.5Z", "url(#outer)", "none", 0, 'opacity=".65"')
    mid = path(f"M0-1C5-2 9-{5.5-w:.1f} 14-4.5C18-3.5 20-{6+v:.1f} 24-4.5C21-2 23-.5 26 {v:.1f}C21 1 22 4 23 {5-w:.1f}"
               f"C18 3.5 16 6 11 4C7 3 4 2 0 1Z", "url(#mid)", "none", 0, 'opacity=".92"')
    core = path(f"M0-.9C5-1.5 9-{3.2+v/2:.1f} 14-2C17-1.2 19-2 22 {w/2:.1f}C18 .8 16 {3+w/2:.1f} 11 2C7 1.5 4 1.2 0 .9Z",
                "url(#core)", "none", 0)
    sparks = ""
    for k, (x, y, r) in enumerate(((22, -8, 1.2), (28, -3, .8), (29, 3, 1.3), (21, 9, .8), (26, 7, .6))):
        p = (t + k * .2) % 1
        sparks += (f'<circle cx="{x + 2.5*p:.1f}" cy="{y + y*.08*p:.1f}" r="{r*(1-.5*p):.2f}" fill="#d6fdff" '
                   f'stroke="#128bb5" stroke-width=".5"/>')
    return g(outer + mid + core + sparks, "translate(15 4.5) rotate(180) scale(1.65)")   # inside the head

def pointer(t):
    rear = g(wing(t, -10), "translate(3 2) scale(.94)") + g(body(t), "translate(17 16) scale(.73)")
    return rear + g(head(jaw=22, mouth=True, blast=breath(t)), "translate(26 21) rotate(45) scale(.72)")


# ---------- I-beam ----------
def text(t):
    d = ("M21 7C27 7 30 9 32 13C34 9 37 7 43 7C41 12 38 13 34.8 15C34 22 36.5 27 34.5 32C36.5 37 34 43 34.8 49"
         "C38 51 41 52 43 57C37 57 34 55 32 51C30 55 27 57 21 57C23 52 26 51 29.2 49C30 43 27.5 37 29.5 32"
         "C27.5 27 30 22 29.2 15C26 13 23 12 21 7Z")
    return path(d, "none", "#04222c", 4.5, 'opacity=".75"') + path(d, w=1) + line("M32 16C33 23 31 27 32 32C33 38 31 43 32 48")

# ---------- busy: curled dragon seen from above ----------
def wait(t):
    ring = (f'<circle cx="32" cy="32" r="27" fill="none" stroke="#0b6577" stroke-width="3" opacity=".3"/>' +
            g(path("M32 5C47 5 59 17 59 32C59 40 56 46 51 51C55 43 56 37 55 31C53 18 44 9 32 5Z", "url(#skin)", EDGE, 1) +
              glow(32, 5.5, 4.5) +
              path("M13 49C9 44 7 39 6 34C9 37 11 38 13 38C12 42 12 45 13 49Z", "url(#ice)", EDGE, .9),
              f"rotate({360*t:.1f} 32 32)"))
    wing_l = (path("M29 29C24 22 17 21 11 25C16 27 16 30 17 33C20 31 23 33 22 37C25 34 28 34 30 35Z", "url(#wing)") +
              line("M29 30C23 25 18 24 12 25") + line("M29 32C25 31 21 31 18 33"))
    curl = path("M28 24C25 33 24 42 31 47C37 51 46 48 45 40C43 45 38 45 35.5 42C33 38 35 31 36 24Z")
    skull = (path("M28 19C23 18 20 14 20 9C23 13 26 14 30 15Z", "url(#ice)") +
             path("M36 19C41 18 44 14 44 9C41 13 38 14 34 15Z", "url(#ice)") +
             path("M32 11C35 13 38.5 18 37.5 23C37 26 35 28 32 28C29 28 27 26 26.5 23C25.5 18 29 13 32 11Z") +
             path("M28 19.5C29.5 20 30.8 21.5 31 23.5C29 23 28 21.5 28 19.5Z", "#fff7b0", EDGE, .6) +
             path("M36 19.5C34.5 20 33.2 21.5 33 23.5C35 23 36 21.5 36 19.5Z", "#fff7b0", EDGE, .6) +
             line("M32 14C32.5 18 31.5 22 32 26"))
    return ring + wing_l + g(wing_l, "translate(64 0) scale(-1 1)") + curl + skull + line("M31 30C29 37 31 43 37 44")

# ---------- talons ----------
def grab(t):
    b = math.sin(2 * math.pi * t)
    claws = "".join(path(d, "url(#ice)", EDGE, 1) for d in (
        "M13 19C11 13 13 8 19 5C16.5 10 16.5 15 18 21Z", "M29 13C28.5 8 32 4 38 2.5C34 6 33 10 33 15Z",
        "M48 19C50 14 55 12.5 60 14C55.5 15.5 53 19 51 23Z", "M53 34C55.5 30 59 30 62 33C58.5 33.5 57 35.5 56 39Z"))
    fingers = "".join(path(d) for d in (
        "M23 41C16 37 12 29 13 19C16 19 18 20 19 22C19 27 22 31 29 33Z",
        "M26 34C25 26 26 18 29 12.5C31.5 12.5 33 14 33 15.5C33 21 35 27 37 33Z",
        "M35 33C38 26 42 21 48 18C50 19 51 21 51 22.5C49 28 47 33 42 39Z",
        "M40 42C46 41 51 38 53 33.5C55.5 35 56.5 37 56 39C54 45 49 49 41 50Z"))
    palm = path("M21 41C20 34 26 30 33 31C41 31 45 35 43.5 42C42.5 48 40 52 41 61C36 63 30 63 25 61C26 52 22 48 21 41Z")
    veins = line("M27 44C26 36 20 31 17 25") + line("M33 42C32 33 30 27 30 20") + line("M37 44C39 36 43 29 47 23")
    return g(claws + fingers + palm + veins + line("M28 52C31 54 35 54 38 52", EDGE, 1, .6), f"translate(0 {b:.2f})")

def grabbing(t):
    p = math.sin(2 * math.pi * t)
    orb = glow(32, 24, 19 + 2 * p) + path("M23 26C22 16 28 12 33 12C40 12 44 19 41 27Z", "url(#ice)", "#3bb9d6", .8)
    palm = path("M18 36C18 29 23 26 31 27C41 26 48 30 47 39C46 46 41 50 42 61C36 63 30 63 24 61C25 51 18 46 18 36Z")
    fingers = "".join(g(path("M18 34C16 24 22 19 27.5 22C31 25 30 32 27 36C23 39 19 38 18 34Z") +
                        line("M20 28C21 24 24 22 27 24") +
                        path("M22 35C20 40 22 45 27 47C25.5 43 26.5 39 27.5 35.5Z", "url(#ice)", EDGE, 1), f"translate({x} {y})")
                      for x, y in ((0, 0), (9.5, -2), (19, 0)))
    thumb = (path("M47 36C42 35 35 38 30 44C33 48 42 48 46 43Z") +
             path("M30 44C27 44 24 46 23 50C27 48 30 49 33 47Z", "url(#ice)", EDGE, 1))
    return orb + palm + fingers + thumb

# ---------- utility cursors ----------
ARROW_UP = ("M32 2.5C35 9 38 12 44 15.5C40 15.5 37 16 35.2 18C34.5 22 34.5 26 36 30L28 30C29.5 26 29.5 22 28.8 18"
            "C27 16 24 15.5 20 15.5C26 12 29 9 32 2.5Z")

def move(t):
    arrows = "".join(g(path(ARROW_UP) + line("M32 8L32 26"), f"rotate({a} 32 32)") for a in (0, 90, 180, 270))
    boss = path("M32 25C37 25 39 28 39 32C39 36 37 39 32 39C27 39 25 36 25 32C25 28 27 25 32 25Z", "url(#dark)")
    return arrows + boss + glow(32, 32, 5 + .8 * math.sin(2 * math.pi * t))

def resize(angle):
    def draw(t):
        d = ("M3 32C10 29 14 26 17 20C17 25 18 27.5 20 29C28 31 36 31 44 29C46 27.5 47 25 47 20C50 26 54 29 61 32"
             "C54 35 50 38 47 44C47 39 46 36.5 44 35C36 33 28 33 20 35C18 36.5 17 39 17 44C14 38 10 35 3 32Z")
        return g(path(d) + line("M10 31.5C22 33 42 33 54 31.5") + glow(32, 32, 4 + math.sin(2 * math.pi * t)),
                 f"rotate({angle} 32 32)")
    return draw

def not_allowed(t):
    ring = "M8 32a24 24 0 1 0 48 0a24 24 0 1 0-48 0"
    slash = "M12 14C15 12 17 12 19 14C28 24 40 36 52 50C50 52 48 52 45 50C34 40 22 28 12 19C11 17 11 15.5 12 14Z"
    return (line(ring, EDGE, 9, 1) + line(ring, "url(#skin)", 6.8, 1) + path(slash, w=1.1) +
            line("M15 15C27 27 39 39 49 49") + glow(15, 15, 4 + math.sin(2 * math.pi * t)))

def crosshair(t):
    arcs = "M18 14C22 11 25 10 28 10M36 10C39 10 42 11 46 14M50 18C53 22 54 25 54 28M54 36C54 39 53 42 50 46" \
           "M46 50C42 53 39 54 36 54M28 54C25 54 22 53 18 50M14 46C11 42 10 39 10 36M10 28C10 25 11 22 14 18"
    tick = "M32 25C30 19 28 13 28.5 4C31 6 33 6 35.5 4C36 13 34 19 32 25Z"
    ticks = "".join(g(path(tick, w=1), f"rotate({a} 32 32)") for a in (0, 90, 180, 270))
    return (line(arcs, EDGE, 4, 1) + line(arcs, "#6eeef5", 2, 1) + ticks +
            glow(32, 32, 5 + math.sin(2 * math.pi * t)) + '<circle cx="32" cy="32" r="1.4" fill="#04222c"/>')

def help_cursor(t):
    badge = path("M49 37C56 37 61 42 61 49C61 56 56 61 49 61C42 61 37 56 37 49C37 42 42 37 49 37Z", "url(#dark)", "#d9fdff", 1.3)
    mark = line("M45 45.5C45 40.5 53.5 40.5 53.5 45.5C53.5 49 49 48.5 49 52.5", "#ffffff", 3, 1) + \
           line("M49 56.5L49 56.6", "#ffffff", 3.4, 1)
    return g(default(t), "translate(.9 .9) scale(.78)") + badge + mark

# name: (drawing, hotspot, x11 name, other names)
CURSORS = {
    "default": (default, (4, 4), "left_ptr", ["default", "arrow", "top_left_arrow"]),
    "pointer": (pointer, (4, 4), "hand2", ["pointer", "hand1", "pointing_hand"]),
    "text": (text, (32, 32), "xterm", ["text", "ibeam"]),
    "wait": (wait, (32, 32), "watch", ["wait", "left_ptr_watch", "progress", "half-busy"]),
    "grab": (grab, (32, 32), "openhand", ["grab"]),
    "grabbing": (grabbing, (32, 32), "closedhand", ["grabbing", "dnd-none", "dnd-copy", "copy", "dnd-link", "alias", "link", "dnd-ask"]),
    "move": (move, (32, 32), "fleur", ["move", "all-scroll", "size_all", "dnd-move"]),
    "not-allowed": (not_allowed, (32, 32), "crossed_circle", ["not-allowed", "no-drop", "forbidden", "dnd-no-drop"]),
    "crosshair": (crosshair, (32, 32), "crosshair", ["cross", "tcross"]),
    "help": (help_cursor, (4, 4), "question_arrow", ["help", "whats_this", "left_ptr_help"]),
    "resize-ew": (resize(0), (32, 32), "sb_h_double_arrow",
                  ["ew-resize", "col-resize", "e-resize", "w-resize", "size_hor", "left_side", "right_side", "h_double_arrow"]),
    "resize-ns": (resize(90), (32, 32), "sb_v_double_arrow",
                  ["ns-resize", "row-resize", "n-resize", "s-resize", "size_ver", "top_side", "bottom_side", "v_double_arrow"]),
    "resize-nwse": (resize(45), (32, 32), "size_fdiag",
                    ["nwse-resize", "nw-resize", "se-resize", "top_left_corner", "bottom_right_corner", "bd_double_arrow"]),
    "resize-nesw": (resize(-45), (32, 32), "size_bdiag",
                    ["nesw-resize", "ne-resize", "sw-resize", "top_right_corner", "bottom_left_corner", "fd_double_arrow"]),
}

def svg(name, t=0):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">{DEFS}{CURSORS[name][0](t)}</svg>'

def main():
    out = pathlib.Path("svg/dragon"); out.mkdir(parents=True, exist_ok=True)
    for name in CURSORS:
        (out / f"{name}.svg").write_text(svg(name))
    if len(sys.argv) < 2:
        return
    import cairosvg
    size = int(sys.argv[1])
    pathlib.Path("png").mkdir(exist_ok=True)
    toml = ('[theme]\nname = "Zed-Dragon"\ncomment = "Ice dragon cursors"\nwebsite = "https://github.com/Rell-git/big-cursor"\n\n'
            '[config]\nbitmaps_dir = "png"\nout_dir = "dist"\nplatforms = ["x11"]\n\n'
            f'[cursors.fallback_settings]\nx11_sizes = [{size}]\nx11_delay = 60\n')
    for name, (_, (x, y), x11, links) in CURSORS.items():
        for i in range(FRAMES):
            cairosvg.svg2png(bytestring=svg(name, i / FRAMES).encode(), write_to=f"png/{name}-{i:02d}.png",
                             output_width=size, output_height=size)
        toml += (f'\n[cursors.{x11}]\npng = "{name}-*.png"\nx_hotspot = {x * size // 64}\ny_hotspot = {y * size // 64}\n'
                 f'x11_name = "{x11}"\nx11_symlinks = {[n for n in links if n != x11]}\n')
    pathlib.Path("build.toml").write_text(toml)

if __name__ == "__main__":
    main()
