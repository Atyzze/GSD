from __future__ import annotations

import gzip
import io
import json
import math

from graph_scale_dynamics.domain import chain_list as CL
from graph_scale_dynamics.domain.names import PROBES
from graph_scale_dynamics.scheduling import fleet_engine

TABLES_CONTRACT = "gsd-study-tables-1"
START_ENDS = "start_ends"
RUNG_MEANS = ("mean_degree", "connected_fraction", "two_core_fraction", "clustering", "half_volume_radius",
              "effective_samples")
PAGE = 2000


def _finite(value):
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value


def _mean(summary: dict, key: str):
    node = summary.get(key)
    return _finite(node.get("mean")) if isinstance(node, dict) else None


def _se(summary: dict, key: str):
    node = summary.get(key)
    return _finite(node.get("se")) if isinstance(node, dict) else None


def rung_row(campaign_id: str, candidate_id: str, n: int, version: str, summary: dict) -> dict:
    row = {"campaign_id": campaign_id, "candidate_id": candidate_id, "n": int(n), "analysis_version": version,
           "seeds": summary.get("seeds")}
    for probe in PROBES:
        node = summary.get(probe) if isinstance(summary.get(probe), dict) else {}
        row[probe] = _finite(node.get("mean"))
        row[f"{probe}_se"] = _finite(node.get("se"))
        row[f"{probe}_valid_fraction"] = _finite(summary.get(f"{probe}_valid_fraction"))
    row["small_world_fraction"] = _finite(summary.get("small_world_fraction"))
    for key in RUNG_MEANS:
        row[key] = _mean(summary, key)
        row[f"{key}_se"] = _se(summary, key)
    row["log_diameter_flags"] = summary.get("log_diameter_flags")
    row["exponential_growth_flags"] = summary.get("exponential_growth_flags")
    row["probe_refusals"] = summary.get("probe_refusals")
    if isinstance(summary.get("refused_rung"), dict):
        row["refused"] = summary["refused_rung"]
    from graph_scale_dynamics.observability import rung_starts
    per_start = rung_starts.per_start_of(summary)
    if per_start:
        row["per_start"] = per_start
    ends = rung_starts.start_ends_of(summary)
    if ends:
        row[START_ENDS] = ends
    from graph_scale_dynamics.observability import rung_run
    run = rung_run.of_summary(summary)
    if run:
        row[rung_run.KEY] = run
    from graph_scale_dynamics.observability import seed_spread
    spread = seed_spread.of_summary(summary)
    if spread:
        row["spread"] = spread
    refused = rung_starts.refused_of(summary)
    if refused:
        row["refused_starts"] = refused
    return row


def _rung_pages(repo, campaign_id: str, version: str):
    after = ("", -1)
    while True:
        rows = repo.conn.execute(
            "SELECT candidate_id,n,summary_json FROM rung_summaries WHERE campaign_id=? AND analysis_version=? "
            "AND (candidate_id>? OR (candidate_id=? AND n>?)) ORDER BY candidate_id,n LIMIT ?",
            (campaign_id, version, after[0], after[0], after[1], PAGE)).fetchall()
        if not rows:
            return
        for row in rows:
            yield str(row["candidate_id"]), int(row["n"]), row["summary_json"]
        after = (str(rows[-1]["candidate_id"]), int(rows[-1]["n"]))


def rung_rows(repo, campaign_ids, points: dict | None = None):
    for cid in campaign_ids:
        cid = str(cid)
        version = repo.campaign_analysis_contract(cid)
        for law, n, summary_json in _rung_pages(repo, cid, version):
            try:
                summary = json.loads(summary_json)
            except (TypeError, ValueError):
                continue
            row = rung_row(cid, law, n, version, summary)
            if points is not None:
                point = points.setdefault((cid, law), {"rungs": []})
                point["rungs"].append(n)
                for probe in PROBES:
                    if row[probe] is not None:
                        point[probe], point[f"{probe}_n"] = round(float(row[probe]), 5), n
                point["small_world_fraction_top"] = row["small_world_fraction"]
            yield row


def law_rung_rows(repo, campaign_id: str, law: str) -> list[dict]:
    cid = str(campaign_id)
    version = repo.campaign_analysis_contract(cid)
    out = []
    for row in repo.conn.execute("SELECT n,summary_json FROM rung_summaries WHERE campaign_id=? AND candidate_id=? AND "
                                 "analysis_version=? ORDER BY n", (cid, str(law), version)).fetchall():
        summary = _parsed(row["summary_json"])
        if summary:
            out.append(rung_row(cid, str(law), int(row["n"]), version, summary))
    return out


def _parsed(text) -> dict:
    try:
        found = json.loads(text) if text else {}
    except (TypeError, ValueError):
        return {}
    return found if isinstance(found, dict) else {}


def law_regime(regime, spec_json) -> str | None:
    if regime:
        return str(regime)
    spec = _parsed(spec_json)
    if not spec:
        return None
    from graph_scale_dynamics.dsl.dsl import dynamics_regime
    return dynamics_regime(spec)


def law_score_of(board: dict, law: str, top_n) -> dict | None:
    from graph_scale_dynamics.observability import law_score, score_board
    if top_n is None or int(top_n) < law_score.LADDER[0]:
        return law_score.zero(top_n)
    return score_board.of(board, law, top_n)


def law_rows(repo, campaign_ids, points: dict):
    from graph_scale_dynamics.observability import score_board
    from graph_scale_dynamics.operations import law_code
    for cid in campaign_ids:
        cid = str(cid)
        after = ""
        board = score_board.board(repo, cid)
        study, graphs = law_code.study_of(repo, cid), law_code.graphs(repo, cid)
        while True:
            rows = repo.conn.execute(
                "SELECT c.candidate_id,c.candidate_number,c.state,c.state_reason,d.rule,d.action,d.at_n,d.next_n,"
                "d.priority,d.reason,s.regime,s.spec_json "
                "FROM campaign_candidates c LEFT JOIN engine_decisions_latest d "
                "ON d.campaign_id=c.campaign_id AND d.candidate_id=c.candidate_id "
                "LEFT JOIN candidate_specs s ON s.candidate_id=c.candidate_id "
                "WHERE c.campaign_id=? AND c.candidate_id>? ORDER BY c.candidate_id LIMIT ?",
                (cid, after, PAGE)).fetchall()
            if not rows:
                break
            for row in rows:
                law = str(row["candidate_id"])
                point = points.get((cid, law)) or {"rungs": []}
                yield {"campaign_id": cid, "candidate_id": law, "candidate_number": row["candidate_number"],
                       "code": law_code.code(study, cid, graphs.get(law), law), "graph": graphs.get(law),
                       "state": row["state"], "state_reason": row["state_reason"],
                       "decision": {"rule": row["rule"], "action": row["action"], "at_n": row["at_n"],
                                    "next_n": row["next_n"], "priority": row["priority"], "reason": row["reason"]},
                       "regime": law_regime(row["regime"], row["spec_json"]),
                       "rungs": point["rungs"], "top_n": max(point["rungs"]) if point["rungs"] else None,
                       **{key: point.get(key) for probe in PROBES for key in (probe, f"{probe}_n")},
                       "small_world_fraction_top": point.get("small_world_fraction_top"),
                       "spec": _parsed(row["spec_json"]) or None,
                       "law_score": law_score_of(board, law, max(point["rungs"]) if point["rungs"] else None)}
            after = str(rows[-1]["candidate_id"])


def draw_rows(repo, campaign_ids):
    from graph_scale_dynamics.research.strata import stratum_of
    for cid in campaign_ids:
        cid, last = str(cid), (-1, -1)
        while True:
            rows = repo.conn.execute(
                "SELECT stream_index,draw_index,outcome,candidate_id,law_json FROM proposal_draws WHERE campaign_id=? "
                "AND (stream_index>? OR (stream_index=? AND draw_index>?)) ORDER BY stream_index,draw_index LIMIT ?",
                (cid, last[0], last[0], last[1], PAGE)).fetchall()
            if not rows:
                break
            for row in rows:
                try:
                    law = json.loads(row["law_json"] or "null")
                except ValueError:
                    law = None
                yield {"campaign_id": cid, "stream_index": int(row["stream_index"]),
                       "draw_index": int(row["draw_index"]), "outcome": str(row["outcome"]),
                       "candidate_id": row["candidate_id"],
                       "stratum": stratum_of(law) if isinstance(law, dict) else None}
            last = (int(rows[-1]["stream_index"]), int(rows[-1]["draw_index"]))


DECISION_COLUMNS = ("candidate_id", "decision_id", "at_n", "next_n", "action", "rule", "reason", "priority",
                    "queue_order", "jobs_created", "rows_changed", "released_hold", "jobs_seen", "engine",
                    "created_utc", "facts_json", "inputs_json", "context_json")


def decision_rows(repo, campaign_ids):
    for cid in campaign_ids:
        cid, after = str(cid), ""
        while True:
            rows = repo.conn.execute(
                f"SELECT {','.join(DECISION_COLUMNS)} FROM engine_decisions WHERE campaign_id=? AND decision_id>? "
                "ORDER BY decision_id LIMIT ?", (cid, after, PAGE)).fetchall()
            if not rows:
                break
            for row in rows:
                yield {"campaign_id": cid, **{key: row[key] for key in DECISION_COLUMNS}}
            after = str(rows[-1]["decision_id"])


REGISTER = "class_register.json"
REGISTER_SOURCE = ("the folder's class register (`operations/names.py`, the flag `kept_names`): each class's eight "
                   "words and the number it was first given, so a reading of this bundle numbers its classes as "
                   "the folder did")


CHAIN_FIELDS = ("campaign_id", "candidate_id", "job_id", "n", "seed", "replicate", "sweeps_multiplier", "audit",
                "chain", "init", "ran", "ended_at_cap", "termination", "final_edges", "final_mean_degree",
                "peak_edges", "peak_mean_degree", "max_degree", "moves", "accepted_moves", "work_units",
                "work_parts", "seconds", "seed_peak_memory_bytes", "evidence", "recorded_utc", "seed_ended",
                "certified", "refused", "certified_under", "along", "held_back", "held_by", "refused_alone", "course",
                "floor", "under_its_floor", "floor_asked", "floor_waited", "accepted_by_kind", "start_counts",
                "largest_piece", "artifact", "probes", "census", "engine", "random_source", "quiet_from_sweep")
RUN_REPORT = "run_report"
SEED_PROBES = (("d_s", "d_s"), ("d_V", "d_V_window"), ("d_B", "d_B"), ("d_w", "d_w"))
CENSUS_DROPPED = ("limits", "n", "seconds")
BELOW_DROPPED = {"cliques": ("work",), "largest_component": ()}
GAP_DROPPED = ("seconds",)


def course_of_chain(compact: dict, chain: str | None) -> list | None:
    from graph_scale_dynamics.observability import course
    return course.of_chain(compact, chain)


def start_counts_of_chain(compact: dict, chain: str | None) -> dict | None:
    from graph_scale_dynamics.observability import course
    return course.start_of_chain(compact, chain)


def largest_piece_of_chain(compact: dict, chain: str | None) -> dict | None:
    from graph_scale_dynamics.observability import course
    return course.largest_piece_of_chain(compact, chain)


def probe_values(block: dict | None) -> dict | None:
    if not isinstance(block, dict):
        return None
    out = {}
    for name, before in SEED_PROBES:
        found = block.get(name) if isinstance(block.get(name), dict) else {}
        value = found.get("value") if found.get("value") is not None else found.get(before)
        out[name] = {key: held for key, held in (("value", value), ("se", found.get("se")), ("refusal", found.get("refusal")))
                     if held is not None}
    flag = block.get("small_world")
    out["reach"] = block.get("half_volume_radius")
    out["small_world"] = flag.get("flag") if isinstance(flag, dict) else flag if isinstance(flag, bool) else None
    return out


def seed_probes_of(measured: dict | None, chain: str | None) -> dict | None:
    if not isinstance(measured, dict) or chain is None:
        return None
    block = measured.get("empty") if str(chain) == CL.FROM_EMPTY else (measured.get("chains") or {}).get(str(chain))
    found = probe_values(block)
    return None if found is None else dict(found, analysis_version=measured.get("version"))


def census_of_chain(measured: dict | None, chain: str | None) -> dict | None:
    found = ((measured or {}).get("census") or {}).get(str(chain)) if chain is not None else None
    if not isinstance(found, dict):
        return None
    out = {key: value for key, value in found.items() if key not in CENSUS_DROPPED}
    for key, dropped in BELOW_DROPPED.items():
        if isinstance(out.get(key), dict):
            out[key] = {inner: value for inner, value in out[key].items() if inner not in dropped}
    piece = out.get("largest_component")
    if isinstance(piece, dict) and isinstance(piece.get("spectral_gap"), dict):
        piece["spectral_gap"] = {key: value for key, value in piece["spectral_gap"].items() if key not in GAP_DROPPED}
    return out


def _probe_fields(path: str) -> str:
    return ("jsonb_build_object(" + ", ".join(f"'{name}', {path} -> '{name}'" for name, _before in SEED_PROBES)
            + f", 'half_volume_radius', {path} -> 'half_volume_radius', 'small_world', {path} -> 'small_world')")


SEED_VALUES_SQL = ("SELECT DISTINCT ON (m.input_artifact) m.input_artifact, m.analysis_version, mj.j -> 'census' AS census, "
                   f"{_probe_fields('mj.j')} AS empty, "
                   f"(SELECT jsonb_object_agg(c.key, {_probe_fields('c.value')}) "
                   "FROM jsonb_each(COALESCE(mj.j -> 'chain_probes', '{{}}'::jsonb)) c) AS chains "
                   "FROM measurements m, LATERAL (SELECT m.metrics_json::jsonb AS j) mj "
                   "WHERE m.input_artifact IN ({marks}) ORDER BY m.input_artifact, m.created_utc DESC")


def _json(value):
    return json.loads(value) if isinstance(value, str) else value


def seed_values(repo, artifacts) -> dict[str, dict]:
    wanted = sorted({str(artifact) for artifact in artifacts if artifact})
    if not wanted:
        return {}
    rows = repo.conn.execute(SEED_VALUES_SQL.format(marks=",".join("?" for _ in wanted)), tuple(wanted)).fetchall()
    return {str(row["input_artifact"]): {"version": row["analysis_version"], "census": _json(row["census"]) or {},
                                         "empty": _json(row["empty"]), "chains": _json(row["chains"]) or {}}
            for row in rows}


def accepted_by_kind(chain: dict) -> dict | None:
    found = (chain.get("acceptance") or {}).get("accepted")
    if chain.get("skipped") or not isinstance(found, dict):
        return None
    return {str(kind): int(count) for kind, count in sorted(found.items())}


def along_of_chain(compact: dict, chain: str | None) -> list | None:
    points = ((compact.get("along") or {}).get(str(chain)) or []) if chain is not None else []
    return [dict(point) for point in points if isinstance(point, dict)] or None


def seed_verdict(compact: dict) -> dict:
    from graph_scale_dynamics.scaleflow import certified
    terminal = compact.get("rung_terminal")
    if not isinstance(terminal, dict):
        return {"seed_ended": None, "certified": None, "refused": None, "certified_under": None}
    found = certified.seed({"health": {"rung_terminal": terminal}})
    return {"seed_ended": terminal.get("reason"), "certified": bool(found["certified"]),
            "refused": found.get("refused"), "certified_under": certified.CONTRACT}


def floor_of(terminal: dict | None) -> dict:
    read = (terminal or {}).get("floor_read") if isinstance((terminal or {}).get("floor_read"), dict) else None
    floor = (terminal or {}).get("floor")
    return {"floor": int(floor) if isinstance(floor, (int, float)) else None,
            "under_its_floor": (terminal or {}).get("under_its_floor") if "floor" in (terminal or {}) else None,
            "floor_asked": None if read is None else int(read.get("asked") or 0),
            "floor_waited": None if read is None else int(read.get("waited") or 0)}


def chain_verdict(compact: dict, chain: str | None) -> dict:
    from graph_scale_dynamics.scaleflow import certified
    terminal = compact.get("rung_terminal")
    if not isinstance(terminal, dict) or chain is None:
        return {"held_back": None, "held_by": None}
    if certified.seed({"health": {"rung_terminal": terminal}})["certified"]:
        return {"held_back": False, "held_by": None}
    failures = certified.failures_of(terminal)
    if not failures or not all("chains" in f for f in failures):
        return {"held_back": None, "held_by": None}
    named = sorted({f["code"] for f in failures if str(chain) in f["chains"]})
    return {"held_back": bool(named), "held_by": named or None}


def start_refused(compact: dict, chain: str | None) -> str | None:
    from graph_scale_dynamics.scaleflow import certified
    terminal = compact.get("rung_terminal")
    if not isinstance(terminal, dict) or chain is None:
        return None
    if str(chain) in (terminal.get("cut_alone") or []):
        return certified.BUDGET
    if certified.seed({"health": {"rung_terminal": terminal}})["certified"]:
        return None
    failures = certified.failures_of(terminal)
    if not failures or not all("chains" in f for f in failures):
        return certified.refusal_of(terminal)
    own = certified.failing(failures, chain)
    return certified.refusal_of(dict(terminal, failures=own)) if own else None


def _degree(edges, n):
    return round(2.0 * float(edges) / float(n), 4) if isinstance(edges, (int, float)) and n else None


def _termination(value):
    return value.get("reason") if isinstance(value, dict) else value


def work_weights_of(repo, campaign_id: str) -> dict | None:
    from graph_scale_dynamics.scheduling.limits import work_unit
    campaign = repo.campaign(str(campaign_id))
    try:
        return dict(work_unit((campaign or {}).get("spec") or {})["weights"])
    except (KeyError, TypeError, ValueError):
        return None


def chain_work(chain: dict, weights: dict | None) -> dict:
    from graph_scale_dynamics.scaleflow.one_shot import WORK_PARTS, units_of
    parts = (chain.get("accounting") or {}).get("parts")
    if chain.get("skipped") or not isinstance(parts, dict):
        return {"moves": None, "accepted_moves": None, "work_units": None, "work_parts": None}
    counted = {name: int(parts.get(name) or 0) for name in WORK_PARTS}
    accepted = chain.get("accepted_moves")
    return {"moves": counted["moves"], "accepted_moves": int(accepted) if isinstance(accepted, int) else None,
            "work_units": units_of(counted, weights) if weights else None, "work_parts": counted}


def summed_seconds(raw) -> dict:
    from graph_scale_dynamics.observability.chain_mixing import seed_seconds
    try:
        found = json.loads(raw) if isinstance(raw, str) else raw
    except ValueError:
        return {}
    if not isinstance(found, dict):
        return {}
    return {str(name): float(value) for name, value in seed_seconds({"chain_seconds": found}).items()
            if isinstance(value, (int, float)) and not isinstance(value, bool)}


OWN_SECONDS = "own_seconds"


def evidence_rows(compact: dict, n: int, weights: dict | None) -> list[dict]:
    verdict = dict(seed_verdict(compact), **floor_of(compact.get("rung_terminal")))
    found, quiet = [], (compact.get("rung_terminal") or {}).get("quiet") or {}
    for chain in compact.get("chains") or []:
        final = chain.get("final") if isinstance(chain.get("final"), dict) else {}
        found.append({**verdict, **chain_verdict(compact, chain.get("start")),
                      "refused_alone": start_refused(compact, chain.get("start")),
                      "along": along_of_chain(compact, chain.get("start")),
                      "course": course_of_chain(compact, chain.get("start")),
                      "accepted_by_kind": accepted_by_kind(chain),
                      "start_counts": start_counts_of_chain(compact, chain.get("start")),
                      "largest_piece": largest_piece_of_chain(compact, chain.get("start")),
                      "chain": chain.get("start"), "init": chain.get("init"),
                      "ran": not chain.get("skipped"), "ended_at_cap": CL.ended_at_cap(chain),
                      "termination": _termination(chain.get("termination")),
                      "final_edges": final.get("edge_count"),
                      "final_mean_degree": _degree(final.get("edge_count"), n),
                      "peak_edges": final.get("peak_edge_count"),
                      "peak_mean_degree": _degree(final.get("peak_edge_count"), n),
                      "max_degree": final.get("max_degree"), **chain_work(chain, weights),
                      "quiet_from_sweep": quiet.get("quiet_from_sweep"), **({RUN_REPORT: quiet["report"]} if quiet.get("report") else {}),
                      OWN_SECONDS: chain.get("seconds") if isinstance(chain.get("seconds"), (int, float)) else None})
    return found


def seconds_of(row: dict, summed: dict):
    if not row.get("ran"):
        return None
    total = summed.get(str(row.get("chain")))
    return round(total, 3) if total is not None else row.get(OWN_SECONDS)


LATEST_MEASUREMENT = "FROM measurements m WHERE m.input_artifact=j.result_artifact ORDER BY m.created_utc DESC LIMIT 1"
SECONDS_SQL = f"(SELECT m.metrics_json::jsonb #>> '{{chain_mixing,chain_seconds}}' {LATEST_MEASUREMENT})"
MEASURED_SQL = f"(SELECT m.analysis_id || '@' || m.created_utc {LATEST_MEASUREMENT})"


def kept_seconds(repo, rows, kept) -> dict[str, object]:
    owed = [str(row["job_id"]) for row in rows
            if row["measured"] is not None and not kept.has_seconds(str(row["job_id"]), str(row["measured"]))]
    if owed:
        read = {str(found["job_id"]): found["chain_seconds"] for found in repo.conn.execute(
            f"SELECT j.job_id, {SECONDS_SQL} AS chain_seconds FROM jobs j WHERE j.job_id IN "
            f"({','.join('?' for _ in owed)})", tuple(owed)).fetchall()}
        for row in rows:
            if str(row["job_id"]) in read:
                kept.keep_seconds(str(row["job_id"]), str(row["measured"]), read[str(row["job_id"])])
    return {str(row["job_id"]): kept.seconds_of(str(row["job_id"]), str(row["measured"]))
            for row in rows if row["measured"] is not None}


def kept_values(repo, rows, kept) -> dict[str, dict | None]:
    from graph_scale_dynamics.operations.dex_kept import VALUES
    owed = [row for row in rows
            if row["measured"] is not None and not kept.has_measured(VALUES, str(row["job_id"]), str(row["measured"]))]
    if owed:
        read = seed_values(repo, [row["artifact"] for row in owed])
        for row in owed:
            kept.keep_measured(VALUES, str(row["job_id"]), str(row["measured"]), read.get(str(row["artifact"])))
    return {str(row["job_id"]): kept.measured_of(VALUES, str(row["job_id"]), str(row["measured"]))
            for row in rows if row["measured"] is not None}


def values_by_job(repo, rows, kept) -> dict[str, dict | None]:
    if kept is not None:
        return kept_values(repo, rows, kept)
    read = seed_values(repo, [row["artifact"] for row in rows])
    return {str(row["job_id"]): read.get(str(row["artifact"])) for row in rows}


def chain_rows(repo, campaign_ids, store, laws=None, kept=None):
    from graph_scale_dynamics.artifact_store.retention import COMPACT_SCHEMAS
    from graph_scale_dynamics.domain.model import INTERRUPTED_ATTEMPT_CLASSES
    interrupted = ",".join(f"'{name}'" for name in INTERRUPTED_ATTEMPT_CLASSES)
    only = sorted(str(law) for law in laws) if laws is not None else None
    if only is not None and not only:
        return
    among = f"AND j.candidate_id IN ({','.join('?' for _ in only)}) " if only else ""
    for cid in campaign_ids:
        cid, after = str(cid), ""
        weights, spans = work_weights_of(repo, cid), fleet_engine.spans(repo.conn)
        while True:
            rows = repo.conn.execute(
                "SELECT j.job_id,j.candidate_id,j.n,j.seed,j.replicate,j.exec_sweeps_multiplier AS multiplier,"
                "j.updated_utc AS done_utc,j.result_artifact AS artifact,"
                "j.exec_sampler_audit AS audit,ar.compact_artifact,"
                "(SELECT COALESCE(a.peak_pss_bytes,a.peak_uss_bytes,a.peak_rss_bytes) FROM attempts a "
                f"WHERE a.job_id=j.job_id AND a.wall_seconds IS NOT NULL AND (a.error_class IS NULL OR a.error_class "
                f"NOT IN ({interrupted})) ORDER BY a.finished_utc DESC LIMIT 1) AS memory,"
                + (f"{SECONDS_SQL} AS chain_seconds " if kept is None else f"{MEASURED_SQL} AS measured ") +
                "FROM jobs j LEFT JOIN artifact_retention ar ON ar.artifact_hash=j.result_artifact "
                "WHERE j.campaign_id=? AND j.kind='simulate' AND j.status='done' AND j.job_id>? " + among +
                "ORDER BY j.job_id LIMIT ?", (cid, after, *(only or ()), PAGE)).fetchall()
            if not rows:
                break
            seconds = None if kept is None else kept_seconds(repo, rows, kept)
            measured = values_by_job(repo, rows, kept)
            for row in rows:
                n = int(row["n"])
                job = {"campaign_id": cid, "candidate_id": str(row["candidate_id"]), "job_id": str(row["job_id"]),
                       "n": n, "seed": row["seed"], "replicate": row["replicate"],
                       "sweeps_multiplier": row["multiplier"], "audit": bool(row["audit"]),
                       "seed_peak_memory_bytes": row["memory"], "recorded_utc": row["done_utc"],
                       "artifact": row["artifact"], **fleet_engine.made_by(spans, row["done_utc"], row["seed"])}
                summed = summed_seconds(dict(row).get("chain_seconds") if seconds is None
                                        else seconds.get(str(row["job_id"])))
                artifact = (f"{row['compact_artifact']}|{json.dumps(weights, sort_keys=True)}"
                            if row["compact_artifact"] else None)
                found = None if kept is None else kept.evidence_of(job["job_id"], artifact)
                why = None
                if found is None and not row["compact_artifact"]:
                    why = "no compact evidence is recorded for this run"
                elif found is None:
                    compact = None
                    try:
                        compact = store.get_json(str(row["compact_artifact"]), verify=True)
                    except (OSError, ValueError) as exc:
                        why = f"its compact evidence is not readable: {type(exc).__name__}"
                    if compact is not None and (str(compact.get("schema")) not in COMPACT_SCHEMAS
                                                or int(compact.get("n", -1)) != n):
                        compact, why = None, "its compact evidence is not this run's"
                    if compact is not None:
                        found = evidence_rows(compact, n, weights)
                        if kept is not None:
                            kept.keep_evidence(job["job_id"], artifact, found)
                if found is None:
                    yield {**{key: None for key in CHAIN_FIELDS}, **job, "evidence": why}
                    continue
                values = measured.get(str(row["job_id"]))
                for held in found:
                    yield {**job, **{key: value for key, value in held.items() if key != OWN_SECONDS},
                           "seconds": seconds_of(held, summed), "evidence": "compact",
                           "probes": seed_probes_of(values, held.get("chain")), "census": census_of_chain(values, held.get("chain"))}
            after = str(rows[-1]["job_id"])


def gzip_ndjson(rows) -> tuple[bytes, int]:
    buffer, count = io.BytesIO(), 0
    with gzip.GzipFile(fileobj=buffer, mode="wb", compresslevel=6, mtime=0) as out:
        for row in rows:
            out.write(json.dumps(row, sort_keys=True, separators=(",", ":"), allow_nan=False, default=str)
                      .encode("utf-8") + b"\n")
            count += 1
    return buffer.getvalue(), count


def tables(repo, campaign_ids, blobs=None) -> dict:
    points: dict = {}
    rungs, rung_count = gzip_ndjson(rung_rows(repo, campaign_ids, points))
    laws, law_count = gzip_ndjson(law_rows(repo, campaign_ids, points))
    draws, draw_count = gzip_ndjson(draw_rows(repo, campaign_ids))
    decisions, decision_count = gzip_ndjson(decision_rows(repo, campaign_ids))
    readme = {"contract": TABLES_CONTRACT, "format": "newline-delimited JSON, gzip-compressed, one object per line",
              "tables": {"rungs.ndjson.gz": {"rows": rung_count, "one_row_per": "law and rung",
                                             "source": "rung_summaries, under each campaign's analysis contract; "
                                                       "`refused_starts` each start refused at the rung, with its "
                                                       "seeds certified and why; `start_ends` each start's end beside "
                                                       "`per_start`, from 1102: `at_cap` its seeds that ended at the "
                                                       "mean-degree cap and of how many, `moved` its accepted moves an "
                                                       "edge, `refused` why it was refused"},
                         "laws.ndjson.gz": {"rows": law_count, "one_row_per": "law",
                                            "source": "campaign_candidates, engine_decisions_latest and the rung "
                                                      "rows (the landscape's point: each probe's reading at the "
                                                      "largest rung that has one); regime from candidate_specs "
                                                      "(dsl.dynamics_regime: zero_temperature or equilibrium); the "
                                                      "law's code (`code`, Sn-Cn-Gn: the study, the campaign and its "
                                                      "first graph's number, `graph`; the study and the campaign and "
                                                      "the start of its id where no graph has run); the "
                                                      "law itself (`spec`, as candidate_specs holds it: its terms, "
                                                      "couplings and dynamics, whose fingerprint is its id), so a "
                                                      "study can start from the bundle's laws; and the folder's own "
                                                      "score of it (`law_score`, the score board the controller keeps "
                                                      "under the score in force, its seeds counted only where their "
                                                      "chain stopped changing; null where the board has not reached "
                                                      "the law yet)"},
                         "draws.ndjson.gz": {"rows": draw_count, "one_row_per": "draw",
                                             "source": "proposal_draws, each law's stratum read from it "
                                                       "(research/strata.stratum_of): what a stratified study's "
                                                       "rates per draw are reweighted by"},
                         "decisions.ndjson.gz": {"rows": decision_count, "one_row_per": "engine decision",
                                                 "source": "engine_decisions, every row of every campaign, its "
                                                           "facts, inputs and context as the decider stored them "
                                                           "(JSON text): what tools/replay_bundle.py replays "
                                                           "every decision from"}},
              "read_with": {"pandas": "pandas.read_json('rungs.ndjson.gz', lines=True)",
                            "duckdb": "SELECT * FROM read_json_auto('rungs.ndjson.gz')"}}
    found = {"rungs.ndjson.gz": rungs, "laws.ndjson.gz": laws, "draws.ndjson.gz": draws,
             "decisions.ndjson.gz": decisions}
    chain_source = ("every simulation that finished (jobs, kind simulate, status done), one row for each of its chains, "
                    "read from the run's compact evidence in the folder's blob store: the chain's final and peak edge "
                    "count and mean degree (2 x edges / N), its largest degree, whether it ended at the mean degree "
                    "cap and why it ended; its moves, the moves it accepted (each one changes an edge: a chain with "
                    "none changed nothing), its work in the campaign's unit and the six counts the unit weighs "
                    "(`work_parts`), all counted from the chain's first move across its chunks, and its seconds in "
                    "the engine; the seed's peak memory as report 28 reads it (the last finished attempt "
                    "that was not interrupted: PSS, else USS, else RSS); a run whose evidence cannot be read is one "
                    "row with `evidence` saying why; `held_back` whether the seed's last check failed this chain's "
                    "own tests, by code in `held_by` (false on a certified seed, empty where the record names no "
                    "chain in its failures, as a record before 1017 does); `refused_alone` the start's own refusal "
                    "at that check (`BUDGET` where it ended at its room in the seed's budget, the seed's refusal "
                    "where the record names no chain, null where the start passed it); `floor` the multiplier the "
                    "seed's run-length floor held it to, `under_its_floor` whether it ended below it (by its budget "
                    "or frozen, as the floor allows), `floor_asked` how often the run read its floor and "
                    "`floor_waited` how often a smaller size of its law was still running then (null where the "
                    "design arms no floor); from 1107, `accepted_by_kind` its accepted moves as adds, deletes and "
                    "double swaps; `start_counts` the edges of its own start (`edges`), how many of them its end "
                    "graph still holds (`kept`) and the fewest any chunk's end held (`least`, at `least_sweeps`), "
                    "the nodes its lost and its new edges touch and the most at one node, and the start's edges the "
                    "late window lost and gave back, read at each chunk's end to N=65,536 "
                    "(`observability/course.py`); `largest_piece` its share, cycle rank, leaves, largest degree and "
                    "degree histogram at the end; `artifact` the run's own artifact, which a row of the readings "
                    "names as `input_artifact`; `course` every start's from 4,096, each point with its `kept`; from "
                    "1109, from the seed's newest measurement, `probes` its own reading of the start (each probe's "
                    "`value` and `se` where it read, its `refusal` code where it did not, `reach`, `small_world`, "
                    "`analysis_version`) and `census` its end graph's structure census without its settings and "
                    "timings; `start_counts` also the late window's `late_from_move`, `late_added`, `late_removed`")
    if blobs is not None:
        from graph_scale_dynamics.artifact_store.blobstore import BlobStore
        try:
            chains, chain_count = gzip_ndjson(chain_rows(repo, campaign_ids, BlobStore(blobs)))
        except Exception as exc:  # noqa: BLE001
            readme["tables"]["chains.ndjson.gz"] = {"rows": 0, "one_row_per": "seed and chain",
                                                    "source": chain_source,
                                                    "unavailable": f"{type(exc).__name__}: {str(exc)[:300]}"}
        else:
            found["chains.ndjson.gz"] = chains
            readme["tables"]["chains.ndjson.gz"] = {"rows": chain_count, "one_row_per": "seed and chain",
                                                    "source": chain_source}
    for name, (rows_of, one_row_per, source) in row_tables().items():
        try:
            data, count = gzip_ndjson(rows_of(repo, campaign_ids))
        except Exception as exc:  # noqa: BLE001
            readme["tables"][name] = {"rows": 0, "one_row_per": one_row_per, "source": source,
                                      "unavailable": f"{type(exc).__name__}: {str(exc)[:300]}"}
        else:
            found[name] = data
            readme["tables"][name] = {"rows": count, "one_row_per": one_row_per, "source": source}
    from graph_scale_dynamics.operations import names
    try:
        register = names.load(repo)
    except Exception as exc:  # noqa: BLE001
        readme["tables"][REGISTER] = {"rows": 0, "one_row_per": "class", "source": REGISTER_SOURCE,
                                      "unavailable": f"{type(exc).__name__}: {str(exc)[:300]}"}
    else:
        found[REGISTER] = json.dumps(register, indent=1, sort_keys=True).encode("utf-8")
        readme["tables"][REGISTER] = {"rows": len(register.get(names.NUMBERED) or {}), "one_row_per": "class",
                                      "source": REGISTER_SOURCE}
    return dict(found, **{"README.json": json.dumps(readme, indent=1, sort_keys=True).encode("utf-8")})


def _each_campaign(read):
    def rows_of(repo, campaign_ids):
        for campaign in campaign_ids:
            yield from read(repo, campaign=str(campaign))
    return rows_of


def _once(read):
    def rows_of(repo, _campaign_ids):
        yield from read(repo)
    return rows_of


def _law_class(repo):
    from graph_scale_dynamics.operations import rows
    for law, name in rows.law_class(repo).items():
        yield {"law": law, "class": name}


def row_tables() -> dict:
    from graph_scale_dynamics.operations import limit_sweeps, rows
    return {
        "readings.ndjson.gz": (_each_campaign(rows.readings), "seed and start",
                               "the view readings (947): each start's probes of each seed, the chain from empty from "
                               "its measurement's own fields, every other start from its chain_probes; from 1107 "
                               "`input_artifact` the run it was read from, the `artifact` of that run's rows in the "
                               "chains, so a seed run at two lengths is two readings that can be told apart"),
        "rung_readings.ndjson.gz": (_each_campaign(rows.rung_readings), "law, rung and start",
                                    "the view rung_readings (947): each start over a rung's seeds, from rung_summaries"),
        "zones.ndjson.gz": (_once(rows.zones), "zone the study searched",
                            "the view zones (950) over the study's state: its batch, kind, stage, class, role, "
                            "central law, centre and the size it holds to"),
        "zone_edges.ndjson.gz": (_once(rows.zone_edges), "edge of a zone",
                                 "the view zone_edges (950): its parameter, side, bracket, the laws either side and "
                                 "whether it held"),
        "classes.ndjson.gz": (_once(rows.classes), "class",
                              "the view classes (950) over the class reader's block of the newest dex the folder "
                              "wrote (949): the eight settled words, laws, zones, scheme 916 as its projection, the "
                              "outcomes"),
        "law_class.ndjson.gz": (_once(_law_class), "law", "the view law_class (950): each law's class"),
        "runs.ndjson.gz": (_once(rows.runs), "attempt of a simulation, and a simulation not begun",
                           "jobs and attempts (1005): each simulation's campaign, law, size, seed, who asked for it and "
                           "when, and each attempt's start, end, wall and processor seconds and the class of what "
                           "stopped it (a press, the fleet's mode, a pause); the fleet's order, the work it lost to "
                           "preemption and its idle minutes are read from them (observability/fleet_order.py)"),
        "limits.ndjson.gz": (_once(limit_sweeps.table_rows), "law whose limits were swept, or brought by a dex",
                             "auxiliary_attempts, work_kind limits (1138): how far each parameter of the law can go before a start ends otherwise (`reading`, research/limit_sweep.py), when and how long, and "
                             "whether a dex brought it (`carried`)"),
        "outcomes.ndjson.gz": (_once(rows.outcomes), "outcome",
                               "the view outcomes (950): each outcome, its readings, laws and starts"),
    }
