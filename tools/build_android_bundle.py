#!/usr/bin/env python3
"""Assemble + pack the Punchy .hnmod mods (PC and mobile).

One mod source (mixins/punchy/), two game targets:
  --desktop  Horizon-Offline-Launcher fork 280c0ed — punchy-rust-preview-0.2.0.hnmod
  --android  GoyDevv/Horizon-Android      23ac685 — punchy-rust-preview-0.2.0-android.hnmod
             (mixins/punchy/ overlaid with mixins/punchy-android/)

Same install flow as any Horizon mod: add the .hnmod, enable Punchy.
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
PINS = {
    'desktop': '280c0ed1227262fda4972902acc7302334e3574d',   # Horizon-Offline-Launcher fork
    'android': '23ac68502adcbf2066f3352340197d4a7b602a27',   # GoyDevv/Horizon-Android
}
MIXINS_PIN = '4b21053b491513f3991272cca1898e39889de06c'


def assemble(out: Path, android: bool) -> None:
    # horizon-mixins expects one subdirectory per mod under --mods:
    #   <out>/punchy/horizon-mixin.toml   (+ sources, engine/, data/)
    source = ROOT / 'mixins' / 'punchy'
    if out.exists():
        shutil.rmtree(out)
    mod = out / 'punchy'
    mod.mkdir(parents=True)
    for path in sorted(source.iterdir()):
        if path.is_file() and path.suffix == '.rs' and path.name not in ENGINE:
            shutil.copyfile(path, mod / path.name)
    shutil.copyfile(source / 'horizon-mixin.toml', mod / 'horizon-mixin.toml')
    if android:
        overlay = ROOT / 'mixins' / 'punchy-android'
        for path in sorted(overlay.iterdir()):
            if path.is_file() and path.suffix in ('.rs', '.toml'):
                shutil.copyfile(path, mod / path.name)
    engine = mod / 'engine'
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
    print(f"bundle: {mod} ({'android' if android else 'desktop'})")


def pack_hnmod(bundle: Path, archive: Path, android: bool) -> None:
    """Zip an assembled bundle as a .hnmod (same layout as tools/package.py).

    `bundle` is the mod subdirectory (<out>/punchy); every file lands under
    mixins/punchy/ in the archive.
    """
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
    parser.add_argument('--hnmod', type=Path, help='also zip the bundle as this .hnmod file')
    parser.add_argument('--mixins-bin', type=Path)
    parser.add_argument('--workspace', type=Path)
    parser.add_argument('--plan', action='store_true')
    parser.add_argument('--apply', action='store_true')
    parser.add_argument('--stage-out', type=Path)
    args = parser.parse_args()
    if (args.plan or args.apply) and not (args.mixins_bin and args.workspace):
        parser.error('--plan/--apply need --mixins-bin and --workspace')
    assemble(args.out.resolve(), android=args.android)
    if args.hnmod:
        pack_hnmod(args.out.resolve() / 'punchy', args.hnmod.resolve(), android=args.android)
    run_mixins(args, args.out.resolve())


if __name__ == '__main__':
    main()
