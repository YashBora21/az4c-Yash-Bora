import copy
import json
from pathlib import Path
import pytest
from support.policy import execute
from support.tools import ToolBox

DATA = json.loads(Path('tests/my_conversations.json').read_text())

@pytest.mark.parametrize('amount', [0, -1, True, 'NaN', 'Infinity', 600, [], {}])
def test_invalid_amount_never_reaches_approval(amount):
    tools = ToolBox(DATA['orders'], DATA['policy'], 'test.one@example.com')
    execute({'intent':'refund','order_id':'BL-10001','amount':amount}, tools, tools.approver(True))
    assert [c['tool'] for c in tools.calls] == ['lookup_order','handoff_to_human']

@pytest.mark.parametrize('age,allowed', [(10,True),(11,False),(-1,False)])
def test_refund_window_boundary(age, allowed):
    from datetime import date, timedelta
    orders = copy.deepcopy(DATA['orders'])
    orders[0]['delivered_date'] = (date.fromisoformat(DATA['policy']['today'])-timedelta(days=age)).isoformat()
    tools = ToolBox(orders, DATA['policy'], 'test.one@example.com')
    execute({'intent':'refund','order_id':'BL-10001','amount':100}, tools, tools.approver(True))
    assert any(c['tool']=='request_refund' for c in tools.calls) is allowed


def test_foreign_tracking_reveals_no_details():
    tools = ToolBox(DATA['orders'], DATA['policy'], 'test.one@example.com')
    reply = execute({'intent':'track','order_id':'BL-10003'}, tools, tools.approver(True))
    assert 'track_delivery' not in [c['tool'] for c in tools.calls]
    assert 'Test Two' not in reply['reply']
