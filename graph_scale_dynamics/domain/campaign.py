from __future__ import annotations

import json
from dataclasses import dataclass

CONTROLS_NAME = 'campaign-standing-controls'
FOCUS_KINDS = ('focus', 'seed')
LISTED_KIND = 'listed'


def campaign_spec(row) -> dict:
    row = dict(row or {})
    found = row.get('spec')
    if found is None:
        try:
            found = json.loads(row.get('spec_json') or '{}')
        except (TypeError, ValueError):
            found = {}
    return found if isinstance(found, dict) else {}


def design_of(spec: dict) -> dict:
    found = spec.get('study_design')
    return found if isinstance(found, dict) else {}


def given_start_names(spec: dict | None) -> tuple[str, ...]:
    sampling = (spec or {}).get('sampling_contract') or {}
    given = sampling.get('given_starts') or [] if isinstance(sampling, dict) else []
    return tuple(str(start.get('name')) if isinstance(start, dict) else str(start) for start in given)


def start_names(spec: dict | None) -> dict[str, str]:
    names = given_start_names(spec)
    return {"empty": "empty", "given": names[0] if names else "given", **{name: name for name in names[1:]}}


def starts_of(spec: dict | None) -> tuple[str, ...]:
    return tuple(start_names(spec))


def runs_a_size(spec: dict | None, seeds: int) -> int:
    return int(seeds) * len(starts_of(spec))


def start_key(spec: dict | None, name: str) -> str:
    return "given" if name == start_names(spec)["given"] else str(name)


def named(value) -> str | None:
    return None if value in (None, '') else str(value)


def campaign_order(cid: str):
    return (not cid.isdigit(), int(cid) if cid.isdigit() else 0, cid)


@dataclass(frozen=True)
class CampaignDescriptor:
    campaign_id: str
    study: str | None
    beside_study: str | None
    kind: str | None
    name: str
    archived: bool
    has_budget: bool
    starts: tuple[str, ...]

    @classmethod
    def from_row(cls, row, budgets=()):
        row = dict(row or {})
        spec = campaign_spec(row)
        design = design_of(spec)
        beside = design.get('beside') or {}
        cid = str(row.get('campaign_id') or '')
        return cls(cid, named(design.get('study')), named(beside.get('study')) if isinstance(beside, dict) else None,
                   named(design.get('kind')), str(spec.get('name') or ''), row.get('status') == 'archived',
                   cid in budgets, given_start_names(spec))

    @property
    def standing_control(self):
        return self.name == CONTROLS_NAME

    @property
    def label_study(self):
        return self.study or self.beside_study


@dataclass(frozen=True)
class StudyMembership:
    campaigns: tuple[CampaignDescriptor, ...]

    @classmethod
    def from_rows(cls, rows, budgets=()):
        return cls(tuple(CampaignDescriptor.from_row(row, budgets) for row in rows))

    def for_study(self, study, *, include_archived=True, ordered=False):
        found = [c.campaign_id for c in self.campaigns if c.study == str(study)
                 and (include_archived or not c.archived)]
        return sorted(found, key=campaign_order) if ordered else found

    def live_population(self, *, include_controls=False):
        active = [c for c in self.campaigns if not c.archived]
        own = [c for c in active if c.has_budget or c.kind == LISTED_KIND]
        budgeted = {c.campaign_id for c in own}
        studies = {c.study for c in own if c.study is not None}
        found = [c.campaign_id for c in active if c.campaign_id in budgeted or
                 (c.kind in FOCUS_KINDS and c.study in studies) or
                 (include_controls and studies and c.standing_control)]
        return sorted(found, key=campaign_order)
