import json
import pytest
from assistant import main

def test_topic_search_is_normalized_and_sorted(capsys):
    assert main(['--search-topics','ＭＡＲＧＩＮ','--json'])==0
    assert json.loads(capsys.readouterr().out)==['gross margin','operating margin','profit margin']
    assert main(['--search-topics','profit margin','--json'])==0
    assert json.loads(capsys.readouterr().out)==['profit margin']

@pytest.mark.parametrize('args',[['--search-topics',' '],['--search-topics','profit','--topics'],['profit','--search-topics','margin']])
def test_invalid_search_mode_has_usage_error(args):
    with pytest.raises(SystemExit) as exc:main(args)
    assert exc.value.code==2
