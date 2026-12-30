"""Draws the cursor frames (Lucide icon shapes) into ./png"""
import colorsys, pathlib, cairosvg

OUT = pathlib.Path("png"); OUT.mkdir(exist_ok=True)

POINTER = "M4.037 4.688a.495.495 0 0 1 .651-.651l16 6.5a.5.5 0 0 1-.063.947l-6.124 1.58a2 2 0 0 0-1.438 1.435l-1.579 6.126a.5.5 0 0 1-.947.063z"
HAND = ["M22 14a8 8 0 0 1-8 8", "M18 11v-1a2 2 0 0 0-2-2a2 2 0 0 0-2 2",
        "M14 10V9a2 2 0 0 0-2-2a2 2 0 0 0-2 2v1", "M10 9.5V4a2 2 0 0 0-2-2a2 2 0 0 0-2 2v10",
        "M18 11a2 2 0 1 1 4 0v3a8 8 0 0 1-8 8h-2c-2.8 0-4.5-.86-5.99-2.34l-3.6-3.6a2 2 0 0 1 2.83-2.82L7 15"]
TEXT = ["M17 22h-1a4 4 0 0 1-4-4V6a4 4 0 0 1 4-4h1", "M7 22h1a4 4 0 0 0 4-4v-1", "M7 2h1a4 4 0 0 1 4 4v1"]

def save(name, body):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke-linecap="round" stroke-linejoin="round">{body}</svg>'
    cairosvg.svg2png(bytestring=svg.encode(), write_to=str(OUT / f"{name}.png"), output_width=256, output_height=256)

def rainbow(shift):
    stops = ""
    for k in range(7):
        r, g, b = colorsys.hsv_to_rgb((k / 6 + shift) % 1, 0.9, 1)
        stops += f'<stop offset="{k/6:.3f}" stop-color="#{int(r*255):02x}{int(g*255):02x}{int(b*255):02x}"/>'
    return f'<defs><linearGradient id="g" gradientUnits="userSpaceOnUse" x1="2" y1="2" x2="22" y2="22">{stops}</linearGradient></defs>'

FRAMES = 24
for i in range(FRAMES):
    g = rainbow(i / FRAMES)
    # arrow: black body, rainbow edge
    save(f"pointer-{i:02d}", g + f'<path d="{POINTER}" fill="black" stroke="url(#g)" stroke-width="1.8"/>')
    # hand and text: rainbow edge around a black line
    for name, paths, fill in (("hand", HAND, "none"), ("text", TEXT, "none")):
        d = " ".join(paths)
        save(f"{name}-{i:02d}", g + f'<path d="{d}" stroke="url(#g)" stroke-width="4" fill="{fill}"/><path d="{d}" stroke="black" stroke-width="2"/>')
    spin = f'transform="rotate({i*15} 12 12)"'
    arc = "M21 12a9 9 0 1 1-6.219-8.56"
    save(f"wait-{i:02d}", g + f'<path d="{arc}" {spin} stroke="url(#g)" stroke-width="4.5"/><path d="{arc}" {spin} stroke="black" stroke-width="2"/>')
