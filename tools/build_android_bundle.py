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
import shutil
import subprocess
import sys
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
    args = parser.parse_args()
    if (args.plan or args.apply) and not (args.mixins_bin and args.workspace):
        parser.error('--plan/--apply need --mixins-bin and --workspace')
    assemble(args.out.resolve(), android=args.android)
    run_mixins(args, args.out.resolve())


if __name__ == '__main__':
    main()
