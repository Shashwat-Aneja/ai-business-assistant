import pytest
from assistant import respond, main

def test_one_shot_and_library_queries_have_same_budget():
    with pytest.raises(ValueError,match='16384'):respond('x'*16385)
    with pytest.raises(SystemExit) as exc:main(['x'*16385,'--json'])
    assert exc.value.code==2

def test_interactive_loop_recovers_after_overlong_query(monkeypatch,capsys):
    queries=iter(['x'*16385,'profit','exit'])
    monkeypatch.setattr('builtins.input',lambda prompt:next(queries))
    main([])
    output=capsys.readouterr().out
    assert '16384' in output and 'Profit = Revenue - Expenses' in output
