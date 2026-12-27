#!/usr/bin/env python3
"""Reconstruct split archives/videos, validating each part and finished SHA-256."""
from pathlib import Path
import hashlib, json, os, sys
root = Path(__file__).resolve().parent
manifest = json.loads((root / 'assets/handoff/large-files.json').read_text())
def inside(name):
    p = (root / name).resolve()
    if not p.is_relative_to(root): raise ValueError(f'Unsafe path: {name}')
    return p
for item in manifest:
    dest=inside(item['path'])
    if dest.exists() and dest.stat().st_size==item['size'] and hashlib.sha256(dest.read_bytes()).hexdigest()==item['sha256']:
        print('Already verified:', item['path']); continue
    if dest.exists(): raise RuntimeError(f'Refusing to overwrite mismatching file: {dest}')
    out=dest.with_name(dest.name+'.tmp')
    sha=hashlib.sha256(); size=0
    try:
        with out.open('wb') as f:
            for part in item['parts']:
                raw=inside(part['path']).read_bytes()
                if len(raw)!=part['size'] or hashlib.sha256(raw).hexdigest()!=part['sha256']: raise ValueError(f'Corrupt part: {part["path"]}')
                f.write(raw);sha.update(raw);size+=len(raw)
        if size!=item['size'] or sha.hexdigest()!=item['sha256']: raise ValueError('Reconstructed file does not match manifest')
        os.replace(out,dest);print('Restored and verified:',item['path'])
    finally:
        if out.exists():out.unlink()
