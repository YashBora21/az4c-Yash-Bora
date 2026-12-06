from assistant.retrieval import sections, retrieve

TEXT = '''# Handbook
### 4.1 Casual leave
Employees get 11 days of casual leave.
### 5.1 Hybrid work
Work from home two days per week.
## Appendix A: Superseded
### A.1 Old casual leave
Employees get 99 days of casual leave.
'''


def test_sections_exclude_superseded_appendix():
    result = sections(TEXT)
    assert [s['section'] for s in result] == ['4.1 Casual leave','5.1 Hybrid work']
    assert '99' not in str(result)


def test_retrieval_retains_section_and_current_fact():
    result = retrieve('How much casual leave?', sections(TEXT))
    assert result[0]['section'] == '4.1 Casual leave'
    assert '11' in result[0]['text']
