from __future__ import annotations

CONTRACT = "gsd-told-ends-1"
KEY = "runs_end_as_told"
CHECKED_ONE_IN = 10
RULE = ("where a design asks, a run at zero temperature may end sooner than its start's smaller sizes ran: once it is twice as long as they took to stop changing, "
        "its own looks at its graph over the last fourfold of its length agree, and its certificate passes. It is asked only while the folder's own count, over at least a "
        "thousand runs that went on, holds no run that would have ended wrongly; one in ten goes on all the same and is counted. Otherwise a run goes on as it did")


def armed(spec: dict | None) -> bool:
    return ((spec or {}).get("limits") or {}).get(KEY) is True


def problems(limits: dict) -> list[str]:
    return [] if limits.get(KEY) is None or isinstance(limits[KEY], bool) else [f"limits.{KEY} is true or false"]


def of_policy(spec: dict | None) -> dict:
    return {KEY: True} if armed(spec) else {}


def checked(job_id: str) -> bool:
    import hashlib
    return int(hashlib.sha256(str(job_id).encode("utf-8")).hexdigest()[:8], 16) % CHECKED_ONE_IN == 0


def told_for(repo, job: dict) -> float | None:
    from graph_scale_dynamics.operations import told_ahead
    from graph_scale_dynamics.research import run_forecast
    execution = (job.get("spec") or {}).get("execution") or {}
    if not (execution.get("one_shot") or {}).get(KEY) or checked(str(job["job_id"])):
        return None
    if not told_ahead.trusted(told_ahead.kept(repo), int(job["n"])):
        return None
    law, start = str(job["candidate_id"]), str(job["start"])
    ended = told_ahead.ended_of_laws(repo, {law}).get((law, start)) or []
    return run_forecast.end_told(run_forecast.tell(ended, int(job["n"]), {}), (job.get("spec") or {}).get("candidate_spec"))


class Watched:
    def __init__(self, run, floor_now, told, start: str, n: int, sweeps: int, before: list[dict], starts: dict | None = None):
        self.run, self.floor_now, self.told, self.start, self.n, self.sweeps = run, floor_now, told, str(start), int(n), int(sweeps)
        self.before, self.starts, self.now = before, starts, None

    def simulate(self, *args, **kwargs):
        from graph_scale_dynamics.observability import course
        chunk = self.run(*args, **kwargs)
        if not chunk.get("stopped"):
            self.now = course.point(chunk.get("sampling_checkpoint"), self.n, starts=self.starts, before=self.last())
        return chunk

    def last(self) -> dict | None:
        return self.now or (self.before[-1] if self.before else None)

    def looks(self) -> list[dict]:
        from graph_scale_dynamics.observability import course
        points = [point for point in self.before if self.now is None or int(point["sweeps"]) < int(self.now["sweeps"])] + ([self.now] if self.now else [])
        return course.looks_of_chain({"course": {"points": points}}, self.start)

    def answer(self) -> dict:
        from graph_scale_dynamics.research import run_forecast
        asked, looks = (self.floor_now() if self.floor_now else None) or {}, self.looks()
        if run_forecast.may_end(looks, self.told(), self.n):
            return {"floor": None, "waiting": 0}
        long = max(1, int(asked.get("floor") or 1))
        done = bool(looks) and not int(asked.get("waiting") or 0) and int(looks[-1]["sweeps"]) >= long * self.sweeps
        return {"floor": long if done else None, "waiting": 0 if done else 1}


__all__ = ["CHECKED_ONE_IN", "CONTRACT", "KEY", "RULE", "Watched", "armed", "checked", "of_policy", "problems", "told_for"]
