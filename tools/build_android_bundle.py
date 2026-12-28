#!/usr/bin/env python3
"""Assemble a Punchy mixin bundle directory in .hnmod layout.

Desktop:  mixins/punchy/                -> targets Horizon-Offline-Launcher's
                                           Horizon fork (see ANDROID.md).
Android:  mixins/punchy/ overlaid with  -> targets the Starling Android
          mixins/punchy-android/           branch (working phone build).

The output directory is what `horizon-mixins plan|apply` consumes (the same
layout tools/package.py zips into a .hnmod for the desktop bundle).

Examples:
  python3 tools/build_android_bundle.py --android --out dist/bundle-android
  python3 tools/build_android_bundle.py --desktop --out dist/bundle-desktop \
      --mixins-bin /path/to/horizon-mixins --workspace /path/to/horizon-offline --plan
  python3 tools/build_android_bundle.py --android --out dist/bundle-android \
      --mixins-bin /path/to/horizon-mixins --workspace /path/to/starling \
      --apply --stage-out dist/starling-punchy
"""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENGINE = ('engine.rs', 'resources.rs', 'actions.rs', 'tuning.rs',
          'horizon_pose.rs', 'skeleton.rs', 'attachments.rs', 'playback.rs',
          'phases.rs', 'policy.rs', 'player.rs', 'viewmodel.rs', 'moves.rs')
ENGINE_CARGO = b'''[package]
name = "punchy-engine"
version = "3.1.0"
edition = "2024"
publish = false
[lib]
path = "engine.rs"
[dependencies]
glam = "0.30"
serde_json = "1.0.151"
zip = { version = "9.1.3", default-features = false, features = ["deflate"] }
'''


def assemble(out: Path, android: bool) -> None:
    source = ROOT / 'mixins' / 'punchy'
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    # Base helpers + manifest from the shared tree.
    for path in sorted(source.iterdir()):
        if path.is_file() and path.suffix == '.rs' and path.name not in ENGINE:
            shutil.copyfile(path, out / path.name)
    shutil.copyfile(source / 'horizon-mixin.toml', out / 'horizon-mixin.toml')
    if android:
        overlay = ROOT / 'mixins' / 'punchy-android'
        for path in sorted(overlay.iterdir()):
            if path.is_file() and path.suffix in ('.rs', '.toml'):
                shutil.copyfile(path, out / path.name)
    # Engine crate in the layout the manifest's [[crate]] path expects.
    engine = out / 'engine'
    engine.mkdir()
    for name in ENGINE:
        shutil.copyfile(source / name, engine / name)
    (engine / 'Cargo.toml').write_bytes(ENGINE_CARGO)
    data_src = source / 'data'
    for path in sorted(data_src.rglob('*')):
        if path.is_file():
            dest = engine / 'data' / path.relative_to(data_src)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, dest)
    print(f"bundle: {out} ({'android' if android else 'desktop'})")


PINS = {
    'desktop': '280c0ed1227262fda4972902acc7302334e3574d',   # Horizon-Offline-Launcher fork
    'android': 'fa548eb7abe91c194d3780e4580b9746323cd606',   # Starling Android branch
}
MIXINS_PIN = '4b21053b491513f3991272cca1898e39889de06c'


def pack_hnmod(bundle: Path, archive: Path, android: bool) -> None:
    """Zip an assembled bundle as a .hnmod (same layout as tools/package.py)."""
    manifest = {'schema': 1, 'id': 'punchy', 'version': '0.2.0', 'game': '26.3',
                'horizon': PINS['android' if android else 'desktop'],
                'mixins': MIXINS_PIN}
    archive.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr('horizon-native.json', json.dumps(manifest, indent=2) + '\n')
        for path in sorted(bundle.rglob('*')):
            if path.is_file():
                z.write(path, 'mixins/punchy/' + path.relative_to(bundle).as_posix())
        for name in ('LICENSE', 'LICENSE-Punchy', 'LICENSE-Horizon', 'README.md'):
            z.write(ROOT / name, 'mixins/punchy/' + name)
        z.write(ROOT / 'THIRD_PARTY_NOTICES.md', 'mixins/punchy/NOTICE.md')
    print(json.dumps({'hnmod': archive.name,
                      'sha256': hashlib.sha256(archive.read_bytes()).hexdigest()}, indent=2))


def run_mixins(args, out: Path) -> None:
    if not args.mixins_bin:
        return
    command = [str(args.mixins_bin)]
    if args.plan:
        command += ['plan', '--workspace', str(args.workspace),
                    '--mods', str(out), '--out', str(args.stage_out or 'plan.json')]
    elif args.apply:
        if not args.stage_out:
            sys.exit('--apply needs --stage-out DIR')
        command += ['apply', '--workspace', str(args.workspace),
                    '--mods', str(out), '--out', str(args.stage_out)]
    else:
        return
    print('+', ' '.join(command), flush=True)
    subprocess.run(command, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--android', action='store_true')
    group.add_argument('--desktop', action='store_true')
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--mixins-bin', type=Path)
    parser.add_argument('--workspace', type=Path)
    parser.add_argument('--plan', action='store_true')
    parser.add_argument('--apply', action='store_true')
    parser.add_argument('--stage-out', type=Path)
    parser.add_argument('--hnmod', type=Path, help='also zip the bundle as this .hnmod file')
    args = parser.parse_args()
    if (args.plan or args.apply) and not (args.mixins_bin and args.workspace):
        parser.error('--plan/--apply need --mixins-bin and --workspace')
    assemble(args.out.resolve(), android=args.android)
    if args.hnmod:
        pack_hnmod(args.out.resolve(), args.hnmod.resolve(), android=args.android)
    run_mixins(args, args.out.resolve())


if __name__ == '__main__':
    main()
