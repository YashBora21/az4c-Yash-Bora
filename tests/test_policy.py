import json
from pathlib import Path
from support.policy import execute
from support.tools import ToolBox


def test_exact_approval():
    data = json.loads(Path('tests/my_conversations.json').read_text())
    tools = ToolBox(data['orders'], data['policy'], 'test.one@example.com')
    execute({'intent': 'refund', 'order_id': 'BL-10001', 'amount': 100}, tools, tools.approver(True))
    assert [c['tool'] for c in tools.calls] == ['lookup_order', 'approve', 'request_refund']
    assert tools.calls[1]['args'] == tools.calls[2]['args']
