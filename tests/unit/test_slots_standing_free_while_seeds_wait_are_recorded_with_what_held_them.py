from __future__ import annotations

import json

from graph_scale_dynamics.observability import fleet_stalls as S


class Rows:
    def __init__(self, rows):
        self.rows = rows

    def fetchall(self):
        return self.rows

    def fetchone(self):
        return self.rows[0] if self.rows else None


class Conn:
    def __init__(self, waiting: int, busy: list[dict]):
        self.waiting, self.busy, self.asked = waiting, busy, []

    def execute(self, sql, params=()):
        self.asked.append(sql)
        if "FROM jobs" in sql:
            return Rows([{"c": self.waiting}])
        if "pg_stat_activity" in sql:
            return Rows(self.busy)
        if "scheduler_state" in sql:
            return Rows([{"singleton": True, "paused": False, "total_slots": 16, "simulation_slots": 12, "analysis_slots": 4,
                          "queued_simulations": self.waiting, "blocked_simulations": 0, "leased_simulations": 2,
                          "analysis_backlog": 0, "updated_utc": "t"}])
        if "service_heartbeats" in sql:
            return Rows([{"service": "executor-3-77", "sampled_utc": "t", "detail_json": json.dumps({"slot": 3, "role": "simulation",
                                                                                                    "worked": False})}])
        if "control" in sql or "flag" in sql.lower():
            return Rows([])
        return Rows([])


class Repo:
    def __init__(self, conn):
        self.conn = conn


BUSY = [{"pid": 41, "process": "gsd-controller", "state": "idle in transaction", "wait_type": "Client", "wait_event": "ClientRead",
         "in_transaction": 48.2, "in_query": 47.9, "query": "UPDATE jobs SET priority=priority+?  WHERE campaign_id=?",
         "blocked_by": []},
        {"pid": 52, "process": "gsd-executor", "state": "active", "wait_type": "", "wait_event": "", "in_transaction": 2.0,
         "in_query": 2.0, "query": "WITH picked AS (SELECT j.job_id FROM jobs j", "blocked_by": [41]}]


def test_a_stall_is_four_free_slots_or_more_while_a_seed_waits():
    assert S.stalled(16, 12, 5) and S.stalled(16, 0, 1)
    assert not S.stalled(16, 13, 500), "three free slots is not a stall"
    assert not S.stalled(16, 2, 0), "free slots with nothing queued is not a stall"
    assert not S.stalled(None, 0, 9), "no slot count, no judgement"


def test_a_stall_is_recorded_with_what_the_database_and_each_slot_were_doing(tmp_path, monkeypatch):
    from graph_scale_dynamics.scheduling import memory_hold
    monkeypatch.setattr(memory_hold, "read", lambda conn: None)
    conn = Conn(waiting=2000, busy=BUSY)
    row = S.observe(Repo(conn), tmp_path, limit=16, in_flight=3, at="2026-12-19T20:43:09+01:00")
    assert row["waiting"] == 2000 and row["in_flight"] == 3 and row["scheduler"]["simulation_slots"] == 12
    assert row["busy"][0]["wait"] == "Client:ClientRead" and row["busy"][1]["blocked_by"] == [41] and row["busy"][1]["wait"] == "running"
    assert row["slots"] == [{"slot": 3, "role": "simulation", "worked": False, "tried": None, "at": "t"}]
    assert row["waiting_by_reason"] is None and row["offered"] is None, "a repository without the claim's check is not read"
    assert row["deferred"] == {}
    assert S.kept(tmp_path) == [json.loads(json.dumps(row))]
    quiet = Conn(waiting=2000, busy=BUSY)
    assert S.observe(Repo(quiet), tmp_path, limit=16, in_flight=14, at="x") is None
    assert not any("pg_stat_activity" in sql for sql in quiet.asked), "nothing is asked of the database's activity when no slot stands free"


def test_the_record_keeps_its_newest_lines_and_a_summary_names_who_held_a_transaction(tmp_path, monkeypatch):
    monkeypatch.setattr(S, "KEPT_LINES", 5)
    path = S.path_of(tmp_path)
    for number in range(12):
        S.record(path, {"at": str(number), "busy": S.activity(Conn(0, BUSY)), "scheduler": {"paused": number == 11}, "hold": None})
    kept = S.kept(tmp_path)
    assert [row["at"] for row in kept][-1] == "11" and len(kept) <= 11
    found = S.summary(kept)
    assert found["moments"] == len(kept) and found["paused"] == 1 and found["under_a_memory_hold"] == 0
    assert found["in_a_transaction_5_s_or_more"][0]["what"].startswith("gsd-controller: UPDATE jobs SET priority")
    assert found["in_a_transaction_5_s_or_more"][0]["longest_s"] == 48.2
    assert found["waiting_on_another"] == [{"what": "gsd-executor (running)", "moments": len(kept)}]


def test_the_fleet_reader_counts_free_slots_from_runs_and_analyses_together():
    from tools import fleet_reading as F
    occupancy = [{"utc": f"2026-12-19T19:4{minute}:{second:02d}Z", "active_simulations": sims, "active_analyses": analyses,
                  "cpu_percent": cpu}
                 for minute, second, sims, analyses, cpu in ((0, 0, 10, 6, 51), (0, 4, 3, 13, 51), (0, 8, 2, 1, 9),
                                                             (0, 28, 1, 0, 6), (0, 40, 16, 0, 51), (0, 50, 16, 0, 51))]
    runs = [{"job_id": "j1", "created_utc": "2026-12-19T19:39:00Z", "started_utc": "2026-12-19T19:40:45Z"}]
    found = F.idle_stretches(occupancy, runs)
    assert found["peak"] == 16 and len(found["stretches"]) == 1, "analyses filling the slots are no stall"
    one = found["stretches"][0]
    assert (one["seconds"], one["fewest_in_flight"], one["lowest_cpu_percent"], one["seeds_waiting"]) == (32, 1, 6, 1)


def test_a_stall_s_summary_counts_why_seeds_waited_and_what_idle_slots_last_tried():
    rows = [{"at": "t0", "slots": [{"slot": 1, "worked": False}]},
            {"at": "t1", "waiting_by_reason": {"smaller_size_open": {"count": 40, "by_n": {"65536": 40}},
                                               "claimable": {"count": 3, "by_n": {"65536": 3}}},
             "offered": {"mode": None, "campaigns": []},
             "slots": [{"slot": 1, "worked": False, "tried": {"what": "nothing: no offer gave a seed (4 offers, 2 campaigns)"}},
                       {"slot": 2, "worked": True, "tried": {"what": "a seed"}}]},
            {"at": "t2", "waiting_by_reason": {"smaller_size_open": {"count": 12, "by_n": {"65536": 12}}},
             "offered": {"unread": "OperationalError: gone"},
             "slots": [{"slot": 1, "worked": False, "tried": {"what": "nothing: the scratch is short (0.0 GiB free)"}}]}]
    found = S.summary(rows)
    assert found["waiting_by_reason"] == [{"reason": "smaller_size_open", "moments": 2, "most": 40},
                                          {"reason": "claimable", "moments": 1, "most": 3}]
    assert found["moments_without_reasons"] == 1, "a moment of 1109 has no reasons and is counted apart"
    assert {one["what"]: one["slot_moments"] for one in found["what_idle_slots_last_tried"]} == {
        "unrecorded": 1, "nothing: no offer gave a seed (4 offers, 2 campaigns)": 1,
        "nothing: the scratch is short (0.0 GiB free)": 1}, "only slots that took nothing, a working slot left out"
    assert found["fleet_modes"] == {"none": 1}, "an unread offer is not a mode"


def test_a_slot_s_heartbeat_says_what_it_last_tried_and_why_it_took_nothing(monkeypatch, tmp_path):
    from graph_scale_dynamics.services.executor import main as executor

    class Log:
        def write(self, *a, **k):
            return None

    blobs = type("Blobs", (), {"volatile_root": tmp_path})()
    monkeypatch.setattr(executor, "scratch_room", lambda path, kind: (False, "the RAM scratch has 0.0 GiB free"))
    detail: dict = {}
    assert executor._run_simulation_once(object(), blobs, Log(), "executor-1", detail) is False
    assert detail["tried"]["what"] == "nothing: the scratch is short (the RAM scratch has 0.0 GiB free)" and detail["tried"]["at"]

    def nothing(repo, owner, why=None):
        why["claim"] = "nothing: no offer gave a seed (3 offers, 1 campaigns)"
        return None

    monkeypatch.setattr(executor, "scratch_room", lambda path, kind: (True, None))
    monkeypatch.setattr(executor.worker, "claim_simulation_for_owner", nothing)
    assert executor._run_simulation_once(object(), blobs, Log(), "executor-1", detail) is False
    assert detail["tried"]["what"] == "nothing: no offer gave a seed (3 offers, 1 campaigns)"
    assert executor._run_simulation_once(object(), blobs, Log(), "executor-1") is False, "no detail, nothing kept"


def test_the_fleet_reader_says_why_the_seeds_waited_and_what_the_idle_slots_tried():
    from tools import fleet_reading as F
    found = {"stretches": [], "peak": 16, "stood_seconds": 0, "span_hours": 1.0, "slot_share_free": 0.0}
    rows = [{"at": "t1", "waiting_by_reason": {"claimable": {"count": 1690, "by_n": {"65536": 1690}}},
             "offered": {"mode": None, "campaigns": []},
             "slots": [{"slot": 4, "worked": False, "tried": {"what": "nothing: no offer gave a seed (5 offers, 2 campaigns)"}}]}]
    text = "\n".join(F._render_idle(found, S.summary(rows)))
    assert "claimable in 1 moments, at most 1,690" in text
    assert "an idle slot last tried, 1 slot-moments: nothing: no offer gave a seed (5 offers, 2 campaigns)" in text
    old = "\n".join(F._render_idle(found, S.summary([{"at": "t0", "slots": []}])))
    assert "recorded before 1112 and carry no reasons" in old
