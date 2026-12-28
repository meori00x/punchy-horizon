# Punchy for Horizon-Android (your phone app)

Your phone app is [GoyDevv/Horizon-Android](https://github.com/GoyDevv/Horizon-Android).
This mod targets that exact app (`23ac685`) the same way the PC file
targets your Horizon-Offline-Launcher fork.

## Why the imported `.hnmod` "does nothing" — and the fix

Horizon-Android only executes code **compiled into the app itself**. Its
built-in mods (zoom, minimap, recipes…) live inside the app for exactly
that reason. An imported `.hnmod` is read by the dynamic loader, shown in
the Mods list, and then never run — so Punchy importing fine but doing
nothing is the app's behavior, not a broken mod file (the same bundle
runs under your PC launcher, which builds it into the game).

The fix is the same one those built-in mods use: **compile Punchy into
Horizon-Android** with `horizon-mixins`, then build the app with
Horizon-Android's own pipeline.

1. Repo → **Actions → Horizon-Android + Punchy APK → Run workflow**
   (ABI `arm64-v8a` fits almost every phone; a `v*` tag also attaches the
   APK to a Release).
2. Download the **`horizon-android-punchy-arm64-v8a`** artifact:
   `Horizon-Android-Punchy-arm64-v8a.apk`.
3. **Uninstall your current Horizon-Android first** (this build is signed
   with a fresh key; worlds in the old app's private data don't carry
   over — back them up first if needed), then install the APK.
4. Punchy is already inside: **Options > Mods** shows
   **Punchy! Moves (Rust preview) 0.2.0**, animations run automatically,
   settings under Options > Mods > Punchy Rust.

The `.hnmod` files (`punchy-rust-preview-0.2.0-android.hnmod` for
launcher-built variants, `…0.2.0.hnmod` for PC) are still packed by the
**Mod bundles** workflow for builds that compile native mods.

## Controls on your phone

Animations (combat, mining, eating/drinking, shield, inspect) run
automatically. For F-key actions, add custom touch buttons in
Horizon-Android's control editor bound to these keyboard keys:

| Action | Bind a touch button to |
|---|---|
| Inspect held item (F6) | `key.keyboard.f6` |
| Reload animations (F7) | `key.keyboard.f7` |
| Live HUD editor (F9) | `key.keyboard.f9` |
| Editor: switch category | `key.keyboard.tab` |
| Editor: select parameter | `key.keyboard.up` / `key.keyboard.down` |
| Editor: adjust value | `key.keyboard.left` / `key.keyboard.right` |
| Editor: reset one / all | `key.keyboard.backspace` / `key.keyboard.r` |

Bluetooth/USB keyboard or gamepad F-keys work too.

## Feature parity

Horizon-Android has **all 14 hooks** this mod uses — camera pose, FOV,
GUI render, turn, tick, key, settings, hand geometry, use/mining — so the
mobile build is the full mod: shoulder camera, F8 orbit, FOV override,
live editor, viewmodel settings. Only two game differences, handled in
`geometry.rs` via `#[cfg(target_os = "android")]`: no shader-pack item
ids (runs carry 0) and `resolve_item` without the CIT hand argument;
its `hand_geometry` returns a bare vertex list (mobile `render.rs`).

## Build it yourself

Needs Rust 1.95, JDK 25 + 17, Android SDK platform 35 / build-tools
35.0.0 / NDK 28.2.13676358, Gradle 8.14 (CI above is the recipe):

```sh
git clone https://github.com/GoyDevv/Horizon-Android.git horizon-android
git -C horizon-android checkout 23ac68502adcbf2066f3352340197d4a7b602a27
git clone https://github.com/horizon-rust/horizon-mixins.git mixins-tool
git -C mixins-tool checkout 4b21053b491513f3991272cca1898e39889de06c
cargo build --locked --manifest-path mixins-tool/Cargo.toml -p horizon-mixins-cli
python3 tools/build_android_bundle.py --android --out dist/bundle-android \
  --mixins-bin "$PWD/mixins-tool/target/debug/horizon-mixins" \
  --workspace "$PWD/horizon-android" --apply --stage-out "$PWD/horizon-android-modded"
rsync -a --exclude .git horizon-android-modded/ horizon-android/
cd horizon-android
python3 tools/android_prepare.py --java-home "$JAVA_HOME_25"
python3 tools/android_build.py --abi arm64-v8a --public --profile release \
  --sdk "$ANDROID_HOME" --java-home "$JAVA_HOME_17" --gradle gradle \
  --ndk-version 28.2.13676358 --build-tools-version 35.0.0
# APK: .local/android/apk/arm64-v8a/horizon-android-public.apk
```

Keeping pins fresh: update the SHAs in both `horizon-mixin.toml` files,
`PINS` in `tools/build_android_bundle.py`, both workflows,
`tools/package.py` (`PIN`) and `release-manifest.json` together.
