#!/usr/bin/env python3
"""Offline source/package checks, not deployment or recovery tests."""
from pathlib import Path
import ast, csv, hashlib, re, sys
ROOT = Path(__file__).resolve().parents[1]
errors = []
for p in ROOT.rglob('*.py'):
    try: ast.parse(p.read_text(encoding='utf-8'), filename=str(p))
    except SyntaxError as e: errors.append(str(e))
for p in ROOT.rglob('*.md'):
    for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)', p.read_text(encoding='utf-8')):
        if '://' in link or link.startswith(('#','mailto:')): continue
        target = link.split('#',1)[0]
        if target and not (p.parent / target).exists(): errors.append(f'{p.relative_to(ROOT)}: missing {target}')
with (ROOT/'screenshots/index.csv').open(newline='') as f:
    for row in csv.DictReader(f):
        p = ROOT/'screenshots'/row['repository_file']
        if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=row['published_sha256']:
            errors.append(f'Evidence hash mismatch: {p.name}')
for p in ROOT.rglob('*'):
    if p.is_file() and (p.suffix.lower() in {'.key','.pem','.pfx','.p12','.crt','.keytab','.secret','.dump','.age','.zip','.pdf','.qcow2'} or p.name in {'.env','credentials.json'}):
        errors.append(f'Unexpected private file: {p.relative_to(ROOT)}')
if errors:
    print('\n'.join(errors));sys.exit(1)
print('OK: Python syntax, local Markdown links, screenshot hashes and excluded file types.')
