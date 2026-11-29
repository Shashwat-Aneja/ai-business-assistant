import os
import pytest
from assistant import read_queries, main

@pytest.mark.skipif(not hasattr(os,'mkfifo') or not hasattr(os,'O_NONBLOCK'),reason='requires POSIX FIFOs')
def test_fifo_rejected_without_waiting_for_writer(tmp_path):
    fifo=tmp_path/'queries';os.mkfifo(fifo)
    with pytest.raises(ValueError,match='regular file'):read_queries(fifo)
    with pytest.raises(SystemExit) as exc:main(['--queries-file',str(fifo)])
    assert exc.value.code==2

def test_regular_file_and_symlink_still_work(tmp_path):
    source=tmp_path/'queries.txt';source.write_text('profit\n')
    alias=tmp_path/'alias.txt';alias.symlink_to(source)
    assert read_queries(alias)==['profit']
