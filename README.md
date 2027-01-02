# Zed cursors

Big animated cursor themes for Linux, plus a box cursor that holds your own picture.

![dragon preview](assets/dragon-preview.gif)
![fire and hand preview](assets/fire-hand-preview.gif)

## Themes
| Theme | Look |
|---|---|
| rainbow | Black with moving rainbow edges |
| fire | Black with flickering flames |
| hand | A cartoon human hand: points, taps on links, waves while loading |
| dragon | Cyan dragon: wagging tail, breathes fire on links, flaps its wings while loading |

## Sizes
| Size | Use |
|---|---|
| 64 to 96 | Large but practical |
| 128 | Very large |
| 256 (default) | Huge |
| 384 to 512 | Extreme. Some displays and virtual machines may clip or ignore it |

Any number from 64 to 512 works.

## Download
    git clone https://github.com/Rell-git/big-cursor.git
    cd big-cursor

Already cloned? Run `cd big-cursor && git pull`.

## Requirements
| Distro | Command |
|---|---|
| Debian, Ubuntu, Kali, Mint | `sudo apt install python3 python3-venv libcairo2` |
| Fedora | `sudo dnf install python3 cairo` |
| Arch, Manjaro | `sudo pacman -S python cairo` |
| openSUSE | `sudo zypper install python3 libcairo2` |

Internet is needed on the first run.

## Setup
    bash build.sh dragon 256    # theme, then size

Run without `sudo`, then log out and back in.
Applies automatically on XFCE, GNOME, KDE Plasma, Cinnamon, MATE, Budgie and Hyprland.
On other desktops, select the theme in your cursor settings (window managers: set `XCURSOR_THEME` and `XCURSOR_SIZE`).

## Box cursor (your own picture)
    bash box.sh ~/Pictures/photo.png 192    # picture, then size
    bash box.sh                             # pick or type the path

Works with png, jpg, webp and animated gif. A small arrow sits on the top-left and
becomes a pointing hand over links. Size is 64 to 512 (default 192).

## Included cursors
Themes: arrow, link, text, loading, busy, help, move, resize (all directions), grab,
dragging, copy, link drop, not allowed and crosshair.
Box cursor: arrow and link only; the rest come from the system theme.

## Change theme or size
Run the command again with new values.

## Uninstall
Select the default cursor in settings, then `rm -rf ~/.icons/Zed-*`.

## Notes
Tested by building only; desktop behavior varies by distro and compositor.
Any other cursor comes from your system theme.
Arrow, hand, text and loader shapes from [Lucide](https://lucide.dev) (ISC license). >_