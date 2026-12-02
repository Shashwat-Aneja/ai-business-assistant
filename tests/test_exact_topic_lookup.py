import json
import pytest
import assistant as m

def test_exact_lookup_normalizes_topic_but_refuses_partial_question():
    assert m.query_record('PROFIT__MARGIN',exact_topic=True)['answer']==m.RESPONSES['profit margin']
    assert m.query_record('explain profit margin',exact_topic=True)['answer']==m.respond('')
    assert m.query_record('explain profit margin')['answer']==m.RESPONSES['profit margin']

def test_batch_exact_mode_emits_one_record_per_query(tmp_path,capsys):
    path=tmp_path/'queries.txt';path.write_text('profit\nexplain profit\n')
    assert m.main(['--queries-file',str(path),'--exact-topic'])==0
    rows=[json.loads(x) for x in capsys.readouterr().out.splitlines()]
    assert [x['answer'] for x in rows]==[m.RESPONSES['profit'],m.respond('')]

@pytest.mark.parametrize('args',[['--exact-topic'],['profit','--exact-topic','--suggestions'],['--topics','--exact-topic']])
def test_incompatible_exact_modes_fail_with_usage_error(args):
    with pytest.raises(SystemExit) as exc:m.main(args)
    assert exc.value.code==2
