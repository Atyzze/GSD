from __future__ import annotations

import io
import json
import shutil
import subprocess
import tarfile

import pytest

from graph_scale_dynamics.operations import study as S
from graph_scale_dynamics.operations.campaign_control import shipped_spec
from graph_scale_dynamics.reporting import study_bundle as B

pytestmark = pytest.mark.skipif(shutil.which("zstd") is None, reason="the bundle codec is zstd")


ANCHOR = {"contract": "anchor-1", "candidate_id": "a" * 64, "campaign_id": "2", "status": "probe_around",
          "readings": [{"n": 65536, "d_s": 2.19, "mean_degree": 4.03, "residual": -0.84}]}


class Conn:
    def execute(self, sql, params=()):
        class Result:
            def fetchone(self):
                return {"c": 5000} if "COUNT(*)" in sql else None

            def fetchall(self):
                return [{"document": json.dumps(ANCHOR)}] if "FROM anchors" in sql else []
        return Result()


class Repo:
    def __init__(self):
        specs = dict(S.quadrant_specs(shipped_spec()))
        self.specs = {str(i + 1): spec for i, spec in enumerate(specs.values())}
        self.flags = {f"{S.LAW_BUDGET_PREFIX}{cid}": "5000" for cid in self.specs}
        self.flags[f"{S.BUDGET_REACHED_PREFIX}1"] = json.dumps({"at": "2026-09-27T09:00:00Z"})
        self.conn = Conn()

    def campaign(self, campaign_id):
        spec = self.specs.get(str(campaign_id))
        return None if spec is None else {"campaign_id": str(campaign_id), "status": "active", "spec": spec,
                                          "workers_target": 8, "created_utc": "2026-09-26T18:00:00Z"}

    def get_flag(self, key, default=None):
        return self.flags.get(key, default)

    def all_campaigns(self):
        return [self.campaign(cid) for cid in self.specs]

    def campaign_link(self, campaign_id):
        return None

    def campaign_pending_work(self, campaign_id):
        return False


def _members(path):
    return {name: payload for name, _kind, payload in _listing(path)}


def _listing(path):
    with subprocess.Popen(["zstd", "-dc", str(path)], stdout=subprocess.PIPE) as unzstd:
        data = unzstd.stdout.read()
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:") as archive:
        return [(m.name, m.type, archive.extractfile(m).read() if m.isfile() else None) for m in archive]


def _recorded(base, study="GSD533"):
    from graph_scale_dynamics.operations import study_record as R
    R.write(base.parent, study=study, kind=R.DESIGNED, chosen_by=R.BY_FLAG, log=lambda *_: None)
    return base


def test_the_study_is_the_one_its_first_start_recorded_not_the_folder_s_name(tmp_path):
    from graph_scale_dynamics.operations import study_record as R
    base = tmp_path / "251" / "main" / "var" / "reports"
    assert B.study_id(base) == "default"
    R.write(base.parent, study="256", kind=R.DESIGNED, chosen_by=R.BY_FLAG, log=lambda *_: None)
    assert B.study_id(base) == "256"


