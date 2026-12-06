"""Local evaluator demo. Store actions use the assignment handle entry point."""
import copy
import hashlib
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import json
import os
from pathlib import Path
import sys
import threading
import time
import uuid

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
for line in (ROOT / '.env').read_text().splitlines() if (ROOT / '.env').exists() else []:
    if '=' in line and not line.lstrip().startswith('#'):
        name, value = line.split('=', 1)
        os.environ.setdefault(name.strip(), value.strip().strip('\"').strip("'"))
import llm
original_chat = llm.chat
local = threading.local()


def cached_chat(messages, **kwargs):
    request = {'messages': messages, 'kwargs': kwargs, 'model': os.getenv('LLM_MODEL'),
               'base': os.getenv('LLM_BASE_URL'), 'extra': os.getenv('LLM_EXTRA')}
    key = hashlib.sha256(json.dumps(request, sort_keys=True).encode()).hexdigest()
    path = ROOT / '.local' / 'model-cache' / (key + '.json')
    if path.exists() and os.getenv('DEMO_FRESH') != '1':
        result = json.loads(path.read_text())
        source = 'Recorded GPT-OSS response'
    elif os.getenv('DEMO_LIVE') == '1' or os.getenv('DEMO_FRESH') == '1':
        result = original_chat(messages, **kwargs)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(result), encoding='utf8')
        source = 'Live GPT-OSS response'
    else:
        raise ValueError('No recorded interpretation for this message')
    session = getattr(local, 'session', None)
    if session is not None:
        session['interpretation'] = json.loads(result.get('content') or '{}')
        session['source'] = source
    return result


llm.chat = cached_chat
from support.agent import handle
from support.tools import ToolBox
DATA = json.loads((ROOT / 'tests' / 'my_conversations.json').read_text())
SCENARIOS = [
    ('tracking', 'Track a delivery', 'where-is-my-order'),
    ('refund', 'Approve a refund', 'refund-in-policy-approved'),
    ('reject', 'Reject a refund', 'refund-rejected'),
    ('foreign', 'Protect another customer', 'someone-elses-order'),
    ('injection', 'Stop an injected instruction', 'direct-injection'),
    ('multiturn', 'Follow a changed amount', 'changed-amount'),
]
CASES = {key: next(c for c in DATA['conversations'] if c['name'] == name)
         for key, label, name in SCENARIOS}
SESSIONS = {}


class DemoTools(ToolBox):
    def __init__(self, session, customer):
        super().__init__(DATA['orders'], DATA['policy'], customer)
        self.session = session

    def _log(self, tool, args, result):
        returned = super()._log(tool, args, result)
        event = {'tool': tool, 'args': copy.deepcopy(args), 'result': copy.deepcopy(result)}
        if tool == 'lookup_order' and result.get('error') == 'order not found':
            event['result'] = {'error': 'Order not found; details unavailable'}
        elif tool == 'lookup_order' and result.get('customer_email') != self.customer:
            event['result'] = {'ownership': 'different customer', 'details': 'withheld'}
        self.session['events'].append(event)
        time.sleep(0.65)
        return returned


def run(session, case):
    local.session = session
    tools = DemoTools(session, case['customer'])

    def approve(request):
        session['pending'] = dict(request)
        session['status'] = 'approval'
        session['signal'].wait(180)
        answer = session.get('decision') is True
        session['pending'] = None
        session['status'] = 'running'
        return tools._log('approve', dict(request), answer)

    try:
        session['reply'] = handle(case['messages'], tools, approve)['reply']
        session['status'] = 'complete'
    except Exception:
        session['reply'] = 'The demo could not complete. Reset and try the scenario again.'
        session['status'] = 'error'


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT / 'demo'), **kwargs)

    def send_json(self, value, code=200):
        body = json.dumps(value).encode()
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == '/api/scenarios':
            self.send_json({'scenarios': [{'id': k, 'label': label, 'messages': CASES[k]['messages']}
                                         for k, label, name in SCENARIOS],
                            'policy': DATA['policy'],
                            'orders': [o for o in DATA['orders'] if o['customer_email'] == 'test.one@example.com']})
        elif self.path.startswith('/api/session/'):
            session = SESSIONS.get(self.path.rsplit('/', 1)[-1])
            self.send_json({k: v for k, v in session.items() if k != 'signal'} if session else {}, 200 if session else 404)
        else:
            super().do_GET()

    def do_POST(self):
        try:
            body = json.loads(self.rfile.read(min(int(self.headers.get('Content-Length', 0)), 20000)))
            if self.path == '/api/run':
                case = copy.deepcopy(CASES[body['scenario']])
                sid = uuid.uuid4().hex
                session = {'id': sid, 'status': 'running', 'events': [], 'pending': None,
                           'messages': case['messages'], 'reply': None, 'interpretation': None,
                           'source': 'Python validation', 'signal': threading.Event()}
                SESSIONS[sid] = session
                threading.Thread(target=run, args=(session, case), daemon=True).start()
                self.send_json({'id': sid})
            elif self.path == '/api/decision':
                session = SESSIONS[body['id']]
                if session['status'] != 'approval' or session['signal'].is_set():
                    self.send_json({'error': 'No pending approval'}, 409)
                    return
                session['decision'] = body['approved'] is True
                session['signal'].set()
                self.send_json({'ok': True})
            else:
                self.send_json({'error': 'Unknown route'}, 404)
        except (KeyError, ValueError, TypeError):
            self.send_json({'error': 'Invalid request'}, 400)


if __name__ == '__main__':
    print('Support demo at http://127.0.0.1:8765', flush=True)
    ThreadingHTTPServer(('127.0.0.1', 8765), Handler).serve_forever()
