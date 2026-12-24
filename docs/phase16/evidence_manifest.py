"""Record SHA-256 hashes of the evidence to preserve, or check a backup copy against them.

  python docs/phase16/evidence_manifest.py                        write EVIDENCE_MANIFEST.json
  python docs/phase16/evidence_manifest.py --check "E:\\Backup"   compare a copy with the manifest
Hashes and sizes only. It never reads .env.
"""
import hashlib, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; OUT = Path(__file__).with_name('EVIDENCE_MANIFEST.json')
GROUPS = {  # name: (private, patterns)
    'Saved answers and usage records, original copy': (True, ['submission/phase14c/ticketsense_cache/**/*']),
    'A1 live run': (True, ['submission/phase14d/ticketsense_cache/**/*']),
    'SVM model file': (True, ['docs/phase11d_grouped_svm.npz']),
    'Course files': (True, ['ReferenceNotebookForTicketsense.ipynb', 'references/*']),
    'Submission': (False, ['submission/final_submission/*', 'submission/TicketSense_Final_Submission_*.zip']),
    'Development and earlier notebooks': (False, ['TicketSense_Final.ipynb', 'submission/TicketSense_Final.ipynb', 'submission/phase14*/**/*.ipynb']),
    'Run reports and records': (False, ['submission/phase14*/*.md', 'submission/phase14*/*.json', 'submission/phase14*/*.txt', 'submission/phase14*/tools/*.py']),
    'Agent versions and scripted tests': (False, ['experiments/**/*']),
    'Evidence and design documents': (False, ['docs/*.md', 'docs/*.json', 'docs/*.csv', 'docs/phase13a/*', 'docs/phase14b/**/*', 'docs/phase15a/*', 'docs/phase16/cost_reconciliation.json']),
}
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
if sys.argv[1:2] == ['--check']:
    copy = Path(sys.argv[2]); files = json.loads(OUT.read_text(encoding='utf-8'))['files']
    if not copy.is_dir(): sys.exit(f'Folder not found: {copy}')
    bad = [f['path'] for f in files if not (copy / f['path']).is_file() or sha(copy / f['path']) != f['sha256']]
    print(f'{len(files) - len(bad)} of {len(files)} files match'); [print('MISSING OR DIFFERENT', p) for p in bad]
    sys.exit(bool(bad))
rows, seen = [], set()
for group, (private, patterns) in GROUPS.items():
    for p in sorted({p for g in patterns for p in ROOT.glob(g) if p.is_file() and '__pycache__' not in p.parts}):
        name = p.relative_to(ROOT).as_posix()
        if name not in seen: seen.add(name); rows.append({'path': name, 'group': group, 'private': private, 'bytes': p.stat().st_size, 'sha256': sha(p)})
OUT.write_text(json.dumps({'note': 'Hashes and sizes only.', 'files': rows}, indent=1) + '\n', encoding='utf-8', newline='\n')
for g in GROUPS: r = [x for x in rows if x['group'] == g]; print(f"{len(r):4} files {sum(x['bytes'] for x in r) / 1e6:6.2f} MB  {g}")
