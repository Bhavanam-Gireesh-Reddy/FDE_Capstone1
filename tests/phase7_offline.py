"""Run Phase 7 notebook tests in isolation, with no SDK client or actual datasets."""
import argparse
import ast
import asyncio
import json
import os
from pathlib import Path
import sys
import tempfile

import httpx2
import nbformat
from IPython.core.interactiveshell import InteractiveShell
from IPython.utils.capture import capture_output
from traitlets.config import Config


ROOT = Path(__file__).resolve().parents[1]
PATH = ROOT / 'TicketSense_Final.ipynb'
CELLS_TO_SAVE = ('phase7-agent-audit', 'sta-039', 'sta-043', 'sta-045', 'phase7-offline-tests')


def run(save_outputs=False):
    notebook = json.loads(PATH.read_text(encoding='utf-8'))
    cells = {cell['id']: cell for cell in notebook['cells']}
    init = ''.join(o.get('text', '') for o in cells['phase2-initialization-checks']['outputs'] if o['output_type'] == 'stream')
    report = json.loads(next(line.split('INITIALIZATION_REPORT: ', 1)[1] for line in init.splitlines()
                             if line.startswith('INITIALIZATION_REPORT: ')))
    private = Path(report['cache_path']).parent
    private_files = [private / filename for filename in ('llm_cache.json', 'inference_usage.json', 'phase3_dev_progress.json')]
    before = {file: file.read_bytes() for file in private_files}
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    with tempfile.TemporaryDirectory(prefix='.phase7-offline-', dir=ROOT) as temp:
        assert Path(temp).resolve().is_relative_to(ROOT)
        os.environ['IPYTHONDIR'] = temp
        shell = InteractiveShell.instance(config=Config({'HistoryManager': {'hist_file': ':memory:'}}))
        namespace = shell.user_ns
        blocked_calls = []

        def no_live(*args, **kwargs):
            blocked_calls.append(True)
            raise AssertionError('No provider calls in the Phase 7 offline process')

        def execute(source, *, save=None):
            with capture_output() as captured:
                result = shell.run_cell(source, store_history=True)
            if result.error_before_exec or result.error_in_exec:
                print(captured.stdout)
                raise RuntimeError('Offline execution failed') from (result.error_before_exec or result.error_in_exec)
            if save is not None:
                cell = cells[save]
                cell['execution_count'] = result.execution_count
                cell['outputs'] = [{'output_type': 'stream', 'name': stream, 'text': value}
                                   for stream, value in [('stdout', captured.stdout), ('stderr', captured.stderr)] if value]
                if captured.stdout:
                    print(captured.stdout, end='')

        def source(cid):
            return ''.join(cells[cid]['source'])

        def select(cid, names):
            tree = ast.parse(source(cid))
            found = []
            for node in tree.body:
                candidates = {getattr(node, 'name', None)} | {n.id for n in getattr(node, 'targets', []) if isinstance(n, ast.Name)}
                if names & candidates:
                    found.append(node)
            execute(ast.unparse(ast.Module(body=found, type_ignores=[])))

        namespace.update({'llm': no_live, 'allm': no_live, 'classify_batch': no_live,
                          'SMALL': 'openai/gpt-oss-20b', 'LARGE': 'openai/gpt-oss-120b',
                          'USAGE': [], '_http': httpx2, 'GROQ_BASE_URL': 'https://example.invalid',
                          'PROMPTS': {'v1-zero': 'Synthetic classifier fixture; not the benchmark prompt.'},
                          'PHASE3_CALL_TRACE': [], '_PHASE7_ISOLATED_TEST_CONTEXT': True,
                          '_QUOTA_TRIPPED': False,
                          'InferenceQuotaPause': type('InferenceQuotaPause', (RuntimeError,), {})})
        for cid in ('sta-003', 'sta-008', 'sta-010'):
            execute(source(cid))
        select('sta-007', {'make_api_error', 'garbage_llm', 'broken_llm'})
        select('sta-012', {'IN_SCOPE', 'LABELS', 'CATEGORY_OF', 'AGENT_INTENTS'})
        select('sta-021', {'TicketLabel', 'parse_label'})
        select('sta-023', {'build_messages', 'classify'})
        select('sta-025', {'score'})
        select('sta-029', {'get_order', 'track_shipment', 'get_refund_status', 'get_policy', 'cancel_order', 'handoff_to_human', 'TOOLS'})
        execute(source('sta-031'))
        execute(source('sta-034'))
        for cid in CELLS_TO_SAVE:
            execute(source(cid), save=cid)
        assert not blocked_calls and all(file.read_bytes() == data for file, data in before.items())
        assert 'TEST' not in namespace and 'AGENT_SET' not in namespace
        result = namespace['PHASE7_OFFLINE_REPORT']
        render = nbformat.from_dict(notebook)
        nbformat.validate(render)
        if save_outputs:
            PATH.write_text(json.dumps(notebook, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save-notebook-outputs', action='store_true')
    parser.add_argument('--report', type=Path)
    options = parser.parse_args()
    result = run(options.save_notebook_outputs)
    if options.report:
        options.report.write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print('PASS: No SDK calls; real cache, ledger and DEV checkpoint byte-identical.')
