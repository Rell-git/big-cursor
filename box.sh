#!/usr/bin/env bash
# Box cursor: your own picture in a box, with a small arrow on the top-left
# that turns into a pointing hand over links.
# Usage: bash box.sh [image] [size]     (no sudo)
#   image: png, jpg, webp or gif (gif stays animated). Leave it out to pick one.
#   size:  64 to 512 (default 192)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
IMG="${1:-}"
SIZE="${2:-192}"

if [ -z "$IMG" ]; then
  if command -v zenity >/dev/null; then
    IMG="$(zenity --file-selection --title="Pick an image for your cursor")"
  else
    read -rp "Path of your image: " IMG
  fi
fi
[ -f "$IMG" ] || { echo "Image not found: $IMG"; exit 1; }
[[ "$SIZE" =~ ^[0-9]+$ ]] && (( SIZE >= 64 && SIZE <= 512 )) || { echo "Size must be 64 to 512"; exit 1; }
IMG="$(realpath "$IMG")"

[ -x "$HERE/.venv/bin/pip" ] || python3 -m venv "$HERE/.venv"
source "$HERE/.venv/bin/activate"
pip install -q clickgen

WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
cd "$WORK"

python - "$IMG" "$SIZE" <<'PY'
import math, sys
from PIL import Image, ImageDraw, ImageOps, ImageSequence

path, size = sys.argv[1], int(sys.argv[2])
S = size * 4                                   # draw big, then shrink for smooth edges
line = S // 50
tip = line                                     # arrow tip = click point
source = Image.open(path)
frames = []

def arrow(draw):
    a = S * 0.28
    points = [(tip + x * a, tip + y * a) for x, y in ((0, 0), (0, 1), (0.28, 0.74), (0.72, 0.68))]
    draw.line(points + points[:2], fill="white", width=line * 2, joint="curve")
    draw.polygon(points, fill="black")

def pointing_hand(draw):
    a, turn = S * 0.42, math.radians(35)       # fingertip is (0, 0), tilted to the top-left
    def at(x, y):
        return (tip + (x * math.cos(turn) + y * math.sin(turn)) * a,
                tip + (-x * math.sin(turn) + y * math.cos(turn)) * a)
    parts = [(0, .08, 0, .66, .16), (.16, .48, .16, .70, .15), (.31, .52, .31, .73, .15),
             (.45, .57, .43, .76, .14), (.06, .77, .34, .77, .30), (.01, .82, -.19, .60, .15)]
    for edge, color in ((line, "black"), (0, "white")):     # outline first, then fill
        for x1, y1, x2, y2, w in parts:
            p, q, r = at(x1, y1), at(x2, y2), w * a / 2 + edge
            draw.line([p, q], fill=color, width=int(2 * r))
            for cx, cy in (p, q):
                draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)
for n, frame in enumerate(ImageSequence.Iterator(source)):
    if n == 60:
        break
    pic = ImageOps.exif_transpose(frame.copy()).convert("RGBA")
    canvas = Image.new("RGBA", (S, S))
    draw = ImageDraw.Draw(canvas)
    start = int(S * 0.13)
    draw.rounded_rectangle([start, start, S - 1, S - 1], radius=S // 14, fill="white", outline="black", width=line)
    pic = ImageOps.contain(pic, (S - start - line * 6,) * 2, Image.LANCZOS)   # whole image, no cropping
    mid = (start + S) // 2
    canvas.alpha_composite(pic, (mid - pic.width // 2, mid - pic.height // 2))
    for name, pointer in (("box", arrow), ("link", pointing_hand)):
        art = canvas.copy()
        pointer(ImageDraw.Draw(art))
        art.resize((size, size), Image.LANCZOS).save(f"{name}-{n:02d}.png")
    frames.append(source.info.get("duration") or 100)

hot = round(tip / 4)
suffix = "*" if len(frames) > 1 else "00"
delay = max(20, sum(frames) // len(frames))
toml = f'''[theme]
name = "Zed-Box"
comment = "Picture box cursor"
website = "https://github.com/Rell-git/big-cursor"

[config]
bitmaps_dir = "."
out_dir = "dist"
platforms = ["x11"]

[cursors.fallback_settings]
x11_sizes = [{size}]
x11_delay = {delay}
'''
for name, image, links in (("left_ptr", "box", ["default", "arrow", "top_left_arrow"]),
                           ("hand2", "link", ["pointer", "hand1", "pointing_hand"])):
    toml += f'''
[cursors.{name}]
png = "{image}-{suffix}.png"
x_hotspot = {hot}
y_hotspot = {hot}
x11_name = "{name}"
x11_symlinks = {links}
'''
open("build.toml", "w").write(toml)
PY

ctgen build.toml > /dev/null
printf '[Icon Theme]\nName=Zed-Box\nInherits=Adwaita\n' > dist/Zed-Box/index.theme
mkdir -p ~/.icons
rm -rf ~/.icons/Zed-Box
cp -r dist/Zed-Box ~/.icons/

NAME=Zed-Box
if command -v xrdb >/dev/null && [ -n "${DISPLAY:-}" ]; then
  printf 'Xcursor.theme: %s\nXcursor.size: %s\n' "$NAME" "$SIZE" | xrdb -merge
fi
case "${XDG_CURRENT_DESKTOP:-}" in
  *XFCE*)
    xfconf-query -c xsettings -p /Gtk/CursorThemeSize -n -t int -s "$SIZE"
    xfconf-query -c xsettings -p /Gtk/CursorThemeName -n -t string -s default; sleep 1
    xfconf-query -c xsettings -p /Gtk/CursorThemeName -s "$NAME" ;;
  *GNOME*|*Unity*|*Budgie*)
    gsettings set org.gnome.desktop.interface cursor-theme "$NAME"
    gsettings set org.gnome.desktop.interface cursor-size "$SIZE" ;;
  *KDE*)
    plasma-apply-cursortheme "$NAME" --size "$SIZE" ;;
  *)
    echo "Choose $NAME (size $SIZE) in your cursor settings." ;;
esac
echo "Installed $NAME at size $SIZE. Log out and back in."