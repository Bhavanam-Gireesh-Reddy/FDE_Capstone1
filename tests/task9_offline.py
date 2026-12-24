"""Offline Task9 tests: fake SDK, temporary quota ledger, real cache replay only.

Run with the existing environment. No credentials/provider calls or persistent
state writes. Optional --save-notebook-outputs records executed cell outputs;
--report PATH exports measured test results as JSON.
"""
from pathlib import Path
import ast,copy,json,os,tempfile,time as real_time,asyncio as real_asyncio
import sys
if sys.platform == 'win32':
 real_asyncio.set_event_loop_policy(real_asyncio.WindowsSelectorEventLoopPolicy())
from types import SimpleNamespace as NS
ROOT=Path(__file__).resolve().parents[1]
_execution_tmp=tempfile.TemporaryDirectory(prefix='.task9-test-',dir=ROOT)
S=Path(_execution_tmp.name).resolve()
assert S.is_relative_to(ROOT.resolve())
SAVE_OUTPUTS='--save-notebook-outputs' in sys.argv
os.environ['IPYTHONDIR']=str(S/'phase6_ipython')
from IPython.core.interactiveshell import InteractiveShell
from IPython.utils.capture import capture_output
from traitlets.config import Config
from datasets import Dataset
import nbformat
path=ROOT/'TicketSense_Final.ipynb';nb=json.loads(path.read_text(encoding='utf-8'));cells={c['id']:c for c in nb['cells']}
init=''.join(o.get('text','') for o in cells['phase2-initialization-checks']['outputs'] if o['output_type']=='stream')
cache_report=json.loads(next(line.split('INITIALIZATION_REPORT: ',1)[1] for line in init.splitlines() if line.startswith('INITIALIZATION_REPORT: ')))
private=Path(cache_report['cache_path']).parent
files=['llm_cache.json','inference_usage.json','phase3_dev_progress.json']
saved={f:(private/f).read_bytes() for f in files};baseline=json.loads(saved['llm_cache.json'])
shell=InteractiveShell.instance(config=Config({'HistoryManager':{'hist_file':':memory:'}}));ns=shell.user_ns
def execute(source,cid=None,label='setup'):
 with capture_output() as out:r=shell.run_cell(source,store_history=True)
 if cid:
  c=cells[cid];c['execution_count']=r.execution_count;c['outputs']=[]
  if out.stdout:c['outputs'].append({'output_type':'stream','name':'stdout','text':out.stdout})
  if out.stderr:c['outputs'].append({'output_type':'stream','name':'stderr','text':out.stderr})
  if SAVE_OUTPUTS:path.write_text(json.dumps(nb,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
 if r.error_before_exec or r.error_in_exec:
  print(out.stdout);raise RuntimeError('Offline execution failed: '+label)
 if cid:print(out.stdout.rstrip())
 print('COMPLETED:',label)
execute(''.join(cells['sta-003']['source']),label='imports only')
execute('SMALL="openai/gpt-oss-20b"\nLARGE="openai/gpt-oss-120b"\nMAX_TOKENS=800\nMAX_TRIES=3\nGROQ_BASE_URL="https://api.groq.com/openai/v1"\nFLAKY_FAILURES=["429","timeout"]\n_flaky_seen={}\nUSAGE=[]\n_WINDOW={}\n_DAILY_WARNED=[]\nRETRYABLE=(RateLimitError,APITimeoutError,APIConnectionError,InternalServerError)\nLOG_LINES=[]\nSHOW_LOGS=False',label='known constants; no credentials or provider initialization')
execute(''.join(cells['sta-010']['source']),label='provided fixtures only')
execute(''.join(cells['sta-008']['source']),label='provided formatting/metric/logger helpers')
execute('def llm(*args,**kwargs):\n raise AssertionError("Sync inference forbidden in offline tests")',label='sync inference sentinel')
arrow=next((Path.home()/'.cache'/'huggingface'/'datasets'/'bitext___bitext-customer-support-llm-chatbot-training-dataset').rglob('*train.arrow'))
ns['raw']=Dataset.from_file(str(arrow));t=ast.parse(''.join(cells['sta-012']['source']));t.body=t.body[1:]
execute(ast.unparse(t),label='cached dataset fixtures without download')
execute(''.join(cells['sta-018']['source']),label='unchanged seeded data splits')
t=ast.parse(''.join(cells['sta-015']['source']));t.body=[a for a in t.body if isinstance(a,ast.Assign) and any(isinstance(v,ast.Name) and v.id in {'LABEL_GUIDE','RULES_V1'} for v in a.targets)]
execute(ast.unparse(t),label='frozen baseline prompt constants')
for cid in ['sta-021','sta-023']:
 t=ast.parse(''.join(cells[cid]['source']).split('# Live execution starts only',1)[0])
 t.body=[a for a in t.body if isinstance(a,(ast.FunctionDef,ast.ClassDef,ast.Assign,ast.AugAssign))]
 execute(ast.unparse(t),label='frozen schema/prompt definitions only')
import httpx2
sdk_mode={'value':'forbidden'};sdk_calls={'calls':0,'active':0,'peak':0};clock={'now':real_time.time()};sleeps=[]
async def fake_sleep(seconds):
 sleeps.append(seconds);clock['now']+=seconds;await real_asyncio.sleep(0)
async def raw_create(**kwargs):
 sdk_calls['calls']+=1;sdk_calls['active']+=1;sdk_calls['peak']=max(sdk_calls['peak'],sdk_calls['active'])
 try:
  await real_asyncio.sleep(.001)
  request=httpx2.Request('POST','https://example.invalid')
  if sdk_mode['value']=='500_once':
   sdk_mode['value']='success'
   raise ns['InternalServerError']('simulated local server failure',response=httpx2.Response(500,request=request),body=None)
  if sdk_mode['value']=='hang':await real_asyncio.sleep(1)
  if sdk_mode['value']=='slow_success':await real_asyncio.sleep(.06)
  if sdk_mode['value']=='429':
   response=httpx2.Response(429,request=request,headers={'retry-after':'125','x-ratelimit-reset-tokens':'130s'})
   raise ns['RateLimitError']('simulated local provider429',response=response,body={'error':{'message':'requests per minute (RPM)'}})
  if sdk_mode['value'] not in {'success','slow_success'}:raise AssertionError('All real inference is forbidden in Phase6 offline harness')
  parsed=NS(usage=NS(prompt_tokens=10,completion_tokens=2),choices=[NS(message=NS(content='{"intent":"track_order","confidence":"high","summary":"mock transport"}'))])
  return NS(parse=lambda:parsed,headers={'x-ratelimit-remaining-requests':'99','x-ratelimit-remaining-tokens':'8000','x-ratelimit-reset-requests':'24h','x-ratelimit-reset-tokens':'1s'})
 finally:sdk_calls['active']-=1
def no_sync(**kwargs):raise AssertionError('Sync inference forbidden')
proxy=NS(**{name:getattr(real_asyncio,name) for name in ['Semaphore','Lock','gather','wait_for','TimeoutError','get_running_loop','CancelledError']},sleep=fake_sleep)
with tempfile.TemporaryDirectory(dir=S) as directory:
 cache_dir=Path(directory);(cache_dir/'inference_usage.json').write_text(json.dumps({'version':1,'events':[],'models':{},'cache_hits':{}}),encoding='utf-8')
 ns.update(Path=Path,_http=httpx2,asyncio=proxy,time=NS(time=lambda:clock['now'],perf_counter=real_time.perf_counter,sleep=lambda seconds:None),
  random=NS(uniform=lambda a,b:.25),CACHE=copy.deepcopy(baseline),CACHE_DIR=str(cache_dir),CACHE_PATH=str(cache_dir/'llm_cache.json'),
  client=NS(chat=NS(completions=NS(create=no_sync,with_raw_response=NS(create=no_sync)))),
  aclient=NS(chat=NS(completions=NS(create=raw_create,with_raw_response=NS(create=raw_create)))),
  _PHASE6_REAL_ASYNCIO=real_asyncio,_PHASE6_SLEEP_CALLS=sleeps,_PHASE6_SDK_MODE=sdk_mode,_PHASE6_SDK_CALLS=sdk_calls)
 names={'_request','_cache_key','_finish','_from_cache','_settle','_save_cache','_note_daily_limit','_estimate_tokens','_try_reserve','pace','allm','retry_after_of','make_api_error','reset_flaky','flaky_allm'}
 t=ast.parse(''.join(cells['sta-007']['source']));t.body=[a for a in t.body if isinstance(a,(ast.FunctionDef,ast.AsyncFunctionDef)) and a.name in names]
 execute(ast.unparse(t),label='unchanged async/cache/flaky helpers with fake SDK')
 t=ast.parse(''.join(cells['sta-008']['source']));t.body=[a for a in t.body if isinstance(a,ast.FunctionDef) and a.name=='log_json']
 execute(ast.unparse(t),label='provided logger')
 execute(''.join(cells['phase2-quota-guard']['source']),label='unchanged quota guard on temporary test ledger only')
 execute(''.join(cells['sta-037']['source']),'sta-037','Task9 implementation')
 def reset_fixture():
  ns['SHOW_LOGS']=False
  ns['_QUOTA_TRIPPED']=False;ns['CACHE']=copy.deepcopy(baseline);ns['_WINDOW'].clear();ns['USAGE'].clear();ns['LOG_LINES'].clear();ns['TASK9_TRACE'].clear();ns['_flaky_seen'].clear()
  sleeps.clear();sdk_calls.update(calls=0,active=0,peak=0);sdk_mode['value']='forbidden';clock['now']=real_time.time()
  # Each case owns a fresh ledger path; rapid fixture resets must not contend
  # with Windows file scanners reopening the previous case's replaced file.
  ns['_QUOTA_LEDGER_PATH']=cache_dir/('case_'+ns['uuid'].uuid4().hex+'.json')
  ns['_QUOTA_LEDGER_PATH'].write_text(json.dumps({'version':1,'events':[],'models':{},'cache_hits':{}}),encoding='utf-8')
 ns['_phase6_reset_fixture']=reset_fixture
 ns['_PHASE6_ISOLATED_TEST_CONTEXT']=True
 execute(''.join(cells['phase6-offline-tests']['source']),'phase6-offline-tests','deterministic reliability suite and cached flaky adaptation')
 report=ns['PHASE6_OFFLINE_REPORT']
 assert all((private/f).read_bytes()==saved[f] for f in files)
 if '--report' in sys.argv:
  report_path=Path(sys.argv[sys.argv.index('--report')+1])
  report_path.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
 nbformat.validate(nbformat.from_dict(nb))
 print('PASS: actual cache, ledger and DEV checkpoint remain byte-identical; no provider initialization or live inference.')
