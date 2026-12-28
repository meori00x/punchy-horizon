# Development

## Compatibility

- Minecraft: **26.3**.
- Bundle: **0.2.0** (Android phone support; desktop retarget below).
- Desktop Horizon: Horizon-Offline-Launcher fork `280c0ed1227262fda4972902acc7302334e3574d`
  (all 14 injections verified present with the pinned signatures).
- Android Horizon: Starling `android` branch `fa548eb7abe91c194d3780e4580b9746323cd606`
  (first-person animations/settings/editor; no camera-pose/FOV/turn hooks there).
- horizon-mixins: `4b21053b491513f3991272cca1898e39889de06c`.
- Previous pin (0.1.x): Horizon Nightly 2026-11-05 `66f3981`, mixins `5a64af93`.

Other revisions require validation. This native mod runs with the same account
permissions as Horizon; review its source before building it.

## Develop and package

Rust and Python 3.9+ are needed for development. Engine tests use bundled data
and checked-in numerical fixtures; no original JAR or decompiler is needed.

```sh
cargo test --locked
cargo clippy --locked --all-targets -- -D warnings
cargo fmt --check
rustfmt --edition 2024 --check mixins/punchy/geometry.rs mixins/punchy/render.rs
```

To build a bundle, check out the pinned Horizon source and run:

```sh
git clone https://github.com/gerdaroot/Horizon-Offline-Launcher.git horizon-source
git -C horizon-source checkout 280c0ed1227262fda4972902acc7302334e3574d
python3 tools/package.py --horizon-source horizon-source
```

For the mobile `.hnmod` (and a fast `horizon-mixins plan` check of both bundles),
see [ANDROID.md](ANDROID.md) and `.github/workflows/mod-bundles.yml`;
`tools/build_android_bundle.py` assembles the desktop/Android bundles.

The tool validates the exact `.hnmod` with Horizon's actual Bundle::read parser.
Output is in `dist/`. Add `--offline` to use cached Cargo dependencies.
The original license notices are included with the bundle. Source exports with
Horizon's `.horizon-revision` marker are accepted too.

The mixin application and game compilation must also pass: parser validation alone
does not check private gameplay APIs or rendering signatures. Unpack the bundle,
then use the pinned horizon-mixins CLI to apply its `mixins/` directory to a fresh
export of the pinned Horizon source. Build `horizon-client` and the
`horizon-client-lib` binary `horizon-ctl` from that generated stage.

`tools/runtime_smoke.py` can exercise a compiled native game with `--binary`,
`--ctl`, `--resources` and `--report`. It creates fresh temporary homes and a
throwaway world; it never uses the player's saves. See VALIDATION.md for scope.


Add `--viewmodel` to the runtime smoke command to exercise the real mod-settings
buttons, verify independent arm/item matrices, restart the game to check
persistence, and test both reset actions. It uses the same scratch game directory
for that restart. Numeric defaults, input validation, bounds and transform order
are also covered by engine tests in `viewmodel.rs`.
