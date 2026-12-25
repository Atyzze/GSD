from __future__ import annotations

from datetime import datetime, timedelta, timezone

STAMP = "%Y-%m-%dT%H:%M:%SZ"


class MovedClock:
    def __init__(self, monkeypatch):
        from graph_scale_dynamics.db import held_work, lane_yield, repo_jobs, repo_shared
        from graph_scale_dynamics.scheduling import pressed
        from graph_scale_dynamics.services.worker import main as worker
        self.at = datetime.now(timezone.utc).replace(microsecond=0)
        clock = self

        class Moved(datetime):
            @classmethod
            def now(cls, tz=None):
                return clock.at if tz is not None else clock.at.replace(tzinfo=None)

        for module in (held_work, repo_jobs, pressed, worker):
            monkeypatch.setattr(module, "utc_now", self.stamp)
        monkeypatch.setattr(pressed, "datetime", Moved)
        deadline = lambda seconds: None if seconds is None or int(seconds) <= 0 else (clock.at + timedelta(seconds=int(seconds))).strftime(STAMP)
        monkeypatch.setattr(repo_shared, "release_deadline", deadline)
        monkeypatch.setattr(held_work, "release_deadline", deadline)
        self.rest = lane_yield.MODE_YIELD_REST_SECONDS

    def stamp(self) -> str:
        return self.at.strftime(STAMP)

    def on(self, seconds: float) -> None:
        self.at += timedelta(seconds=seconds)


class Fleet:
    def __init__(self, repo, clock: MovedClock, workers: int, monkeypatch):
        from graph_scale_dynamics.operations import push_ladder
        monkeypatch.setattr(push_ladder, "workers", lambda _repo: workers)
        self.repo, self.clock, self.slots, self.since = repo, clock, dict.fromkeys(range(workers)), {}
        self.gave: list[dict] = []

    def _let_go(self, slot: int, reason: str) -> None:
        from graph_scale_dynamics.db.lane_yield import release_defer_seconds
        from graph_scale_dynamics.operations.campaign_control import pause_attempt_class
        job, attempt, since = self.slots[slot]
        self.repo.close_attempt(attempt, -9, 0, (self.clock.at - since).total_seconds(), f"preempted: {reason}", {}, error_class=pause_attempt_class(reason))
        assert self.repo.release_job(job["job_id"], job["lease_owner"], int(job["lease_generation"]), defer_seconds=release_defer_seconds(reason))
        self.slots[slot] = None

    def turn(self) -> list[dict]:
        from graph_scale_dynamics.db.lane_yield import mode_yield_reason
        moved = []
        for slot, held in self.slots.items():
            reason = None if held is None else mode_yield_reason(self.repo, held[0])
            if reason is not None:
                self._let_go(slot, reason)
                moved.append({"slot": slot, "gave": held[0]["job_id"], "reason": reason})
        for slot, held in self.slots.items():
            if held is None:
                self._take(slot)
        for one in moved:
            one["took"] = self.at(one["slot"])
        self.gave += moved
        return moved

    def _take(self, slot: int) -> None:
        from graph_scale_dynamics.services.worker import main as worker
        job = worker.claim_simulation_for_owner(self.repo, f"executor-{slot}")
        if job is not None:
            attempt = f"{job['job_id']}-{job['lease_generation']}"
            self.repo.record_attempt(attempt, job["job_id"], job["attempt_number"], f"executor-{slot}")
            self.slots[slot] = (job, attempt, self.clock.at)

    def ends(self, job_id: str) -> None:
        slot, (job, attempt, since) = next((slot, held) for slot, held in self.slots.items() if held is not None and held[0]["job_id"] == job_id)
        self.repo.close_attempt(attempt, 0, 0, (self.clock.at - since).total_seconds(), None, {})
        assert self.repo.finish_job(job["job_id"], job["lease_owner"], int(job["lease_generation"]), "done")
        self.slots[slot] = None

    def at(self, slot: int) -> str | None:
        return None if self.slots[slot] is None else self.slots[slot][0]["job_id"]

    def runs(self) -> list[str]:
        return [held[0]["job_id"] for held in self.slots.values() if held is not None]

    def settles(self, *, within: int = 4) -> list[dict]:
        moved = []
        for _ in range(within):
            now = self.turn()
            moved += now
            if not now:
                return moved
        raise AssertionError(f"runs still give their slots to each other after {within} looks: {moved}")


__all__ = ["Fleet", "MovedClock"]
