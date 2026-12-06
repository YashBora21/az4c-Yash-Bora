import json
import re
from pathlib import Path
import pytest
from assistant import answer

CASES=json.loads(Path(__file__).with_name('questions.json').read_text())

@pytest.mark.parametrize('item',CASES,ids=lambda item:item['question'][:65])
def test_own_question(item):
    got=answer(item['question'])
    assert set(got)=={'answer','section'}
    assert len(got['answer'])<800
    if item['section'] is None:
        assert got['section'] is None
        assert 'ask hr' in got['answer'].lower()
        return
    assert str(got['section']).startswith(item['section']+' '),got
    text=got['answer'].lower().replace(',','')
    for fact in item['must_include']:
        assert fact in text,got
