#!/bin/bash
# FIFA Mobile 18 build: assets in app/assets -> signed APK out/fifa-mobile-18.apk
# usage: ./build.sh [versionCode] [versionName]
set -e
cd "$(dirname "$0")"
VC=${1:-1}; VN=${2:-1.0}
BT=${BT:-/tmp/sdk/bt/android-14}; AJ=${AJ:-/tmp/sdk/pf/android-34-ext12/android.jar}; JH=$(echo /tmp/sdk/jdk-17*)
KS=${KS:-$HOME/fifa/fifa.jks}
# keystore password: from KS_PASS env, or a local file outside the repo
KP=${KS_PASS:-$(cat "$HOME/fifa/ks.pass" 2>/dev/null)}
if [ -z "$KP" ]; then echo "KS_PASS not set (or ~/fifa/ks.pass missing)" >&2; exit 1; fi
rm -rf out && mkdir -p out/res out/gen out/cls
$BT/aapt2 compile --dir app/src/main/res -o out/res/
$BT/aapt2 link -o out/base.apk -I $AJ --manifest app/src/main/AndroidManifest.xml --min-sdk-version 24 --target-sdk-version 33 --version-code $VC --version-name $VN --java out/gen -A app/assets out/res/*.flat
$JH/bin/javac -encoding UTF-8 -source 8 -target 8 -bootclasspath $AJ:$BT/core-lambda-stubs.jar -d out/cls $(find app/src/main/java out/gen -name '*.java')
$BT/d8 --release --min-api 24 --lib $AJ --output out $(find out/cls -name '*.class')
cp out/base.apk out/unsigned.apk && (cd out && zip -q unsigned.apk classes.dex)
$BT/zipalign -f 4 out/unsigned.apk out/aligned.apk
[ -f "$KS" ] || $JH/bin/keytool -genkeypair -keystore "$KS" -storepass "$KP" -keypass "$KP" -alias fifa -keyalg RSA -keysize 2048 -validity 10000 -dname "CN=FIFA Mobile 18" >/dev/null 2>&1
$BT/apksigner sign --ks "$KS" --ks-pass pass:"$KP" --key-pass pass:"$KP" --min-sdk-version 23 --v1-signing-enabled true --v2-signing-enabled true --v3-signing-enabled true --out out/fifa-mobile-18.apk out/aligned.apk
$BT/apksigner verify --verbose --min-sdk-version 23 out/fifa-mobile-18.apk | grep -E "v[123] scheme"
ls -l out/fifa-mobile-18.apk
