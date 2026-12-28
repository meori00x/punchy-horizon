# Punchy mod for mobile Horizon

Same mod as on PC — a `.hnmod` file you add to Horizon's mods and enable.
Nothing to compile or sideload separately: install it exactly like the
desktop mod.

## Which file

| Your Horizon | Mod file |
|---|---|
| PC (Horizon-Offline-Launcher) | `punchy-rust-preview-0.2.0.hnmod` |
| Mobile (Android Horizon) | `punchy-rust-preview-0.2.0-android.hnmod` |

Both come from the **Mod bundles (.hnmod PC + mobile)** workflow in
GitHub Actions: run it (or push
a `v*` tag), then download the **`punchy-horizon-mods`** artifact — or grab
the files from the tag's Release. The mobile file targets the Horizon
Android game code (Starling Android branch `fa548eb`) the same way the PC
file targets the Offline Launcher fork (`280c0ed`).

## Install (mobile, same as PC)

1. Open your mobile Horizon → **Mods** (Options > Mods).
2. Add/import `punchy-rust-preview-0.2.0-android.hnmod`.
3. Enable **Punchy! Moves (Rust preview) 0.2.0**, let it build, play.

> Note: stock Starling Android releases currently answer
> “Native .hnmod temporarily unsupported on Android; built-in mods are
> available” — on those builds Punchy has to be compiled into the app
> (that's the separate built-in-mods route, not this file). On mobile
> Horizon builds with native-mod (.hnmod) support — e.g. builds from the
> Horizon-Offline-Launcher fork, the app this repo targets — the file
> installs and works just like on PC.

## Controls on mobile

All Punchy animations (combat, mining, eating/drinking, shield, inspect
poses) and arm/item viewmodel work automatically. Adjustments:
**Options > Mods > Punchy Rust > Settings** (tap the stepping buttons).

For the F-key actions, add **Custom Buttons** in your mobile controls
editor bound to these keyboard keys (Starling-style control editor:
add button → pick key):

| Action | Bind to |
|---|---|
| Inspect held item (F6) | `key.keyboard.f6` |
| Reload animations (F7) | `key.keyboard.f7` |
| Live HUD editor (F9) | `key.keyboard.f9` |
| Editor: category / select / adjust / reset | `tab`, `up`/`down`, `left`/`right`, `backspace`/`r` (`key.keyboard.*`) |

A Bluetooth/USB keyboard with F6–F9 works too — same handling as desktop.

## Mobile vs PC feature diff (v1)

The mobile Horizon base lacks the `native_camera_pose`,
`native_compute_fov` and `turn_player` hooks, so these Moves features are
PC-only for now: over-shoulder camera, F8 free-orbit camera, camera FOV
override. Everything first-person — the Punchy animations themselves,
viewmodel offsets, settings page, live editor — is in the mobile mod.
`geometry.rs` switches the three APIs the mobile base lacks (hand-pose
hook, shader-pack item ids, CIT hand argument) via
`#[cfg(target_os = "android")]`.

## Build the mod files yourself

```sh
python3 tools/build_android_bundle.py --android --out dist/bundle-android \
  --hnmod dist/punchy-rust-preview-0.2.0-android.hnmod
python3 tools/build_android_bundle.py --desktop --out dist/bundle-desktop \
  --hnmod dist/punchy-rust-preview-0.2.0.hnmod
```

To validate against the exact game sources (needs Rust 1.95):

```sh
git clone https://github.com/starling-client/starling.git starling
git -C starling checkout fa548eb7abe91c194d3780e4580b9746323cd606
git clone https://github.com/horizon-rust/horizon-mixins.git mixins-tool
git -C mixins-tool checkout 4b21053b491513f3991272cca1898e39889de06c
cargo build --locked --manifest-path mixins-tool/Cargo.toml -p horizon-mixins-cli
python3 tools/build_android_bundle.py --android --out dist/bundle-android \
  --mixins-bin "$PWD/mixins-tool/target/debug/horizon-mixins" \
  --workspace "$PWD/starling" --plan
```

Keeping pins fresh: update the SHAs in both `horizon-mixin.toml` files,
`.github/workflows/mod-bundles.yml`, `tools/package.py` (`PIN`) and
`PINS` in `tools/build_android_bundle.py` together — the CI `plan` step
fails fast with the exact missing target if a pin goes stale.
