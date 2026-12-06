#!/usr/bin/env python3
"""Reproduce Pryanikov streaming/INT8 artifacts from the unchanged trained model.

Python 3.11; pip install onnx==1.17.0 onnxruntime==1.22.0
Usage: python src/prepare-pryanikov.py --source original.onnx --config original.onnx.json
The original weights are deliberately not stored in this repository. Their
hashes, the pinned preparation tools, and all output hashes are in pryanikov.json.
"""
import argparse
import hashlib
import importlib.metadata
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
META = json.loads((ROOT / 'src/pryanikov.json').read_text())
NAME = 'ru_RU-pryanikov-medium'
PROVENANCE_URL = 'https://github.com/FreeYaS/goy-voices/blob/9bb454a9cbaa6dfda37ab6ae403d6a16af2b3dfd/src/pryanikov.json'


def digest(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as src:
        for chunk in iter(lambda: src.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', required=True, type=Path)
    parser.add_argument('--config', required=True, type=Path)
    parser.add_argument('--output', type=Path, default=ROOT / 'pryanikov')
    parser.add_argument('--update-catalog', action='store_true', help='Restore/upsert this voice after rebuilding the upstream catalog')
    parser.add_argument('--splitter', type=Path, help='Use a local pinned script instead of downloading it')
    parser.add_argument('--quantizer', type=Path, help='Use a local pinned script instead of downloading it')
    args = parser.parse_args()
    if args.update_catalog and args.output.resolve() != (ROOT / 'pryanikov').resolve():
        parser.error('--update-catalog requires the repository pryanikov output directory')
    for package in ('onnx', 'onnxruntime'):
        expected = META['preparation'][package]
        if importlib.metadata.version(package) != expected:
            parser.error(f'{package}=={expected} is required for reproducible outputs')
    if digest(args.source) != META['original_model']['sha256']:
        parser.error('Original ONNX SHA-256 does not match the trained artifact')
    if digest(args.config) != META['original_model']['config_sha256']:
        parser.error('Original config SHA-256 differs; use the unchanged training config')
    with tempfile.TemporaryDirectory(prefix='goy-pryanikov-') as folder:
        work = Path(folder)
        tools = []
        for kind, local in [('splitter', args.splitter), ('quantizer', args.quantizer)]:
            target = work / (kind + '.py')
            if local:
                shutil.copyfile(local, target)
            else:
                with urllib.request.urlopen(META['preparation'][kind + '_url'], timeout=30) as response:
                    target.write_bytes(response.read())
            if digest(target) != META['preparation'][kind + '_sha256']:
                raise SystemExit(kind + ' SHA-256 mismatch; refusing to run it')
            tools.append(target)
        source = work / (NAME + '.onnx')
        shutil.copyfile(args.source, source)
        subprocess.run([sys.executable, str(tools[0]), str(source)], check=True)
        subprocess.run([sys.executable, str(tools[1]), str(work / (NAME + '.encoder.onnx'))], check=True)
        shutil.copyfile(args.config, work / (NAME + '.onnx.json'))
        # Validate every output before replacing any installed repository artifact.
        for row in META['files']:
            path = work / Path(row['path']).name
            if path.stat().st_size != row['size'] or digest(path) != row['sha256']:
                raise SystemExit('Output differs from the checked artifact: ' + path.name)
        args.output.mkdir(parents=True, exist_ok=True)
        for row in META['files']:
            name = Path(row['path']).name
            temporary = args.output / (name + '.tmp')
            shutil.copyfile(work / name, temporary)
            temporary.replace(args.output / name)
    if args.update_catalog:
        path = ROOT / 'catalog.json'
        catalog = json.loads(path.read_text())
        entry = {'id': 'pryanikov', 'name': 'Пряников', 'model': NAME + '.onnx',
                 'espeak': 'ru', 'source': PROVENANCE_URL, 'files': META['files']}
        indices = [i for i, v in enumerate(catalog['voices']) if v['id'] == 'pryanikov']
        if indices:
            if len(indices) != 1:
                raise SystemExit('Duplicate pryanikov catalog entries')
            catalog['voices'][indices[0]] = entry
        else:
            catalog['voices'].append(entry)
        path.write_text(json.dumps(catalog, ensure_ascii=False, indent=1) + '\n')
    print('Pryanikov: all three artifacts reproduced with the recorded SHA-256 hashes')


if __name__ == '__main__':
    main()
