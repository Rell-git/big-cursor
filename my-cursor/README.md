# Zed cursors

Big animated cursor themes for Linux: arrow, link hand, text and loading.

## Themes
| Theme | Look |
|---|---|
| rainbow | Black with moving rainbow edges |
| neon | Black with green, cyan and pink glow colors |
| sunset | Black with coral, orange and purple |
| ocean | Black with blue and aqua |
| candy | Black with pastel pink, violet and blue |
| galaxy | Black with violet and deep blue |
| gold | Black with shifting gold |
| fire | Black with flickering flames |
| hand | A cartoon human hand: points, taps on links, waves while loading |

## Sizes
| Size | Use |
|---|---|
| 64 to 96 | Large but practical |
| 128 | Very large |
| 256 (default) | Huge |
| 384 to 512 | Extreme. Some displays and virtual machines may clip or ignore it |

Any number from 64 to 512 works.

## Download
    git clone https://github.com/YOUR_NAME/my-cursor.git
    cd my-cursor

Or on GitHub: **Code > Download ZIP**, unzip, and open a terminal in the folder.

## Requirements
| Distro | Command |
|---|---|
| Debian, Ubuntu, Kali, Mint | `sudo apt install python3 python3-venv libcairo2` |
| Fedora | `sudo dnf install python3 cairo` |
| Arch, Manjaro | `sudo pacman -S python cairo` |
| openSUSE | `sudo zypper install python3 libcairo2` |

Internet is needed on the first run.

## Setup
    bash build.sh fire 256     # theme, then size

Run without `sudo`, then log out and back in.
Applies automatically on XFCE, GNOME, KDE Plasma, Cinnamon, MATE, Budgie and Hyprland.
On other desktops, select the theme in your cursor settings (window managers: set `XCURSOR_THEME` and `XCURSOR_SIZE`).

## Change theme or size
Run the command again with new values.

## Uninstall
Select the default cursor in settings, then `rm -rf ~/.icons/Zed-*`.

## Notes
Tested by building only; desktop behavior varies by distro and compositor.
Other cursors (resize, etc.) come from your system theme.
Arrow, hand, text and loader shapes from [Lucide](https://lucide.dev) (ISC license).
