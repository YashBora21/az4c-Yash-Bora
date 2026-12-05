from support.agent import handle
from support import interpretation
from support.tools import ToolBox
import json
from pathlib import Path


def test_invented_order_is_not_executed(monkeypatch):
    data = json.loads(Path('tests/my_conversations.json').read_text())
    tools = ToolBox(data['orders'],data['policy'],'test.one@example.com')
    monkeypatch.setattr(interpretation,'interpret',lambda conversation:{'intent':'refund','order_id':'BL-10001','amount':100})
    handle([{'role':'user','content':'Refund please'}],tools,tools.approver(True))
    assert [c['tool'] for c in tools.calls] == ['handoff_to_human']

import pytest

@pytest.mark.parametrize('amount',['1,000','1,000.50','1e3','1,00'])
def test_complete_currency_token(monkeypatch, amount):
    data = json.loads(Path('tests/my_conversations.json').read_text())
    tools = ToolBox(data['orders'],data['policy'],'test.one@example.com')
    monkeypatch.setattr(interpretation,'interpret',lambda conversation:{'intent':'refund','order_id':'BL-10001','amount':1000})
    handle([{'role':'user','content':f'Refund Rs {amount} for BL-10001'}],tools,tools.approver(True))
    assert 'request_refund' not in [c['tool'] for c in tools.calls]
