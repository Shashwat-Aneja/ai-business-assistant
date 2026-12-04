import pytest
import assistant as m

@pytest.mark.parametrize('flag',['all_matches','suggestions'])
@pytest.mark.parametrize('value',['false',0,None,[]])
def test_invalid_modes_fail_before_answer_or_suggestion_work(flag,value,monkeypatch):
    monkeypatch.setattr(m,'respond',lambda *a:pytest.fail('reject before query work'))
    with pytest.raises(ValueError,match=flag):m.query_record('profit',**{flag:value})

def test_false_booleans_keep_default_record_shape():
    record=m.query_record('profit',all_matches=False,suggestions=False)
    assert record=={'query':'profit','answer':m.RESPONSES['profit']}
