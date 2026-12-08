import json
import pytest
import assistant as m

def test_threshold_changes_real_fuzzy_suggestions_without_changing_exact_answers(monkeypatch):
    monkeypatch.setattr(m,'RESPONSES',{'budget':'plan'})
    assert m.query_record('budge',suggestions=True,suggestion_cutoff=.5)['suggestions']==['budget']
    assert m.query_record('budge',suggestions=True,suggestion_cutoff=1)['suggestions']==[]
    assert m.query_record('budget',suggestions=True,suggestion_cutoff=1)['answer']=='plan'

def test_batch_cli_forwards_threshold_with_existing_limit(tmp_path,capsys,monkeypatch):
    monkeypatch.setattr(m,'RESPONSES',{'budget':'plan'})
    path=tmp_path/'queries.txt';path.write_text('budge\n')
    assert m.main(['--queries-file',str(path),'--suggestions','--suggestion-limit','1','--suggestion-cutoff','1'])==0
    assert json.loads(capsys.readouterr().out)['suggestions']==[]

@pytest.mark.parametrize('value',[True,None,-.1,1.1,float('nan'),float('inf'),'0.5',10**1000])
def test_invalid_cutoff_precedes_matching(value,monkeypatch):
    monkeypatch.setattr(m,'respond',lambda _:pytest.fail('no matching work'))
    with pytest.raises(ValueError,match='suggestion_cutoff'):m.query_record('x',suggestion_cutoff=value)
