# FIFA Mobile 18 (WebView build)

Android WebView shell around `app/assets/index.html` (the whole game UI), package `com.kareem.fifamobile18`, label "FIFA Mobile 18".

- `app/assets/` the web app: `index.html`, images, `loading.jpg` (loading screen art), font.
- `app/src/main/` manifest, launcher icon, `Main.java` (fullscreen immersive WebView, landscape).
- `original/` the `index.html` as received, for reference.
- `build.sh [versionCode] [versionName]` builds and signs `out/fifa-mobile-18.apk` (v1+v2+v3 signature). The signing key is NOT in this repo.

## Edit loop
1. Change files in `app/assets/` (most edits are in `index.html`).
2. `./build.sh <next versionCode> <name>`; always raise versionCode so the new APK installs over the old one.
3. Publish `out/fifa-mobile-18.apk` as a GitHub release.

Build 1 is signed with a new key, so the original install (signed with a different key) must be uninstalled once. After that every build updates in place.

## Changes from the original
- Match/game screen removed, plus every button that started it (VS Attack, Campaigns, Events tiles). Home grid re-laid out.
- Loading screen rebuilt from the supplied clip: full-bleed cover, animated bar with rotating captions, TAP TO PLAY.
- Titillium Web SemiBold (SIL OFL) used for the loading screen text.
