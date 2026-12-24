"""Only execute the approved candidate. No inherited credentials, SDK access or network."""
import os, sys, json, traceback, pathlib
from pathlib import Path
attempted=[]
def audit(name,args):
    if name in ('socket.connect','socket.getaddrinfo','socket.sendto','subprocess.Popen','os.system'):
        if name=="subprocess.Popen" and any(f.name=="_syscmd_ver" for f in traceback.extract_stack()[-6:]):
            raise PermissionError("Windows platform shell probe disabled")
        if name=="socket.connect" and args[1][0] in ("127.0.0.1","::1") and any(
            f.name=="_fallback_socketpair" and Path(f.filename).name=="socket.py" for f in traceback.extract_stack()[-4:]):
            return  # asyncio loop wakeup pipe on Windows only
        attempted.append(name)
        raise PermissionError("offline boundary")
    if name=='open' and isinstance(args[0],str):
        path=Path(args[0])
        if path.name=='.env' or any(x in path.parts for x in ('ticketsense_cache','.codex','.antigravity')):
            attempted.append("private")
            raise PermissionError("private file")
sys.addaudithook(audit)
import nbformat as nb
from IPython.core.interactiveshell import InteractiveShell
from IPython.utils.capture import capture_output
shell=InteractiveShell.instance()
ns=shell.user_ns
assert not os.getenv("GROQ_API_KEY")
book=nb.read("candidate.ipynb",as_version=4)
nb.validate(book)
case=sys.argv[1]
def raises(cls,f):
    try: f()
    except cls: return
    raise AssertionError("unblocked")
for c in book.cells:
    if c.cell_type!="code":continue
    with capture_output() as captured:
        result=shell.run_cell(c.source,store_history=True)
    err=result.error_before_exec or result.error_in_exec
    if err:
        expected={"blank":("sta-012","FileNotFoundError"),"no-ledger":("phase2-quota-guard","InferenceQuotaPause"),
            "no-replay":("sta-007","EvidenceError"),"tamper":("sta-007","EvidenceError")}
        if expected.get(case)==(c.id,type(err).__name__):
            assert not attempted and not Path("ticketsense-private").exists()
            print(case,c.id,type(err).__name__, "closed safely")
            sys.exit(0)
        print("Cell",c.id,type(err).__name__)
        for fr in traceback.extract_tb(err.__traceback__)[-4:]:
            print(fr.name,fr.lineno)
        if isinstance(err,(SyntaxError,NameError,ImportError,TypeError,AttributeError)):
            print(str(err)[:190])
        sys.exit(1)
    assert not captured.outputs and result.result is None, c.id
    c.execution_count=result.execution_count
    c.outputs=[nb.v4.new_output("stream",name=k,text=v) for k,v in
        [("stdout",captured.stdout),("stderr",captured.stderr)] if v]
    if c.id=='sta-023':
        if case=='identity':
            keys=[ns['_phase3_cache_key'](r,'v1-zero') for r in ns['DEV']]
            Path('identity.json').write_text(json.dumps(dict(system=ns["SYSTEM_HASH"],keys=keys)))
            assert not attempted and not ns['USAGE']
            sys.exit(0)
        if case=='receipt':
            # Verify identities and provenance only. No classification or scoring.
            for row in ns['DEV']:
                messages=ns['build_messages'](row['text'],'v1-zero')
                ns['_validate_receipt'](ns["SMALL"],messages,True,800)
            for m,msg,t in [(ns["LARGE"],messages,800),(ns["SMALL"],messages,801),
                (ns["SMALL"],ns['build_messages']("synthetic",'v1-zero'),800),
                (ns["SMALL"],ns["build_messages"](row["text"],"v3-cot"),800)]:
                raises(ns["EvidenceError"], lambda:ns["llm"](msg,m,max_tokens=t))
            assert not attempted and not ns["USAGE"]
            print("30 receipt keys validated, four incompatible requests refused")
            sys.exit(0)
assert case=="full"
assert ns["DB"]==ns["ORDERS"] and ns["LOG_LINES"] is not None
assert not set(("WINNER","AGENT_REPORT","TEST_RESULTS","CHOSEN_MODEL","API_TESTS"))&ns.keys()
assert not ns["USAGE"] and not ns["CACHE"] and not ns["_armed"]
raises(ns["EvidenceError"],lambda:ns["llm"]([],ns["SMALL"]))
raises(ns["InferenceQuotaPause"],lambda:ns["_quota_load"]())
empty={"events":[],"models":{}}
raises(ns["InferenceQuotaPause"],lambda:ns["_quota_delay"](empty,ns["SMALL"],7001,100))
assert ns["_quota_delay"]({"events":[dict(started=99,model=ns["SMALL"],reserved_tokens=1)],"models":{}},ns["SMALL"],1,100)>=6.5
assert not Path("ticketsense-private").exists() and not attempted,attempted
reservations=[ns["_quota_reservation"](ns["_request"](ns["SMALL"],ns["build_messages"](r["text"],"v1-zero"),True,800)) for r in ns["TEST"]]
print("Token preflight only",sum(reservations),2*max(reservations),min(reservations),max(reservations))
print("Executed",sum(c.cell_type=="code" for c in book.cells),"cells. No provider attempts.")
nb.validate(book)
nb.write(book,"executed.ipynb")
import asyncio
from IPython.core.async_helpers import get_asyncio_loop
loop = get_asyncio_loop()
import runpy
runpy.run_path("guard_probe.py")["probe"](ns,loop)
assert not attempted
loop.run_until_complete(loop.shutdown_asyncgens())
loop.close()
shell.history_manager.end_session()
shell.reset(new_session=False)
