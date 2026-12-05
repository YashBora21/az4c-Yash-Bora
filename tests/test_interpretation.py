import pytest
import urllib.error
from support import interpretation


def test_transient_failure_retries_once(monkeypatch):
    calls = []
    def chat(messages):
        calls.append(messages)
        if len(calls) == 1:
            raise TimeoutError()
        return {'content': '{"intent":"track","order_id":"BL-10002","amount":null}'}
    monkeypatch.setattr(interpretation, 'chat', chat)
    assert interpretation.interpret([{'role':'user','content':'Track BL-10002'}])['intent'] == 'track'
    assert len(calls) == 2


def test_invalid_output_hands_off(monkeypatch):
    monkeypatch.setattr(interpretation, 'chat', lambda messages: {'content':'invalid'})
    assert interpretation.interpret([{'role':'user','content':'refund'}]) == {'intent':'handoff'}


def test_persistent_failure_hands_off(monkeypatch):
    calls = []
    def chat(messages):
        calls.append(messages)
        raise TimeoutError()
    monkeypatch.setattr(interpretation, 'chat', chat)
    assert interpretation.interpret([{'role':'user','content':'refund'}]) == {'intent':'handoff'}
    assert len(calls) == 2
