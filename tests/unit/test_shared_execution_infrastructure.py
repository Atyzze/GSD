from graph_scale_dynamics.db.connection import DatabaseOperationalError
from graph_scale_dynamics.db.fenced_operations import RETRY, retry_fenced_write
from graph_scale_dynamics.operations import process_resources
from graph_scale_dynamics.scheduling import work_groups as W
import pytest


def test_unknown_write_is_reconciled_before_renew_or_repeat():
    actions = []
    def write(waited):
        actions.append('write')
        raise DatabaseOperationalError('lost reply', transient=True, outcome_unknown=True)
    def retry(exc, unknown, waited, index):
        assert unknown
        actions.append('retry')
        return RETRY
    def read():
        actions.append('read')
        return False
    answer, _ = retry_fenced_write(write, reconcile=read, on_retry=retry, delay=lambda i: 0, limit=1)
    assert answer is False and actions == ['write', 'retry', 'read']


def test_nonfinite_shares_are_rejected_without_overflow():
    assert W.parse_shares({'a': float('inf'), 'b': 1}) == {}
    assert W.parse_shares({'a': float('nan'), 'b': 1}) == {}
    assert W.parse_shares({'a': 1e308, 'b': 1e308}) == {'a': .5, 'b': .5}


def test_a_split_reads_as_its_plain_fractions():
    assert W.parse_shares({'a': 1, 'b': 9}) == {'a': 0.1, 'b': 0.9}
    assert W.parse_shares({'a': 1, 'b': 2}) == {'a': 1 / 3, 'b': 2 / 3}
    assert W.parse_shares({'a': 0.2, 'b': 0.3, 'c': 0.5}) == {'a': 0.2 / (0.2 + 0.3 + 0.5), 'b': 0.3 / (0.2 + 0.3 + 0.5),
                                                              'c': 0.5 / (0.2 + 0.3 + 0.5)}


def test_failed_affinity_is_not_remembered_as_enforced(monkeypatch):
    class Repo:
        def get_flag(self, key, default):
            return '0'
    now = [0.0]
    attempts = []
    def setter(tid, cpus):
        attempts.append(tid)
        if len(attempts) == 1:
            raise OSError('denied')
    monkeypatch.setattr(W, 'process_tasks', lambda pid: [pid])
    pinned = W.Pinned(Repo(), 4, clock=lambda: now[0], setter=setter, allowed={0, 1})
    pinned.cpus = None
    now[0] = 6
    assert not pinned.keep() and pinned.cpus is None
    now[0] = 12
    assert pinned.keep() and pinned.cpus == {1} and attempts == [4, 4]


def test_resource_preference_and_peaks_are_shared():
    assert process_resources.reservation_observation({'pss_bytes': 3, 'uss_bytes': 4, 'rss_bytes': 9}) == 3
    assert process_resources.reservation_observation({'uss_bytes': 4, 'rss_bytes': 9}) == 4
    peaks = {'rss_bytes': 10}
    process_resources.update_peaks(peaks, {'rss_bytes': 5, 'pss_bytes': 6}, include_cpu=True)
    assert peaks['rss_bytes'] == 10 and peaks['pss_bytes'] == 6 and peaks['user_cpu_seconds'] == 0
