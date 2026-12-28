#!/bin/sh
# Rhythm Timer -> APK, ohne Android Studio und ohne Gradle.
# Copyright (C) 2026 Marvin Jaenich (ColdFro Games) · SPDX-License-Identifier: GPL-3.0-or-later
#
# Voraussetzungen (Ubuntu / Linux Mint / Debian / WSL):
#   sudo apt install aapt apksigner zipalign dalvik-exchange android-sdk-platform-23 ecj default-jdk
#
# Signieren:
#   Der Keystore liegt NICHT im Repo. Pfad über RT_KEYSTORE angeben
#   (Standard: ~/keys/rt.keystore). Das Passwort fragt apksigner ab,
#   oder du setzt es für diese Sitzung:  export RT_KS_PASS='...'
#
# Aufruf:  ./build.sh      ->  out/RhythmTimer.apk
set -e
cd "$(dirname "$0")"

AJ="${ANDROID_JAR:-/usr/lib/android-sdk/platforms/android-23/android.jar}"
KS="${RT_KEYSTORE:-$HOME/keys/rt.keystore}"

for tool in aapt ecj dalvik-exchange zipalign apksigner; do
    command -v "$tool" >/dev/null 2>&1 || { echo "Fehlt: $tool  (siehe Kopf dieser Datei)"; exit 1; }
done
[ -f "$AJ" ] || { echo "Fehlt: $AJ  (Paket android-sdk-platform-23)"; exit 1; }
[ -f "$KS" ] || { echo "Keystore nicht gefunden: $KS  (RT_KEYSTORE setzen)"; exit 1; }

rm -rf gen classes out classes.dex
mkdir -p gen classes out

aapt package -f -m -M AndroidManifest.xml -S res -A assets -I "$AJ" -J gen -F out/app.ap_
ecj -nowarn -proc:none -source 1.7 -target 1.7 -bootclasspath "$AJ" -d classes \
    src/com/marvin/rhythmtimer/MainActivity.java gen/com/marvin/rhythmtimer/R.java
dalvik-exchange --dex --output=classes.dex classes
cp out/app.ap_ out/app.unsigned.apk
aapt add out/app.unsigned.apk classes.dex >/dev/null
zipalign -f -p 4 out/app.unsigned.apk out/app.aligned.apk

if [ -n "$RT_KS_PASS" ]; then
    apksigner sign --ks "$KS" --ks-pass env:RT_KS_PASS --key-pass env:RT_KS_PASS \
        --min-sdk-version 21 --out out/RhythmTimer.apk out/app.aligned.apk
else
    apksigner sign --ks "$KS" --min-sdk-version 21 --out out/RhythmTimer.apk out/app.aligned.apk
fi

apksigner verify out/RhythmTimer.apk
rm -rf gen classes classes.dex out/app.ap_ out/app.unsigned.apk out/app.aligned.apk
ls -la out/RhythmTimer.apk
