import json
import pytest
import assistant as m

def test_suggestion_limit_reaches_matching_and_keeps_default_shape(monkeypatch):
    calls=[]
    monkeypatch.setattr(m.difflib,'get_close_matches',lambda query,names,n,cutoff:(calls.append(n) or list(names)[:n]))
    result=m.query_record('unknown',suggestions=True,suggestion_limit=1)
    assert len(result['suggestions'])==1 and calls==[1]
    assert 'suggestions' not in m.query_record('unknown')

def test_cli_batch_honors_suggestion_limit(tmp_path,capsys,monkeypatch):
    monkeypatch.setattr(m.difflib,'get_close_matches',lambda query,names,n,cutoff:list(names)[:n])
    path=tmp_path/'queries.txt';path.write_text('unknown\nother unknown\n')
    assert m.main(['--queries-file',str(path),'--suggestions','--suggestion-limit','1'])==0
    assert all(len(json.loads(line)['suggestions'])==1 for line in capsys.readouterr().out.splitlines())

@pytest.mark.parametrize('value',[0,11,True,'2'])
def test_invalid_limit_precedes_response_work(value,monkeypatch):
    monkeypatch.setattr(m,'respond',lambda _:pytest.fail('no matching work'))
    with pytest.raises(ValueError,match='suggestion_limit'):m.query_record('x',suggestion_limit=value)
