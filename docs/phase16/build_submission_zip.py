"""Check the submission folder and build the final ZIP.

  python docs/phase16/build_submission_zip.py            check everything in memory, write nothing
  python docs/phase16/build_submission_zip.py --write    also save the ZIP. Only after the written answers are approved
"""
import hashlib, io, json, re, subprocess, sys, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; SRC = ROOT / 'submission/final_submission'
OUT = ROOT / 'submission/TicketSense_Final_Submission_Gireesh_Reddy_Bhavanam.zip'
NAMES = ['README.md', 'TicketSense_Final.ipynb', 'requirements.txt']; bad = []
def check(name, ok): print('PASS' if ok else 'FAIL', name); bad.extend([] if ok else [name])
check('folder holds exactly three files', sorted(p.name for p in SRC.iterdir()) == NAMES)
data = {n: (SRC / n).read_bytes() for n in NAMES}; text = {n: b.decode('utf-8') for n, b in data.items()}
buffer = io.BytesIO()
with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as z:
    for n in NAMES: z.writestr(n, data[n])
with zipfile.ZipFile(buffer) as z:
    check('ZIP contents and CRC', z.testzip() is None and sorted(z.namelist()) == NAMES and all(z.read(n) == data[n] for n in NAMES))
import nbformat
nb = nbformat.reads(text['TicketSense_Final.ipynb'], 4); nbformat.validate(nb); code = [c for c in nb.cells if c.cell_type == 'code']
check('notebook is valid, every code cell ran, no saved errors', all(c.execution_count for c in code) and not any(o.output_type == 'error' for c in code for o in c.outputs))
check('live calls are off', 'ALLOW_LIVE_CALLS = False' in text['TicketSense_Final.ipynb'])
check('author name in the README', 'Gireesh Reddy Bhavanam' in text['README.md'])
check('README states the main results', all(x in text['README.md'] for x in ['50/60', '11/32', '26/32', '24/32', '7/32', '5/5']))
secret = r'gsk_\w{8}|hf_\w{16}|sk-\w{16}|-----BEGIN|[\w.]+@(gmail|outlook|yahoo)|Users[\\/]+\w+|/home/\w+'
check('no key, email or personal path', not any(re.search(secret, t) for t in text.values()))
run = subprocess.run([sys.executable, '-I', '-B', str(ROOT / 'submission/phase14c/tools/check_notebook.py'), str(SRC / 'TicketSense_Final.ipynb')], capture_output=True, text=True, encoding='utf-8')
check('notebook matches the recorded evidence', run.returncode == 0 and 'ALL CHECKS PASS' in run.stdout)
for n in NAMES: print(hashlib.sha256(data[n]).hexdigest(), n)
if bad: sys.exit('NOT READY: ' + ', '.join(bad))
if '--write' in sys.argv:
    if OUT.exists(): sys.exit(f'{OUT.name} already exists. Move it first.')
    OUT.write_bytes(buffer.getvalue()); print('Saved', OUT.relative_to(ROOT).as_posix(), hashlib.sha256(OUT.read_bytes()).hexdigest())
else: print('READY. Nothing was written.')
