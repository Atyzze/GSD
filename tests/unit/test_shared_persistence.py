from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Lock, Barrier
import time
import pytest
from graph_scale_dynamics.db.control_documents import ControlDocument, mutation_lock
from graph_scale_dynamics.infrastructure.files import atomic_write, staged_file


def test_publication_is_unique_and_failure_does_not_replace(tmp_path):
    target = tmp_path / 'evidence'
    assert atomic_write(target, b'old')
    with pytest.raises(ValueError):
        with staged_file(target) as first:
            first.write_bytes(b'bad')
            with staged_file(target) as second:
                assert first != second
                second.write_bytes(b'new')
            raise ValueError('failed')
    assert target.read_bytes() == b'new'
    assert list(tmp_path.iterdir()) == [target]
    assert not atomic_write(target, b'new', skip_unchanged=True)
    assert atomic_write(target, b'durable', durable=True)


def test_document_mutation_serializes_load_and_save():
    lock = Lock()
    flags = {}
    start = Barrier(2)
    class Repo:
        def acquire_advisory_lock(self, name):
            lock.acquire()
        def release_advisory_lock(self, name):
            lock.release()
        def get_flag(self, key, default):
            return flags.get(key, default)
        def set_flag(self, key, value):
            flags[key] = value
    def work(key):
        repo = Repo()
        start.wait()
        with mutation_lock(repo, 'state'):
            document = ControlDocument(repo, 'state', default={})
            def change(value):
                time.sleep(.01)
                return dict(value, **{key: True})
            document.update(change)
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(work, ['a', 'b']))
    assert ControlDocument(Repo(), 'state').read() == {'a': True, 'b': True}
