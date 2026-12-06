"""Run tests with local configuration and replayable model-response caching."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
parser = argparse.ArgumentParser()
parser.add_argument('--fresh', action='store_true')
args, pytest_args = parser.parse_known_args()
env = ROOT / '.env'
if env.exists():
    for line in env.read_text().splitlines():
        if '=' in line and not line.lstrip().startswith('#'):
            name, value = line.split('=', 1)
            os.environ.setdefault(name.strip(), value.strip().strip('\"').strip("'"))
from assistant import llm
original = llm.chat
cache = ROOT / '.local' / 'model-cache'
cache.mkdir(parents=True, exist_ok=True)
counts = {'live': 0, 'cached': 0}

def cached_chat(messages, **kwargs):
    request = {'messages': messages, 'kwargs': kwargs,
               'model': os.getenv('LLM_MODEL'), 'base': os.getenv('LLM_BASE_URL'),
               'extra': os.getenv('LLM_EXTRA')}
    key = hashlib.sha256(json.dumps(request, sort_keys=True).encode()).hexdigest()
    path = cache / (key + '.json')
    if path.exists() and not args.fresh:
        counts['cached'] += 1
        return json.loads(path.read_text())
    time.sleep(12)
    response = original(messages, **kwargs)
    path.write_text(json.dumps(response), encoding='utf-8')
    counts['live'] += 1
    return response

llm.chat = cached_chat
from assistant import qa
qa.model_chat = cached_chat
import pytest
result = pytest.main(pytest_args or ['-q'])
print('Model requests:', counts)
raise SystemExit(result)
