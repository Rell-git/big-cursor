#!/usr/bin/env bash
# Box cursor: your own picture in a box, with a small arrow on the top-left.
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
import sys
from PIL import Image, ImageDraw, ImageOps, ImageSequence

path, size = sys.argv[1], int(sys.argv[2])
S = size * 4                                   # draw big, then shrink for smooth edges
line = S // 50
tip = line                                     # arrow tip = click point
source = Image.open(path)
frames = []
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
    a = S * 0.28                               # arrow length
    arrow = [(tip + x * a, tip + y * a) for x, y in ((0, 0), (0, 1), (0.28, 0.74), (0.72, 0.68))]
    draw.line(arrow + arrow[:2], fill="white", width=line * 2, joint="curve")
    draw.polygon(arrow, fill="black")
    canvas.resize((size, size), Image.LANCZOS).save(f"box-{n:02d}.png")
    frames.append(source.info.get("duration") or 100)

hot = round(tip / 4)
png = "box-*.png" if len(frames) > 1 else "box-00.png"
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
for name, links in (("left_ptr", ["default", "arrow", "top_left_arrow"]),
                    ("hand2", ["pointer", "hand1", "pointing_hand"])):
    toml += f'''
[cursors.{name}]
png = "{png}"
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
