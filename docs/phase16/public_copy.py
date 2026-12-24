"""Check the files proposed for publication, and optionally copy them to a new, separate folder.

  python docs/phase16/public_copy.py                     check only
  python docs/phase16/public_copy.py "C:\\path\\new-folder"  check, then copy. Never commits or uploads
"""
import json, re, shutil, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
ALLOW = ['README.md', '.env.example', '.gitignore', 'requirements.txt', 'portfolio/README.md', 'portfolio/architecture.md', 'portfolio/backend/*.py',
         'portfolio/screenshots/phase16/*.png', 'docs/phase15a/B0_ARCHITECTURE_RECOMMENDATIONS.md',
         'docs/phase16/cost_reconciliation.json', 'docs/phase16/PUBLICATION_MANIFEST.md']
git = subprocess.run(['git', 'ls-files', '-co', '--exclude-standard', 'portfolio/frontend'], cwd=ROOT, capture_output=True, text=True, encoding='utf-8').stdout.split('\n')
files = sorted({p for a in ALLOW for p in ROOT.glob(a)} | {ROOT / f for f in git if f and (ROOT / f).is_file()})
flat = lambda t: re.sub(r'\s+', ' ', t).strip()
course = {flat(l) for c in json.loads((ROOT / 'ReferenceNotebookForTicketsense.ipynb').read_text(encoding='utf-8'))['cells'] for l in ''.join(c['source']).splitlines()}
course = {l for l in course if len(l) >= 45 and not re.match(r'(from|import) ', l)}
bad, names = [], {p.relative_to(ROOT).as_posix() for p in files}
for p in files:
    name = p.relative_to(ROOT).as_posix()
    if p.suffix in ('.png', '.ico') or p.name == 'package-lock.json': continue
    t = p.read_text(encoding='utf-8')
    if re.search(r'gsk_\w{12}|hf_\w{16}|sk-\w{20}|-----BEGIN|[\w.]+@(gmail|outlook|yahoo)|Users[\\/]+hp', t): bad.append(f'{name}: key, email or personal path')
    if found := {flat(l) for l in t.splitlines()} & course: bad.append(f'{name}: {len(found)} course lines, for example {sorted(found)[0][:80]}')
    if p.suffix == '.md':
        for link in re.findall(r'\]\((?!https?:|#)([^)#]+)', t):
            target = (p.parent / link).resolve()
            if not target.is_relative_to(ROOT) or (target.is_file() and target.relative_to(ROOT).as_posix() not in names) or not target.exists(): bad.append(f'{name}: link to a file that is not in the list: {link}')
print(len(files), 'files,', round(sum(p.stat().st_size for p in files) / 1e6, 1), 'MB'); print('\n'.join(bad) or 'No keys, personal paths, course text or broken links found.')
if bad: sys.exit(1)
if len(sys.argv) > 1:
    dest = Path(sys.argv[1]).resolve()
    if dest.is_relative_to(ROOT) or (dest.exists() and any(dest.iterdir())): sys.exit('Choose a new or empty folder outside this project.')
    for p in files: q = dest / p.relative_to(ROOT); q.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(p, q)
    print('Copied to', dest)
