"""Run from maintainer workspace only. Artifacts in the proposal are self-contained."""
from build import W,D,ROOT,base,verify,sha,read,canonical,nb
import os, sys, subprocess, tempfile, shutil,json,re
from pathlib import Path
verify()
p = Path(sys.argv[1])
dataset=Path(sys.argv[2])
out=D/"TicketSense_Phase14A.ipynb"
identity=W/"identity.json"
def build(*args):
    subprocess.run([sys.executable,"-B",str(W/"build.py"),str(p),*args],check=True)
def check(case):
    with tempfile.TemporaryDirectory(dir=D) as td:
        work=Path(td)
        env={k:v for k,v in os.environ.items() if k.upper() in {"SYSTEMROOT","WINDIR","COMSPEC","PATH","SYSTEMDRIVE","PATHEXT","NUMBER_OF_PROCESSORS"}}
        env.update(dict.fromkeys(("USERPROFILE","HOME","TEMP","TMP","LOCALAPPDATA","APPDATA","IPYTHONDIR","HF_HOME","JUPYTER_CONFIG_DIR"),td))
        env.update(HF_HUB_OFFLINE="1",HF_DATASETS_OFFLINE="1",PYTHONUTF8="1")
        if case in ("full","identity","receipt"):
            shutil.copyfile(dataset,work/"bitext-train.arrow")
        if case=="no-ledger":
            env.update(TS_MODE="live",TS_STATE_DIR="ticketsense-private",TS_LIVE_APPROVAL="authorized")
        if case in ("receipt","no-replay","tamper"):
            env.update(TS_MODE="replay",TS_REPLAY_FILE="subset.json")
            if case=="receipt":
                cache=read(p/"llm_cache.json")
                (work/"subset.json").write_bytes(canonical({k:cache[k] for k in read(identity)["keys"]}))
            if case=="tamper":
                (work/"subset.json").write_bytes(b"{}")
        shutil.copyfile(out,work/"candidate.ipynb")
        shutil.copyfile(W/"worker.py",work/"worker.py")
        shutil.copyfile(W/"guard_probe.py",work/"guard_probe.py")
        subprocess.run([sys.executable,"-I","-B","-X","utf8","worker.py",case],cwd=td,env=env,check=True)
        if case=="identity":
            shutil.copyfile(work/"identity.json",identity)
        if case=="full":
            book=nb.read(work/"executed.ipynb",as_version=4)
            nb.validate(book)
            for c in book.cells:
                if c.id in ('sta-031','sta-034'):
                    fn='controller.py' if c.id=='sta-031' else 'verifier.py'
                    assert c.source==(ROOT/'experiments/phase13/architectures/A1'/fn).read_text('utf8').strip()
                if c.cell_type=="code":
                    assert c.execution_count and not any(o.output_type=="error" for o in c.outputs)
            raw=(work/"executed.ipynb").read_text("utf8")
            assert not re.search(r'(?i)[A-Z]:[\\/]+users|/home/|gsk_[\w-]{10,}|sk-[a-z0-9]{24,}|\.codex|antigravity|ticketsense_cache',raw)
            verify()
            shutil.copyfile(work/"executed.ipynb",out)
build()
if not identity.exists():
    check("identity")
    build()
for case in (sys.argv[3:] or ("blank","no-ledger","no-replay","tamper","receipt","full")):
    check(case)
verify()
print("Unchanged baseline files",len(base["files"]))
