from __future__ import annotations

import json
from contextlib import contextmanager
from dataclasses import dataclass

from graph_scale_dynamics.db.repo_shared import TERMINAL_STATES, release_deadline, runnable_candidate_sql
from graph_scale_dynamics.domain.model import utc_now

RUNAWAY_REQUEUE_SECONDS = 30


@dataclass(frozen=True)
class Queue:
    table: str
    keys: tuple[str, ...]
    fence: str
    reserves: bool = True

    @property
    def held(self) -> str:
        return " AND ".join(f"{column}=?" for column in (*self.keys, "lease_owner", self.fence)) + " AND status='leased'"

    @property
    def let_go(self) -> str:
        return ("lease_owner=NULL,lease_expires_utc=NULL" + (",claim_token=NULL" if self.fence == "claim_token" else "")
                + (",memory_reservation_bytes=0" if self.reserves else ""))


RUNS = Queue("jobs", ("job_id",), "lease_generation")
PROBES = Queue("analysis_queue", ("campaign_id", "input_artifact", "analysis_version"), "claim_token")
REBUILDS = Queue("candidate_evidence_rebuilds", ("campaign_id", "candidate_id", "analysis_version"), "claim_token", False)
ATTEMPTS = {RUNS: "attempts", PROBES: "analysis_attempts"}
CLOSED = ("finished_utc=COALESCE(finished_utc,?),exit_code=COALESCE(exit_code,-15),error=COALESCE(error,?),"
          "error_class=COALESCE(error_class,?),wall_seconds=COALESCE(wall_seconds,"
          "GREATEST(0,EXTRACT(EPOCH FROM (CURRENT_TIMESTAMP-started_utc::timestamptz))))")


class HeldWork:
    @contextmanager
    def _holding(self, queue: Queue, who: tuple, columns: str = "1"):
        with self.transaction():
            yield self.conn.execute(f"SELECT {columns} FROM {queue.table} WHERE {queue.held} FOR UPDATE", who).fetchone()

    def _renew(self, queue: Queue, who: tuple, lease_seconds: float) -> bool:
        return self._write(f"UPDATE {queue.table} SET lease_expires_utc=? WHERE {queue.held}",
                           (release_deadline(lease_seconds), *who))

    def _settle(self, queue: Queue, who: tuple, reservation_bytes: int) -> bool:
        return self._write(f"UPDATE {queue.table} SET memory_reservation_bytes=? WHERE {queue.held}",
                           (max(1, int(reservation_bytes)), *who))

    def _release(self, queue: Queue, who: tuple, defer_seconds: int | None) -> bool:
        runnable = ("EXISTS (SELECT 1 FROM campaigns c JOIN campaign_candidates cc ON "
                    f"cc.campaign_id={queue.table}.campaign_id AND cc.candidate_id={queue.table}.candidate_id "
                    f"WHERE c.campaign_id={queue.table}.campaign_id AND c.status='active' AND "
                    + runnable_candidate_sql("cc.state") + ")")
        return self._write(
            f"UPDATE {queue.table} SET status=CASE WHEN {runnable} THEN 'queued' ELSE 'cancelled' END,{queue.let_go},"
            f"next_attempt_utc=CASE WHEN {runnable} THEN ? ELSE NULL END,attempts=GREATEST(0,attempts-1),updated_utc=? "
            f"WHERE {queue.held}", (*TERMINAL_STATES, *TERMINAL_STATES, release_deadline(defer_seconds), utc_now(), *who))

    def _cancel_work(self, scope: str, values: tuple, *, reason: str, classed: str, over: bool = False, queues: tuple = (RUNS, PROBES, REBUILDS)) -> tuple[int, int]:
        def said(column: str) -> str:
            return f"{column}=?" if over else f"{column}=COALESCE({column},?)"
        own = {RUNS: ("lease_generation=lease_generation+CASE WHEN status='leased' THEN 1 ELSE 0 END", ()),
               PROBES: (f"next_attempt_utc=NULL,{said('error_class')}", (classed,)), REBUILDS: ("next_attempt_utc=NULL", ())}
        ended = {queue: int(self.conn.execute(
            f"UPDATE {queue.table} SET status='cancelled',{queue.let_go},{more},{said('error')},updated_utc=? "
            f"WHERE {scope} AND status IN ('queued','leased')", (*given, reason, utc_now(), *values)).rowcount)
            for queue, (more, given) in own.items() if queue in queues}
        return ended.get(RUNS, 0), ended.get(PROBES, 0) + ended.get(REBUILDS, 0)

    def end_runs_asked_by(self, by: str, *, reason: str) -> tuple[int, int]:
        with self.transaction():
            under_way = len(self.conn.execute("SELECT job_id FROM jobs WHERE requested_by=? AND kind='simulate' AND status='leased' FOR UPDATE", (by,)).fetchall())
            ended, _none = self._cancel_work("requested_by=? AND kind='simulate'", (by,), reason=reason, classed="user_cancelled", queues=(RUNS,))
        return ended - under_way, under_way

    def end_runs(self, jobs, *, reason: str) -> int:
        ids = sorted({str(job) for job in jobs})
        if not ids:
            return 0
        with self.transaction():
            self.conn.execute("SELECT job_id FROM jobs WHERE job_id=ANY(?) FOR UPDATE", (ids,)).fetchall()
            return self._cancel_work("job_id=ANY(?) AND kind='simulate'", (ids,), reason=reason, classed="user_cancelled", queues=(RUNS,))[0]

    def end_runs_at(self, law: str, n: int, *, reason: str) -> tuple[int, int]:
        with self.transaction():
            going = self.conn.execute("SELECT status FROM jobs WHERE candidate_id=? AND n=? AND kind='simulate' AND status IN ('queued','leased') ORDER BY job_id FOR UPDATE",
                                      (str(law), int(n))).fetchall()
            under_way = sum(1 for row in going if str(row["status"]) == "leased")
            ended, _none = self._cancel_work("candidate_id=? AND n=? AND kind='simulate'", (str(law), int(n)), reason=reason, classed="user_cancelled", over=True, queues=(RUNS,))
        return ended - under_way, under_way

    def give_work_back(self, campaign_id: str | None = None, *, reason: str, run_class: str) -> tuple[int, int, int]:
        held = "status='leased'" + ("" if campaign_id is None else " AND campaign_id=?")
        values = () if campaign_id is None else (str(campaign_id),)
        own = {RUNS: ",lease_generation=lease_generation+1,attempts=GREATEST(0,attempts-1)",
               PROBES: ",attempts=GREATEST(0,attempts-1),error_class=NULL", REBUILDS: ""}
        back = []
        with self.transaction():
            for queue, more in own.items():
                keys = ",".join(queue.keys)
                self.conn.execute(f"SELECT 1 FROM {queue.table} WHERE {held} FOR UPDATE", values).fetchall()
                if queue in ATTEMPTS:
                    self.conn.execute(
                        f"UPDATE {ATTEMPTS[queue]} SET {CLOSED} WHERE finished_utc IS NULL AND ({keys}) IN "
                        f"(SELECT {keys} FROM {queue.table} WHERE {held})",
                        (utc_now(), reason, run_class if queue is RUNS else "user_cancelled", *values))
                back.append(int(self.conn.execute(
                    f"UPDATE {queue.table} SET status='queued',{queue.let_go},next_attempt_utc=NULL,error=NULL{more},"
                    f"updated_utc=? WHERE {held}", (utc_now(), *values)).rowcount))
        return tuple(back)

    def _tell(self, topic: str, payload: dict) -> None:
        self.conn.execute("INSERT INTO events(topic,payload_json,created_utc) VALUES(?,?,?)",
                          (topic, json.dumps(payload), utc_now()))

    def _fail(self, queue: Queue, who: tuple, *, error: str, retryable: bool, backoff_seconds: int, topic: str | None,
              payload: dict, error_class: str | None = None) -> dict | None:
        with self._holding(queue, who, "attempts,max_attempts") as row:
            if row is None:
                self.conn.rollback_if_open()
                return None
            attempts, most = int(row["attempts"]), int(row["max_attempts"])
            retry = bool(retryable and attempts < most)
            status = "queued" if retry else "failed"
            again = release_deadline(min(300, max(1, int(backoff_seconds)) * 2 ** max(0, attempts - 1))) if retry else None
            classed = "" if error_class is None else ",error_class=?"
            self.conn.execute(f"UPDATE {queue.table} SET status=?,{queue.let_go},next_attempt_utc=?,error=?{classed},"
                              f"updated_utc=? WHERE {queue.held}",
                              (status, again, error[:4000], *(() if error_class is None else (error_class[:100],)), utc_now(), *who))
            if not retry and topic:
                self._tell(topic, {**payload, "retry": False, "attempts": attempts, "error": error[:4000]})
            return {"status": status, "retry": retry, "attempts": attempts, "max_attempts": most, "next_attempt_utc": again,
                    "error_class": error_class}

    def _stop(self, queue: Queue, who: tuple, *, requeue: bool, error: str, told: dict, also: dict | None = None,
              close=None) -> bool:
        with self._holding(queue, who, "campaign_id,candidate_id") as row:
            if row is None:
                self.conn.rollback_if_open()
                return False
            again = release_deadline(RUNAWAY_REQUEUE_SECONDS) if requeue else None
            also = also or {}
            self.conn.execute(f"UPDATE {queue.table} SET status=?,{queue.let_go},next_attempt_utc=?,error=?,updated_utc=?"
                              + "".join(f",{expression}" for expression in also) + f" WHERE {queue.held}",
                              ("queued" if requeue else "failed", again, error[:4000], utc_now(), *also.values(), *who))
            if close is not None:
                close(utc_now())
            if not requeue:
                self._tell("analysis_ready", {"campaign_id": row["campaign_id"], "candidate_id": row["candidate_id"],
                                              "resource_hard_stop": True, **told})
            return True


__all__ = ["HeldWork", "PROBES", "Queue", "REBUILDS", "RUNAWAY_REQUEUE_SECONDS", "RUNS"]
