from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class LawReading:
    rows: tuple[dict, ...]
    starts: list | None

    @classmethod
    def load(cls, repo, campaign_id, law):
        from graph_scale_dynamics.operations import dex_groups
        rows = dex_groups.rows_of(repo, str(campaign_id), str(law))
        spec = (repo.campaign(str(campaign_id)) or {}).get('spec') or {}
        return cls(tuple(rows), (spec.get('sampling_contract') or {}).get('given_starts'))

    def seeds(self):
        seeds = {}
        for row in self.rows:
            seeds.setdefault(int(row['n']), set()).add(int(row['seed']))
        return seeds

    def at_least(self, minimum):
        if not minimum:
            return self
        seeds = self.seeds()
        return LawReading(tuple(row for row in self.rows if len(seeds[int(row['n'])]) >= int(minimum)), self.starts)

    def chains(self):
        from graph_scale_dynamics.observability import two_chains
        return two_chains.chains_per_rung(list(self.rows), self.starts)

    def kinds(self):
        from graph_scale_dynamics.observability import law_kind
        return {int(n): k for n, k in law_kind.kinds(self.chains()).items()}

    def seed_kinds(self):
        return {seed: LawReading(tuple(row for row in self.rows if int(row['seed']) == seed), self.starts).kinds()
                for seed in sorted({int(row['seed']) for row in self.rows})}
