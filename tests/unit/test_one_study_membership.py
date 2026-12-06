from __future__ import annotations

import json

from graph_scale_dynamics.domain.campaign import StudyMembership, CampaignDescriptor
from graph_scale_dynamics.operations import study_map, dex, law_code
from graph_scale_dynamics.operations.law_reading import LawReading
from graph_scale_dynamics.services.api import selection_route


def campaign(cid, study=None, kind=None, status='active', name='', **extra):
    return {'campaign_id': cid, 'status': status, 'spec': {'name': name, 'study_design': {'study': study, 'kind': kind, **extra}}}


def test_shared_population_keeps_explicit_policies():
    rows = [campaign('10', 's', 'blind'), campaign('2', 's', 'focus'), campaign('3', 's', 'seed'),
            campaign('4', 's', 'focus', status='archived'), campaign('5', 't', 'focus'),
            campaign('6', name='campaign-standing-controls'), campaign('7', 's', 'blind'),
            campaign('8', 't', 'blind', status='archived'), campaign('9')]
    membership = StudyMembership.from_rows(rows, {'10', '8', '9'})
    assert membership.for_study('s') == ['10', '2', '3', '4', '7']
    assert membership.for_study('s', ordered=True) == ['2', '3', '4', '7', '10']
    assert membership.live_population() == ['2', '3', '9', '10']
    assert membership.live_population(include_controls=True) == ['2', '3', '6', '9', '10']

    class Repo:
        def all_campaigns(self):
            return rows
        def campaign(self, cid):
            return campaign(cid, beside={'study': 's'})
        class conn:
            @staticmethod
            def execute(sql, params=()):
                result = ([{'key': 'law_budget:'+cid} for cid in ('10', '8', '9')] if 'FROM control' in sql else
                          [dict(row, spec_json=json.dumps(row['spec'])) for row in rows])
                return type('Rows', (), {'fetchall': lambda self: result})()
    repo = Repo()
    assert study_map.study_campaigns(repo, 's') == membership.for_study('s')
    assert dex.study_campaigns(repo, 's') == membership.for_study('s', ordered=True)
    assert selection_route.study_campaigns(repo) == membership.live_population()
    assert law_code.study_of(repo, '2') == 's'
    assert CampaignDescriptor.from_row({'spec_json': '[]'}).study is None


def test_law_reading_keeps_declared_seed_threshold_and_order(monkeypatch):
    from graph_scale_dynamics.observability import two_chains, law_kind
    rows = [{'n': 64, 'seed': 1}, {'n': 64, 'seed': 2}, {'n': 256, 'seed': 1}, {'n': 256, 'seed': 1}]
    reading = LawReading(tuple(rows), ['square'])
    monkeypatch.setattr(two_chains, 'chains_per_rung', lambda rows, starts: (rows, starts))
    monkeypatch.setattr(law_kind, 'kinds', lambda chains: {r['n']: chains[1][0] for r in chains[0]})
    assert reading.at_least(2).kinds() == {64: 'square'}
    assert reading.kinds() == {64: 'square', 256: 'square'}
    assert reading.seed_kinds() == {1: {64: 'square', 256: 'square'}, 2: {64: 'square'}}
