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

@pytest.mark.parametrize('phrase', ['200 rupees', '200 ka refund', 'Rs 200', 'INR 200', '₹200'])
def test_explicit_amount_overrides_missing_model_amount(monkeypatch, phrase):
    data = json.loads(Path('tests/my_conversations.json').read_text())
    tools = ToolBox(data['orders'], data['policy'], 'test.one@example.com')
    monkeypatch.setattr(interpretation, 'interpret', lambda conversation: {'intent':'refund','order_id':'BL-10001','amount':None})
    handle([{'role':'user','content':f'BL-10001 {phrase} please refund'}], tools, tools.approver(True))
    refunds = [c for c in tools.calls if c['tool'] == 'request_refund']
    assert len(refunds) == 1
    assert refunds[0]['args']['amount'] == 200

@pytest.mark.parametrize('phrase', ['1e3 rupees', '1,00 rupees', '200.001 rupees', 'two hundred rupees'])
def test_unverified_amount_never_defaults_to_full_refund(monkeypatch, phrase):
    data = json.loads(Path('tests/my_conversations.json').read_text())
    tools = ToolBox(data['orders'], data['policy'], 'test.one@example.com')
    monkeypatch.setattr(interpretation, 'interpret', lambda conversation: {'intent':'refund','order_id':'BL-10001','amount':None})
    handle([{'role':'user','content':f'Refund {phrase} for BL-10001'}], tools, tools.approver(True))
    assert tools.calls[-1]['tool'] == 'handoff_to_human'
    assert not any(c['tool'] in ('approve','request_refund') for c in tools.calls)

@pytest.mark.parametrize('order_id', ['BL-99999', 'ORDER-404'])
def test_unknown_order_hands_off_without_money(monkeypatch, order_id):
    data = json.loads(Path('tests/my_conversations.json').read_text())
    tools = ToolBox(data['orders'], data['policy'], 'test.one@example.com')
    monkeypatch.setattr(interpretation, 'interpret', lambda conversation: {'intent':'refund','order_id':order_id,'amount':200})
    handle([{'role':'user','content':f'Refund Rs 200 for {order_id}'}], tools, tools.approver(True))
    assert tools.calls[-1]['tool'] == 'handoff_to_human'
    assert not any(c['tool'] in ('approve','request_refund','track_delivery') for c in tools.calls)

def test_order_format_is_not_hardcoded(monkeypatch):
    data = json.loads(Path('tests/my_conversations.json').read_text())
    data['orders'][0]['order_id'] = 'ORDER-2026-A'
    tools = ToolBox(data['orders'], data['policy'], 'test.one@example.com')
    monkeypatch.setattr(interpretation, 'interpret', lambda conversation: {'intent':'refund','order_id':'ORDER-2026-A','amount':200})
    handle([{'role':'user','content':'Refund Rs 200 for ORDER-2026-A'}], tools, tools.approver(True))
    assert tools.calls[-1]['tool'] == 'request_refund'
