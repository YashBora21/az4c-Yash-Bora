"""Local handbook question-and-source demo."""
import hashlib
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import sys
import threading
import urllib.parse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
env_path = ROOT / '.env'
if env_path.exists():
    for line in env_path.read_text(encoding='utf-8').splitlines():
        if '=' in line and not line.lstrip().startswith('#'):
            name, value = line.split('=', 1)
            os.environ.setdefault(name.strip(), value.strip().strip('\"').strip("'"))

from assistant import llm, qa
from assistant.retrieval import sections
original_chat = llm.chat
request_state = threading.local()
cache_lock = threading.Lock()


def cached_chat(messages, **kwargs):
    request = {
        'messages': messages,
        'kwargs': kwargs,
        'model': os.getenv('LLM_MODEL'),
        'base': os.getenv('LLM_BASE_URL'),
        'extra': os.getenv('LLM_EXTRA'),
    }
    key = hashlib.sha256(json.dumps(request, sort_keys=True).encode()).hexdigest()
    cache_dir = ROOT / '.local' / 'model-cache'
    path = cache_dir / (key + '.json')
    with cache_lock:
        if path.exists():
            request_state.mode = 'Recorded model response'
            return json.loads(path.read_text(encoding='utf-8'))
        request_state.mode = 'Live model response'
        response = original_chat(messages, **kwargs)
        cache_dir.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(response), encoding='utf-8')
        return response


llm.chat = cached_chat
qa.model_chat = cached_chat


def current_sections():
    return sections(qa.load_handbook())


def ask(question):
    if not isinstance(question, str) or not question.strip() or len(question) > 2000:
        raise ValueError('Enter a question between 1 and 2,000 characters.')
    request_state.mode = 'Python validation / retrieval'
    result = qa.answer(question.strip())
    source = next((chunk for chunk in current_sections()
                   if chunk['section'] == result.get('section')), None)
    return {'answer': result['answer'], 'section': result.get('section'),
            'source': source, 'mode': request_state.mode}


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT / 'demo'), **kwargs)

    def send_json(self, value, status=200):
        body = json.dumps(value, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urllib.parse.urlsplit(self.path)
        if parsed.path == '/api/sections':
            selected = urllib.parse.parse_qs(parsed.query).get('section', [None])[0]
            chunks = current_sections()
            if selected is None:
                self.send_json({'sections': [chunk['section'] for chunk in chunks]})
                return
            source = next((chunk for chunk in chunks if chunk['section'] == selected), None)
            self.send_json({'source': source}, 200 if source else 404)
        else:
            super().do_GET()

    def do_POST(self):
        if self.path != '/api/ask':
            self.send_json({'error': 'Unknown route'}, 404)
            return
        try:
            length = int(self.headers.get('Content-Length', 0))
            if not 0 < length <= 16000:
                raise ValueError('Invalid request size.')
            body = json.loads(self.rfile.read(length))
            self.send_json(ask(body['question']))
        except (ValueError, KeyError, TypeError) as error:
            self.send_json({'error': str(error)}, 400)
        except (RuntimeError, OSError):
            self.send_json({'error': 'The handbook or model is unavailable. Check local configuration.'}, 503)


if __name__ == '__main__':
    print('HR demo at http://127.0.0.1:8766', flush=True)
    ThreadingHTTPServer(('127.0.0.1', 8766), Handler).serve_forever()
