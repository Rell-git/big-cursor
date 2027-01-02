#!/usr/bin/env bash
# Usage: bash build.sh [theme] [size]     (no sudo)
# themes: rainbow fire hand dragon
# size:   64 to 512 (default 256)
set -euo pipefail
cd "$(dirname "$0")"
THEME="${1:-rainbow}"
SIZE="${2:-256}"
case "$THEME" in rainbow|fire|hand|dragon) ;; *) echo "Unknown theme: $THEME"; exit 1;; esac
[[ "$SIZE" =~ ^[0-9]+$ ]] && (( SIZE >= 64 && SIZE <= 512 )) || { echo "Size must be 64 to 512"; exit 1; }
NAME="Zed-${THEME^}"

deps() {
  echo "Missing Python or Cairo. Install them first:"
  echo "  Debian/Ubuntu/Kali/Mint: sudo apt install python3 python3-venv libcairo2"
  echo "  Fedora:                  sudo dnf install python3 cairo"
  echo "  Arch/Manjaro:            sudo pacman -S python cairo"
  echo "  openSUSE:                sudo zypper install python3 libcairo2"
  exit 1
}
command -v python3 >/dev/null || deps
[ -x .venv/bin/pip ] || { rm -rf .venv; python3 -m venv .venv || deps; }
source .venv/bin/activate
pip install -q clickgen cairosvg
python -c "import cairosvg" 2>/dev/null || deps

rm -rf png dist
if [ "$THEME" = dragon ]; then
  python dragon.py "$SIZE"     # new SVG set
else
  python make_png.py "$THEME" "$SIZE"
fi
ctgen build.toml > /dev/null
# anything still missing comes from the system theme instead of disappearing
printf '[Icon Theme]\nName=%s\nInherits=Adwaita\n' "$NAME" > "dist/$NAME/index.theme"
mkdir -p ~/.icons
rm -rf ~/.icons/"$NAME"
cp -r "dist/$NAME" ~/.icons/

# Apply to whichever desktop is running
DE="${XDG_CURRENT_DESKTOP:-}"
if command -v xrdb >/dev/null && [ -n "${DISPLAY:-}" ]; then
  printf 'Xcursor.theme: %s\nXcursor.size: %s\n' "$NAME" "$SIZE" | xrdb -merge
fi
case "$DE" in
  *XFCE*)
    xfconf-query -c xsettings -p /Gtk/CursorThemeSize -n -t int -s "$SIZE"
    xfconf-query -c xsettings -p /Gtk/CursorThemeName -n -t string -s default; sleep 1
    xfconf-query -c xsettings -p /Gtk/CursorThemeName -s "$NAME" ;;
  *GNOME*|*Unity*|*Budgie*)
    gsettings set org.gnome.desktop.interface cursor-theme "$NAME"
    gsettings set org.gnome.desktop.interface cursor-size "$SIZE" ;;
  *Cinnamon*)
    gsettings set org.cinnamon.desktop.interface cursor-theme "$NAME"
    gsettings set org.cinnamon.desktop.interface cursor-size "$SIZE" ;;
  *MATE*)
    gsettings set org.mate.peripherals-mouse cursor-theme "$NAME"
    gsettings set org.mate.peripherals-mouse cursor-size "$SIZE" ;;
  *KDE*)
    plasma-apply-cursortheme "$NAME" --size "$SIZE" ;;
  *Hyprland*)
    hyprctl setcursor "$NAME" "$SIZE" ;;
  *)
    echo "Desktop not detected. Choose $NAME (size $SIZE) in your settings." ;;
esac
echo "Installed $NAME at size $SIZE. Log out and back in."