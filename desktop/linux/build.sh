#!/bin/sh
# Rhythm Timer -> RhythmTimer-Linux.deb. Braucht nur dpkg-deb, das in Ubuntu, Mint und Debian steckt.
# Copyright (C) 2026 Marvin Jaenich (ColdFro Games) · SPDX-License-Identifier: GPL-3.0-or-later
# Aufruf:  sh desktop/linux/build.sh      ->  out/RhythmTimer-Linux.deb
set -e
cd "$(dirname "$0")/../.."
HIER=desktop/linux
VERSION=$(sed -n 's/.*name="version" content="\([0-9.]*\)".*/\1/p' assets/index.html)
[ -n "$VERSION" ] || { echo "Keine Version in assets/index.html"; exit 1; }
P=$(mktemp -d); trap 'rm -rf "$P"' EXIT
chmod 755 "$P"; mkdir -p out

install -Dm755 $HIER/rhythm-timer "$P/usr/bin/rhythm-timer"
install -Dm644 $HIER/rhythm-timer.desktop "$P/usr/share/applications/rhythm-timer.desktop"
install -Dm644 assets/index.html "$P/usr/share/rhythm-timer/index.html"
for f in icon-192.png icon-512.png; do install -Dm644 assets/icons/$f "$P/usr/share/rhythm-timer/icons/$f"; done
install -Dm644 assets/manifest.webmanifest "$P/usr/share/rhythm-timer/manifest.webmanifest"
for g in 192 512; do install -Dm644 assets/icons/icon-$g.png "$P/usr/share/icons/hicolor/${g}x$g/apps/rhythm-timer.png"; done
install -Dm644 NOTICE.md "$P/usr/share/doc/rhythm-timer/NOTICE.md"
gzip -9nc CHANGELOG.md > "$P/usr/share/doc/rhythm-timer/changelog.gz"; chmod 644 "$P/usr/share/doc/rhythm-timer/changelog.gz"
cat > "$P/usr/share/doc/rhythm-timer/copyright" <<'E'
Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/
Upstream-Name: Rhythm Timer
Upstream-Contact: ColdFro Games <hello@coldfrogames.online>
Source: https://github.com/MjDaDonP1/rhythm-timer

Files: *
Copyright: 2026 Marvin Jaenich (ColdFro Games)
License: GPL-3.0-or-later
Comment: Zusatzbedingungen nach Abschnitt 7 stehen in NOTICE.md.

License: GPL-3.0-or-later
 Dieses Programm ist freie Software: Du darfst es unter den Bedingungen der GNU General Public
 License, Version 3 oder später, weitergeben und verändern. Es kommt ohne jede Gewährleistung.
 .
 Der vollständige Text liegt auf Debian-Systemen in /usr/share/common-licenses/GPL-3.
E
chmod 644 "$P/usr/share/doc/rhythm-timer/copyright"
mkdir "$P/DEBIAN"
cat > "$P/DEBIAN/control" <<E
Package: rhythm-timer
Version: $VERSION
Architecture: all
Maintainer: ColdFro Games <hello@coldfrogames.online>
Installed-Size: $(du -sk "$P/usr" | cut -f1)
Depends: python3, python3-gi, gir1.2-gtk-3.0, gir1.2-webkit2-4.1 | gir1.2-webkit2-4.0
Recommends: gstreamer1.0-plugins-good, fonts-noto-color-emoji
Section: utils
Priority: optional
Homepage: https://coldfrogames.online
Description: Produktivitäts-Timer mit Aufwärmspielen
 Timer für Arbeit, Lesen, Meditation und Training. Vor jedem Durchgang holt dich
 ein kurzes Aufwärmspiel ab. Offline, ohne Konto und ohne Werbung.
E
dpkg-deb --root-owner-group -Zxz --build "$P" out/RhythmTimer-Linux.deb >/dev/null
ls -l out/RhythmTimer-Linux.deb
