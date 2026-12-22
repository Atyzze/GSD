from __future__ import annotations

import itertools
import json

import pytest

from graph_scale_dynamics.operations import dex as D, dex3 as X, register as R, dex_check
from graph_scale_dynamics.observability import fingerprint as F
from tests.unit.test_a_dex_carries_its_calibration_table_and_reads_as_before import _second
from tests.unit.test_the_register_holds_zones_only_each_with_every_reading_by_its_size import _print


@pytest.mark.parametrize('contract', X.WRITTEN)
def test_legacy_and_new_round_trip_and_reject_truncated_counts(contract):
    found = _second()
    packed = X.pack(found, None, contract=contract)
    assert list(D._rows(X.unpack(packed)[D.READINGS])) == list(D._rows(found[D.READINGS]))
    manifest = json.loads(packed[X.MANIFEST])
    manifest['tables'][X.CHAIN_RUNS]['rows'] -= 1
    packed[X.MANIFEST] = json.dumps(manifest).encode()
    with pytest.raises(ValueError):
        X.unpack(packed)


@pytest.mark.parametrize('change', ['missing', 'extra', 'absent', 'duplicate', 'layout', 'document'])
def test_invalid_manifest_or_layout_is_refused(change):
    packed = X.pack(_second(), None, contract=X.ROOTED)
    manifest = json.loads(packed[X.MANIFEST])
    if change == 'missing':
        packed.pop(X.CHAIN_RUNS)
    elif change == 'layout':
        manifest['tables'][X.CHAIN_RUNS]['layout'] = 'rows'
    elif change == 'document':
        manifest['document']['made_utc'] = 'changed'
    else:
        import gzip, hashlib
        rows = [json.loads(line) for line in gzip.decompress(packed[X.CHAIN_RUNS]).splitlines()]
        if change == 'extra':
            rows[0]['values'].append(42)
        elif change == 'absent':
            rows[0]['absent'].append(-1)
        else:
            rows.append(rows[0])
        raw = b''.join(X.line(row) for row in rows)
        packed[X.CHAIN_RUNS] = X.gzipped(raw)
        manifest['tables'][X.CHAIN_RUNS]['sha256'] = hashlib.sha256(raw).hexdigest()
    if change != 'document':
        manifest['root_sha256'] = X.manifest_hash(manifest)
    packed[X.MANIFEST] = json.dumps(manifest).encode()
    with pytest.raises(ValueError):
        X.checked(packed)


def test_no_overlap_or_incomplete_read_is_not_agreement():
    a = _print(bcc=('moved', 2, 2))
    b = _print(empty=('empty', None, None))
    for other in (b, dict(a, n=8192), {'n': a['n'], 'starts': {'bcc': {'state': 'moved', 'probes': {}}}}):
        found = R.note({}, 'a', check=None, recorded=a, ours=other, campaign='1', n=4096, whole=True)
        assert found['how'] == R.INSUFFICIENT and not found['here']
    assert F.alike(a, b)[0] is None


def test_conflicting_history_is_order_independent_and_a_law_run_further_here_stays_confirmed(monkeypatch):
    monkeypatch.setattr(D, 'utc_now', lambda: 'now')
    row = dict(law='a', n=64, seed=0, replicate=0, chain=0, init='empty', ran=True, moves=100,
               accepted_moves=20, final_edges=10, peak_edges=20, max_degree=3, work_units=1000,
               termination='certified', science='s', source='one')
    history = [row, dict(row, final_edges=11, source='two'), dict(row, source='three')]
    results = [D.verify(list(order), [row], by='here', science='s')['a'] for order in itertools.permutations(history)]
    assert all(result == results[0] for result in results)
    check = results[0]
    assert check['conflicts'] == 1 and check['differ'] == 1 and not check['agree']
    assert R.verdict_of(check, []) == R.OTHERWISE
    partial = D.verify([row], [row, dict(row, seed=1)], by='here', science='s')['a']
    assert partial['agree'] == 1 and not partial['complete'] and partial['chains'] == 2
    assert dex_check.verdict_of(partial) == 'confirmed' and R.verdict_of(partial, None) == R.TO_THE_BIT


def test_a_dex_is_written_in_contract_3_unless_the_rooted_3_is_asked_for():
    assert json.loads(X.pack(_second(), None)[X.MANIFEST])['contract'] == X.CONTRACT == 'gsd-dex-3'
    rooted = X.pack(_second(), None, contract=X.ROOTED)
    assert json.loads(rooted[X.MANIFEST])['contract'] == 'gsd-dex-3-rooted' and X.unpack(rooted)


def test_a_rooted_dex_written_as_gsd_dex_4_before_1020_is_read_as_it_was():
    from graph_scale_dynamics.operations import dex_contracts as DC
    rooted = X.pack(_second(), None, contract=X.ROOTED)
    manifest = json.loads(rooted[X.MANIFEST])
    manifest['contract'] = DC.ROOTED_UNTIL_1020
    manifest['root_sha256'] = X.manifest_hash(manifest)
    before = dict(rooted, **{X.MANIFEST: json.dumps(manifest).encode()})
    assert X.unpack(before) == X.unpack(rooted)
    with pytest.raises(ValueError, match="not '6'"):
        DC.written_as("6")
    assert DC.written_as("3r") == X.ROOTED and set(DC.every()) == {"gsd-dex-1", "gsd-dex-2", "gsd-dex-3",
                                                                   "gsd-dex-3-rooted", "gsd-dex-4", "gsd-dex-5"}
