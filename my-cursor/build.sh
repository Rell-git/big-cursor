#!/usr/bin/env bash
# Usage: ./build.sh                  build into ./dist
#        ./build.sh --install [size] build and install (size: 64, 96 or 128)
set -euo pipefail
cd "$(dirname "$0")"
THEME=Zed-Rainbow
SIZE="${2:-128}"

[ -d .venv ] || python3 -m venv .venv
source .venv/bin/activate
pip install -q clickgen cairosvg

rm -rf png dist
python make_png.py
ctgen build.toml

if [ "${1:-}" = "--install" ]; then
  mkdir -p ~/.icons
  rm -rf ~/.icons/$THEME
  cp -r dist/$THEME ~/.icons/
  if command -v xfconf-query >/dev/null; then   # Kali default desktop (XFCE)
    xfconf-query -c xsettings -p /Gtk/CursorThemeName -n -t string -s "$THEME"
    xfconf-query -c xsettings -p /Gtk/CursorThemeSize -n -t int -s "$SIZE"
    echo "Applied $THEME at size $SIZE. Log out and back in."
  else
    echo "Installed. Select $THEME in your cursor settings."
  fi
fi
