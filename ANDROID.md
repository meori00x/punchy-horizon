# Punchy mod for Horizon-Android (your phone app)

Your phone app is [GoyDevv/Horizon-Android](https://github.com/GoyDevv/Horizon-Android),
and this mod is now aimed straight at it: `punchy-rust-preview-0.2.0-android.hnmod`
targets that exact game code (`23ac685`), the same way the PC file targets
your Horizon-Offline-Launcher fork. Same mod, same install flow as PC.

## Get the mod file

GitHub repo → **Actions → Mod bundles (.hnmod PC + mobile) → Run workflow**
(or push a `v*` tag) → download the **`punchy-horizon-mods`** artifact.
Inside:

| File | For |
|---|---|
| `punchy-rust-preview-0.2.0.hnmod` | PC — Horizon-Offline-Launcher |
| `punchy-rust-preview-0.2.0-android.hnmod` | **Your phone — Horizon-Android** |

The workflow first validates both bundles with `horizon-mixins plan`
against the pinned game sources, so a stale pin fails in seconds with the
exact target name, before anything is packed.

## Install on your phone

1. In Horizon-Android: **Mods → Import file** and pick
   `punchy-rust-preview-0.2.0-android.hnmod` (or paste its link in Mods
   search → Import .hmod).
2. Enable **Punchy! Moves (Rust preview) 0.2.0** in the Mods list.
3. Play — combat, mining, eating/drinking, shield and inspect animations
   run automatically, plus the arm/item viewmodel.

Settings: **Options > Mods > Punchy Rust > Settings** (tap-friendly
stepping buttons, same as PC).

> One honest note: Horizon-Android's dynamic-mod loader recognizes
> built-in feature mods (zoom, veinminer, …). Like every native mixin mod
> on PC, Punchy's code targets the game's hook points directly
> (`native_mods`, `hand_geometry`, `native_camera_pose`, … — all 14 are
> present in Horizon-Android), so it runs in builds with native-mod
> support the same way it does under your PC launcher.

## Controls on your phone

No keyboard needed for the animations themselves. For the F-key actions,
use Horizon-Android's custom on-screen button editor — add buttons bound
to these keyboard keys (same names as PC):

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

## Mobile vs PC, feature-wise

Horizon-Android has **all** the hooks this mod uses — including the
camera-pose, FOV and GUI hooks — so the mobile mod is full-featured:
shoulder/third-person camera, F8 free-orbit, FOV override, live editor,
settings page, hand-pose mods compatibility. The only two differences
from the PC game, handled in `geometry.rs` with
`#[cfg(target_os = "android")]`: no shader-pack item ids (runs carry 0)
and hand-item resolving without the CIT hand argument
(`resolve_item` instead of `resolve_item_in_hand`), plus the mobile
`hand_geometry` returning a bare vertex list (`mixins/punchy-android/render.rs`).

## Build the files yourself

```sh
python3 tools/build_android_bundle.py --android --out dist/bundle-android \
  --hnmod dist/punchy-rust-preview-0.2.0-android.hnmod
python3 tools/build_android_bundle.py --desktop --out dist/bundle-desktop \
  --hnmod dist/punchy-rust-preview-0.2.0.hnmod
```

Validate against the exact sources (needs Rust 1.95):

```sh
git clone https://github.com/GoyDevv/Horizon-Android.git horizon-android
git -C horizon-android checkout 23ac68502adcbf2066f3352340197d4a7b602a27
git clone https://github.com/horizon-rust/horizon-mixins.git mixins-tool
git -C mixins-tool checkout 4b21053b491513f3991272cca1898e39889de06c
cargo build --locked --manifest-path mixins-tool/Cargo.toml -p horizon-mixins-cli
python3 tools/build_android_bundle.py --android --out dist/bundle-android \
  --mixins-bin "$PWD/mixins-tool/target/debug/horizon-mixins" \
  --workspace "$PWD/horizon-android" --plan
```

Keeping pins fresh: update the SHAs in both `horizon-mixin.toml` files,
`PINS` in `tools/build_android_bundle.py`,
`.github/workflows/mod-bundles.yml`, `tools/package.py` (`PIN`) and
`release-manifest.json` together.
