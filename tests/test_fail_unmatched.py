import json,subprocess,sys
import assistant as m

def test_mixed_batch_completes_all_rows_but_signals_unmatched(tmp_path,capsys):
    path=tmp_path/'queries.txt';path.write_text('profit\nunknown subject\nroi\n')
    assert m.main(['--queries-file',str(path),'--fail-unmatched'])==1
    records=[json.loads(x) for x in capsys.readouterr().out.splitlines()]
    assert [x['matched'] for x in records]==[True,False,True]

def test_exact_matching_status_and_default_shape():
    assert m.query_record('explain profit',exact_topic=True,include_match_status=True)['matched'] is False
    assert m.query_record('profit',exact_topic=True,include_match_status=True)['matched'] is True
    assert 'matched' not in m.query_record('unknown subject')

def test_script_exit_status_reaches_shell():
    result=subprocess.run([sys.executable,m.__file__,'unknown subject','--json','--fail-unmatched'],capture_output=True,text=True)
    assert result.returncode==1 and json.loads(result.stdout)['matched'] is False
