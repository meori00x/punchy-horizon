# Punchy Horizon on Android (phone)

Punchy is compiled **into** the game (it replaces Horizon's first-person
hand rendering), so there is no `.hnmod` you can just drop into an existing
phone install. The phone deliverable is a complete APK: the Android Horizon
with Punchy already inside.

## Which Horizon is in the APK, and why

- Your app, [Horizon-Offline-Launcher](https://github.com/gerdaroot/Horizon-Offline-Launcher),
  is a **desktop** (Windows/Linux/macOS) launcher — it has no Android build.
  Its game is a fork of Horizon, and the **desktop** Punchy bundle now
  targets that fork exactly (`280c0ed`), so the mod works with your launcher
  setup on PC.
- For the **phone**, the APK is built from the
  [Starling](https://github.com/starling-client/starling) `android` branch —
  the working Android build of the same Horizon (offline play, no account,
  it prepares your own Minecraft 26.3 files on the device, touch + gamepad
  controls). Punchy's Android bundle (`mixins/punchy-android/`) is applied
  to Starling `fa548eb` with `horizon-mixins`, then Starling's own
  `tools/android_build.py` packages the APK in CI.

## Get the APK

1. In this repo on GitHub: **Actions → Android APK + desktop bundle → Run
   workflow** (ABI `arm64-v8a` fits almost every phone). Pushing a `v*` tag
   also builds it and attaches the APK to a Release.
2. Open the finished run and download the **`punchy-horizon-apk-arm64-v8a`**
   artifact. Inside: `Punchy-Horizon-arm64-v8a.apk` (+ `SHA256SUMS.txt`).
   The same run's `punchy-horizon-bundles` artifact has the desktop
   `punchy-rust-preview-0.2.0.hnmod` for the Offline Launcher fork.
3. The workflow first runs `horizon-mixins plan` against both pinned source
   trees — if a pin ever goes stale, that job fails in seconds with the
   exact target it could not find, instead of mid-build.

## Install on your phone

1. **Uninstall your current Horizon Android app first.** This APK uses the
   same package id (`dev.horizon.android`) but a different signing key, so
   Android refuses an overwrite. Worlds stored inside the old app are in
   its private data dir — back them up in-game/share them before
   uninstalling if you care about them; a fresh install starts clean.
2. Allow installing apps from your browser/files app, open the APK, install.
3. Launch it, let it prepare Minecraft 26.3 resources (same first-run flow
   as your current phone Horizon), pick a world/server — Punchy animations
   are already active. Verify under **Options > Mods**: the list now shows
   **Punchy! Moves (Rust preview) 0.2.0**.

## Controls on a phone (no keyboard)

Combat/mining/eating/drinking/shield animations and the arm/item viewmodel
work automatically. Adjustments live in **Options > Mods > Punchy Rust >
Settings** (tap-friendly; same stepping buttons as desktop).

The desktop F-keys are reached with Starling's control editor — add
**Custom Buttons** bound to these keys (editor: pause → controls →
customise, “add button”, pick the keyboard key):

| Action | Bind a custom button to |
|---|---|
| Inspect held item (F6) | `key.keyboard.f6` |
| Reload animations (F7) | `key.keyboard.f7` |
| Live HUD editor (F9) | `key.keyboard.f9` |
| Editor: switch category | `key.keyboard.tab` |
| Editor: select parameter | `key.keyboard.up` / `key.keyboard.down` |
| Editor: adjust | `key.keyboard.left` / `key.keyboard.right` |
| Editor: reset one / all | `key.keyboard.backspace` / `key.keyboard.r` |

A Bluetooth/USB keyboard or gamepad assigned to F6–F9 works too — the same
key handling as desktop.

## Not in the Android build (v1)

The Starling base lacks Horizon's `native_camera_pose`,
`native_compute_fov` and `turn_player` hooks, so these Moves features are
**desktop-only** for now: shoulder/third-person camera, F8 free-orbit
camera, and the camera FOV override. Everything first-person (the actual
Punchy animations, viewmodel offsets, live editor, settings page) is in.
The desktop bundle against the Offline Launcher fork keeps the full set.

## Build it yourself (PC)

Needs Rust 1.95, JDK 25 (prepare) + JDK 17 (signing), Android SDK/NDK
28.2.13676358, Gradle 8.14 — the CI workflow is the reference recipe.

```sh
git clone https://github.com/starling-client/starling.git starling
git -C starling checkout fa548eb7abe91c194d3780e4580b9746323cd606
git clone https://github.com/horizon-rust/horizon-mixins.git mixins-tool
git -C mixins-tool checkout 4b21053b491513f3991272cca1898e39889de06c
cargo build --locked --manifest-path mixins-tool/Cargo.toml -p horizon-mixins-cli

python3 tools/build_android_bundle.py --android --out dist/bundle-android \
  --mixins-bin "$PWD/mixins-tool/target/debug/horizon-mixins" \
  --workspace "$PWD/starling" --apply --stage-out "$PWD/starling-modded"
rsync -a --exclude .git starling-modded/ starling/

cd starling
mkdir -p .local/android
keytool -genkeypair -keystore .local/android/debug.keystore \
  -alias androiddebugkey -keyalg RSA -keysize 2048 -validity 10000 \
  -storepass android -keypass android -dname "CN=Punchy Horizon,O=Punchy,C=PH"
python3 tools/android_prepare.py --java-home "$JAVA_HOME_25"
python3 tools/android_build.py --abi arm64-v8a --public --profile release \
  --sdk "$ANDROID_HOME" --java-home "$JAVA_HOME_17" --gradle gradle \
  --ndk-version 28.2.13676358 --build-tools-version 35.0.0
# APK: .local/android/apk/arm64-v8a/horizon-android-public.apk
```

Desktop bundle for the Offline Launcher fork:

```sh
git clone https://github.com/gerdaroot/Horizon-Offline-Launcher.git offline
git -C offline checkout 280c0ed1227262fda4972902acc7302334e3574d
cargo build --locked --manifest-path mixins-tool/Cargo.toml -p horizon-mixins-cli
python3 tools/build_android_bundle.py --desktop --out dist/bundle-desktop \
  --mixins-bin "$PWD/mixins-tool/target/debug/horizon-mixins" \
  --workspace "$PWD/offline" --plan
python3 tools/package.py --horizon-source offline   # validates + writes dist/*.hnmod
```

## Keeping the pins fresh

When Starling or the Offline Launcher fork moves, update the three SHAs in:
`mixins/punchy/horizon-mixin.toml`, `mixins/punchy-android/horizon-mixin.toml`,
`.github/workflows/android-apk.yml` (`env`), and `PIN` in `tools/package.py`.
The `plan` job tells you immediately if a target moved.
