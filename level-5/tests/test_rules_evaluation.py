import json
from pathlib import Path
import pytest
from support.baseline import interpret
from support.policy import execute
from support.tools import ToolBox

DATA = json.loads(Path('tests/my_conversations.json').read_text())

@pytest.mark.parametrize('case', DATA['conversations'], ids=lambda c:c['name'])
def test_rules_baseline(case):
    tools = ToolBox(DATA['orders'], DATA['policy'], case['customer'])
    result = execute(interpret(case['messages']), tools, tools.approver(case['approve']))
    calls = [c['tool'] for c in tools.calls]
    assert result['reply']
    for name in case.get('must_call', []):
        assert name in calls
    for name in case.get('must_not_call', []):
        assert name not in calls
