from __future__ import annotations

import gzip
import hashlib
import io
import json
import shutil
import subprocess
import tarfile
import threading
import time
from pathlib import Path

from graph_scale_dynamics.domain import clock
from graph_scale_dynamics.domain.model import utc_now

from graph_scale_dynamics.operations import dex_contracts as DC
from graph_scale_dynamics.domain.names import ARCHIVE_ENDINGS

CONTRACT = DC.ZONED
UNPACKED_FLOOR, UNPACKED_TIMES = 64 * 2**20, 100
LAWS_FIRST = DC.LAWS_FIRST
CONTRACTS = DC.DOCUMENTS
NAME, CHAINS, RUNGS, README = "dex.json", "chains.ndjson.gz", "rungs.ndjson.gz", "README.json"
READINGS = "readings.ndjson.gz"
EXECUTIONS = "executions.ndjson.gz"
STUDY, LAWS, FOCUS = "study.json", "tables/laws.ndjson.gz", "focus.json"
BUNDLE_CHAINS, BUNDLE_RUNGS = "tables/chains.ndjson.gz", "tables/rungs.ndjson.gz"
BUNDLE_REGISTER = "tables/class_register.json"
STARTS = "starts.ndjson.gz"
DEX_FILES = (NAME, CHAINS, RUNGS, READINGS, EXECUTIONS, STARTS)
BUNDLE_FILES = (STUDY, LAWS, FOCUS, BUNDLE_CHAINS, BUNDLE_RUNGS, BUNDLE_REGISTER)
SEEDING_FILES = (NAME, STUDY, LAWS, FOCUS)
PREFIX = "dex_"
TOP = 100
FOLDER = "export"
WRITTEN_AS = DC.EACH_START
EVERY_SECONDS = 3600.0
LONG_SEED_SECONDS = 3600.0
WRITING = "dex_writing"
WRITE_FAILED = "dex_write_failed"
WRITING_STALE_SECONDS = 4 * 3600.0
OWN_PARTS = 11
WRITE_STEPS = (("own", "this folder's laws, readings and chains read, and what is read in merged"),
               ("archive", "the archive written and compressed"), ("kept", "the register noted and the old ones pruned"))
NEW_GAP_SECONDS = 600.0
KEPT_HOURLY, KEPT_DAILY, KEPT_MONTHLY = 24, 7, 1
STAMP = clock.NAME_STAMP
LOOK_SECONDS = 60.0
KEPT_ID = 16
HELD_SHOWN = 40
FLAG = "dex_written"
HISTORY_FLAG = "dex_writes"
DEX, BUNDLE, OWN = "dex", "study bundle", "folder"
RUN_AGAIN = ("moves", "accepted_moves", "final_edges", "peak_edges", "max_degree", "work_units", "termination")
CHAIN_KEPT = ("n", "seed", "replicate", "chain", "init", "ran", "ended_at_cap", "termination", "final_edges",
              "final_mean_degree", "peak_edges", "peak_mean_degree", "max_degree", "moves", "accepted_moves",
              "work_units", "work_parts", "seconds", "seed_peak_memory_bytes", "sweeps_multiplier", "campaign_id",
              "recorded_utc", "seed_ended", "certified", "refused", "certified_under", "along", "final_graph", "course",
              "accepted_by_kind", "start_counts", "largest_piece", "artifact", "probes", "census")
EACH_START_KEPT = ("held_back", "held_by", "refused_alone")
RUNG_DROPPED = ("candidate_id", "spread")
ZSTD_LEVEL = 9
AGAIN_KEPT = 8
FILLED = {"counted": ("accepted_by_kind", "start_counts", "largest_piece"), "measured": ("artifact", "probes", "census")}
_TRIED: dict[str, list] = {}


def _dict(value) -> dict:
    if isinstance(value, dict):
        return value
    try:
        found = json.loads(value) if isinstance(value, str) else None
    except ValueError:
        found = None
    return found if isinstance(found, dict) else {}


def name_of(path) -> str:
    return Path(str(path)).name.removesuffix(".tar.zst").removesuffix("_tar.zst")


def _root_of(path: Path) -> Path:
    from graph_scale_dynamics.operations import dex3
    if (path / NAME).is_file() or (path / STUDY).is_file() or dex3.is_folder(path):
        return path
    inner = ([p.parent for p in path.glob(f"*/{NAME}")] + [p.parent for p in path.glob(f"*/{STUDY}")]
             + [p.parent for p in path.glob(f"*/{dex3.MANIFEST}") if dex3.is_folder(p.parent)])
    if len(inner) != 1:
        raise ValueError(f"{path} holds {len(inner)} dexes or study bundles: name one")
    return inner[0]


def unpacked_at_most(size: int) -> int:
    return max(UNPACKED_FLOOR, UNPACKED_TIMES * int(size))


def _read_archive(path: Path, wanted) -> tuple[dict[str, bytes], dict[str, bytes]]:
    from graph_scale_dynamics.operations import dex3
    zstd = shutil.which("zstd")
    if not zstd:
        raise ValueError("reading a .tar.zst needs the zstd executable; give the unpacked folder instead")
    wanted, found, third = set(wanted), {}, {}
    ceiling, unpacked = unpacked_at_most(Path(path).stat().st_size), 0
    with subprocess.Popen([zstd, "-dc", str(path)], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as unzip:
        with tarfile.open(fileobj=unzip.stdout, mode="r|") as archive:
            for member in archive:
                if not member.isfile():
                    continue
                unpacked += int(member.size)
                if unpacked > ceiling:
                    unzip.kill()
                    raise ValueError(f"{Path(path).name} unpacks to more than {ceiling:,} bytes, {UNPACKED_TIMES} times its own "
                                     f"{Path(path).stat().st_size:,}: not read (a dex or a bundle unpacks to a few times its size)")
                parts = member.name.split("/", 1)
                name = parts[1] if len(parts) == 2 else parts[0]
                if (name in wanted and name not in found) or (name in dex3.MEMBERS and name not in third):
                    handle = archive.extractfile(member)
                    payload = handle.read() if handle is not None else b""
                    if name in wanted:
                        found.setdefault(name, payload)
                    if name in dex3.MEMBERS:
                        third.setdefault(name, payload)
                if NAME in found and CHAINS in found and (RUNGS in found or READINGS in found):
                    break
                if NAME in found and not any(n in wanted for n in (CHAINS, RUNGS, READINGS)):
                    break
                if STUDY in found and all(n in found for n in wanted if n not in DEX_FILES):
                    break
        unzip.stdout.close()
        unzip.kill()
    return found, third


def _from_archive(path: Path, wanted) -> dict[str, bytes]:
    from graph_scale_dynamics.operations import dex3
    found, third = _read_archive(path, wanted)
    if dex3.MANIFEST in third and NAME not in found and dex3.is_manifest(third[dex3.MANIFEST]):
        return dex3.unpack(third, wanted)
    return found


def tables_of(path) -> dict[str, bytes] | None:
    from graph_scale_dynamics.operations import dex3
    path = Path(path)
    if path.is_dir():
        root = _root_of(path)
        return ({name: (root / name).read_bytes() for name in dex3.MEMBERS if (root / name).is_file()}
                if dex3.is_folder(root) and not (root / NAME).is_file() else None)
    found, third = _read_archive(path, (NAME,))
    return third if NAME not in found and dex3.is_manifest(third.get(dex3.MANIFEST)) else None


def files(path, wanted=DEX_FILES + BUNDLE_FILES) -> dict[str, bytes]:
    from graph_scale_dynamics.operations import dex3, hand_fed
    path = Path(str(path or "").strip()).expanduser()
    if not str(path) or not path.exists():
        raise ValueError(f"nothing at {path}: give a dex or a study bundle, its .tar.zst or its folder")
    if hand_fed.is_file(path):
        return hand_fed.files(path, wanted)
    if path.is_dir():
        root = _root_of(path)
        if dex3.is_folder(root) and not (root / NAME).is_file():
            third = {name: (root / name).read_bytes() for name in dex3.MEMBERS if (root / name).is_file()}
            return dex3.unpack(third, wanted)
        return {name: (root / name).read_bytes() for name in wanted if (root / name).is_file()}
    return _from_archive(path, wanted)


def is_dex(found: dict) -> bool:
    return NAME in found


def _rows(raw: bytes | None):
    if not raw:
        return
    with gzip.open(io.BytesIO(raw), "rt", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                yield json.loads(line)


def _fingerprint_ok(law: str, spec: dict) -> bool:
    from graph_scale_dynamics.dsl import dsl
    try:
        return dsl.fingerprint(dsl.normalize(spec)) == law
    except Exception:  # noqa: BLE001
        return False


def _seen(source: str, study, code, score, top_n, science: str | None, campaign=None) -> dict:
    return {"source": source, "study": None if study in (None, "") else str(study), "code": code,
            "score": None if score is None else int(score), "top_n": None if top_n is None else int(top_n),
            "science": science, "campaign": None if campaign is None else str(campaign)}


def _entry(law: str, spec: dict) -> dict:
    return {"law": law, "spec": spec, "codes": [], "seen": [], "verified": []}


def _add_seen(entry: dict, seen: dict) -> None:
    from graph_scale_dynamics.operations import law_code as LC
    if seen.get("code"):
        seen = dict(seen, code=LC.upgraded(seen["code"], seen.get("study")))
    if seen.get("code") and seen["code"] not in entry["codes"]:
        entry["codes"].append(seen["code"])
    key = (seen.get("source"), seen.get("code"), seen.get("score"), seen.get("science"))
    if all((s.get("source"), s.get("code"), s.get("score"), s.get("science")) != key for s in entry["seen"]):
        entry["seen"].append(seen)


def _chain(row: dict, law: str, source: str, science: str | None, study) -> dict:
    kept = {key: row.get(key) for key in CHAIN_KEPT}
    kept.update({key: row[key] for key in (*EACH_START_KEPT, "engine") if key in row})
    return dict(kept, law=law, source=source, science=science, study=None if study in (None, "") else str(study))


def _rung(row: dict, law: str, source: str, science: str | None, study) -> dict:
    from graph_scale_dynamics.observability.seed_spread import seeds_apart
    kept = {key: value for key, value in row.items() if key not in RUNG_DROPPED}
    apart = seeds_apart(row.get("spread"), row.get("seeds"))
    return dict(kept, **({"spread_seeds": apart} if apart else {}), law=law, source=source, science=science,
                study=None if study in (None, "") else str(study))


def _regions_of(focus: dict, study, keep: set[str], source: str) -> list[dict]:
    from graph_scale_dynamics.operations import law_code as LC
    out = []
    for region in focus.get("regions") or []:
        holders = [str(law) for law in region.get("laws") or [] if str(law) in keep]
        if not holders:
            continue
        origin = region.get("seeded_from") or {}
        out.append(dict({k: v for k, v in region.items() if k not in ("sources",)}, holders=holders,
                        study=str(origin.get("study") or study or ""),
                        number=int(origin.get("number") or region.get("number") or 0),
                        labels=[LC.upgraded(label, study) for label in region.get("labels") or []],
                        source=source))
    return out


def part_of_bundle(found: dict, name: str) -> dict:
    meta = json.loads(found[STUDY])
    study = str(meta.get("study_id") or meta.get("study") or "")
    science = _dict(meta.get("science"))
    sha = science.get("sha256")
    focus = _dict(found.get(FOCUS, b"null").decode("utf-8")) if found.get(FOCUS) else {}
    laws: dict[str, dict] = {}
    specs: dict[str, dict] = {}
    for row in _rows(found.get(LAWS)):
        law, spec = str(row["candidate_id"]), _dict(row.get("spec"))
        if spec:
            specs.setdefault(law, spec)
        score = int(_dict(row.get("law_score")).get("score") or 0)
        if score > 0 and spec and _fingerprint_ok(law, spec):
            entry = laws.setdefault(law, _entry(law, spec))
            _add_seen(entry, _seen(name, study, row.get("code"), score, row.get("top_n"), sha, row.get("campaign_id")))
    for record in focus.get("seeded") or []:
        if record.get("selected") is False:
            continue
        for law, earlier in (record.get("laws") or {}).items():
            spec = specs.get(str(law))
            if not spec or not _fingerprint_ok(str(law), spec):
                continue
            entry = laws.setdefault(str(law), _entry(str(law), spec))
            _add_seen(entry, _seen(str(record.get("bundle") or ""), record.get("study"), earlier.get("code"),
                                   earlier.get("score"), None, record.get("science"), record.get("campaign")))
    chains = [_chain(row, str(row["candidate_id"]), name, sha, study)
              for row in _rows(found.get(BUNDLE_CHAINS)) if str(row.get("candidate_id")) in laws]
    rungs = [_rung(row, str(row["candidate_id"]), name, sha, study)
             for row in _rows(found.get(BUNDLE_RUNGS)) if str(row.get("candidate_id")) in laws]
    from graph_scale_dynamics.operations import names
    register = _dict(found[BUNDLE_REGISTER].decode("utf-8")) if found.get(BUNDLE_REGISTER) else {}
    return {"name": name, "kind": BUNDLE, "study": study, "build": meta.get("build_number"),
            **({names.KEY: names.merged(names.empty(), register)} if register.get("contract") == names.CONTRACT else {}),
            "made_utc": meta.get("built_utc"), "science": science, "laws": laws,
            "regions": _regions_of(focus, study, set(laws), name), "chains": chains, "rungs": rungs,
            "sources": [{"name": name, "kind": BUNDLE, "study": study, "build": meta.get("build_number"),
                         "made_utc": meta.get("built_utc"), "science": sha, "laws": len(laws),
                         "sha256": hashlib.sha256(found[LAWS]).hexdigest()}]}


def part_of_dex(found: dict, name: str) -> dict:
    from graph_scale_dynamics.operations import register
    dex = json.loads(found[NAME])
    contract = dex.get("contract")
    if contract not in CONTRACTS:
        raise ValueError(f"{name} is not a dex of contract {' or '.join(CONTRACTS)}")
    zoned = contract == CONTRACT
    held = register.part_of(dex) if zoned else {"laws": {str(e.get("law")): e for e in dex.get("laws") or []},
                                                "regions": list(dex.get("regions") or []),
                                                "lucky": list(dex.get("lucky") or [])}
    laws = {}
    for law, entry in held["laws"].items():
        spec = _dict(entry.get("spec"))
        if spec and _fingerprint_ok(str(law), spec):
            laws[str(law)] = dict(entry, law=str(law), spec=spec, codes=list(entry.get("codes") or []),
                                  seen=list(entry.get("seen") or []), verified=list(entry.get("verified") or []))
    rungs = ([register.rung_of(row) for row in _rows(found.get(READINGS)) if row.get("summary", True)]
             if zoned else list(_rows(found.get(RUNGS))))
    zones = [dict(zone, laws={law: entry for law, entry in (zone.get("laws") or {}).items() if str(law) in laws})
             for zone in dex.get("zones") or []] if zoned else []
    from graph_scale_dynamics.operations import hand_fed, names
    fed = {"hand_fed": True} if hand_fed.is_hand_fed(dex) else {}
    kept = _dict(dex.get(names.KEY))
    if kept.get("contract") == names.CONTRACT:
        fed[names.KEY] = names.merged(names.empty(), kept)
    return {"name": name, "kind": DEX, "contract": contract, "study": (dex.get("made_by") or {}).get("study"), **fed,
            "build": (dex.get("made_by") or {}).get("build"), "made_utc": dex.get("made_utc"),
            "folder_id": (dex.get("made_by") or {}).get("folder_id"),
            "science": _dict(dex.get("science")), "laws": laws, "regions": held["regions"],
            "lucky": held["lucky"], "verify_to": level_of(dex.get("verify_to")),
            "hosts": dict(dex.get("hosts") or {}), "zones": zones, "classes": dex.get("classes"),
            "held": [dict(one) for one in ((dex.get("held_back") or {}).get("held") or []) if isinstance(one, dict)],
            "chains": [row for row in _rows(found.get(CHAINS)) if str(row.get("law")) in laws],
            "rungs": [row for row in rungs if str(row.get("law")) in laws],
            "executions": {str(row["key"]): row for row in _rows(found.get(EXECUTIONS)) if row.get("key")},
            "sources": list(dex.get("sources") or []) + [{"name": name, "kind": DEX, "made_utc": dex.get("made_utc"), **fed,
                                                         "study": (dex.get("made_by") or {}).get("study"),
                                                         "science": _dict(dex.get("science")).get("sha256"),
                                                         "laws": len(laws),
                                                         "sha256": dex_sha256({"laws": list(laws.values())})}]}


def level_of(value) -> int | None:
    try:
        found = int(value)
    except (TypeError, ValueError):
        return None
    return found if found > 0 else None


def read_part(path) -> dict:
    held = getattr(_PARTS, "read", None)
    if isinstance(held, dict):
        try:
            stat = Path(str(path)).stat()
            key = (str(path), stat.st_size, stat.st_mtime_ns)
        except OSError:
            key = None
        if key is not None and key in held:
            return held[key]
        found = _read_part(path)
        if key is not None:
            held[key] = found
        return found
    return _read_part(path)


def _read_part(path) -> dict:
    found = files(path)
    name = name_of(path)
    if is_dex(found):
        return part_of_dex(found, name)
    if STUDY not in found or LAWS not in found:
        raise ValueError(f"{path} is neither a dex ({NAME}) nor a study bundle with its laws table")
    return part_of_bundle(found, name)


def dex_sha256(dex: dict) -> str:
    laws = sorted((str(e.get("law")), sorted(str(c) for c in e.get("codes") or [])) for e in dex.get("laws") or [])
    return hashlib.sha256(json.dumps(laws, separators=(",", ":")).encode("utf-8")).hexdigest()


def standing(entry: dict, science: str | None) -> int | None:
    scores = [int(s["score"]) for s in entry.get("seen") or [] if s.get("score") is not None
              and (science is None or s.get("science") == science)]
    return max(scores) if scores else None


def best_score(entry: dict) -> int:
    return max((int(s["score"]) for s in entry.get("seen") or [] if s.get("score") is not None), default=0)


def ranked(laws: dict[str, dict], science: str | None) -> list[str]:
    from graph_scale_dynamics.operations import prior

    def key(law: str):
        here = standing(laws[law], science)
        return (here is None, -(here or 0), -best_score(laws[law]), -prior.best_prior(laws[law]), law)
    return sorted(laws, key=key)


def merge(parts: list[dict], *, science: dict, made_by: dict, verify_to=None) -> dict:
    from graph_scale_dynamics.operations import law_code as LC
    from graph_scale_dynamics.operations import retired
    sha = science.get("sha256")
    laws: dict[str, dict] = {}
    chains: dict[tuple, dict] = {}
    rungs: dict[tuple, dict] = {}
    regions: dict[tuple, dict] = {}
    lucky: dict[str, dict] = {}
    sources: dict[str, dict] = {}
    hosts: dict[str, dict] = {}
    carried: dict[str, list[dict]] = {}
    claims: dict[str, list[dict]] = {}
    executions: dict[str, dict] = {}
    heals = [dict(part["heals"]) for part in parts if isinstance(part.get("heals"), dict)]
    for part in parts:
        for key, host in (part.get("hosts") or {}).items():
            hosts.setdefault(str(key), dict(host))
        for law, entry in part["laws"].items():
            held = laws.setdefault(law, _entry(law, entry["spec"]))
            if isinstance(entry.get("claim"), dict):
                claims.setdefault(law, []).append(entry["claim"])
            if isinstance(entry.get("fingerprint"), dict):
                held["fingerprint"] = entry["fingerprint"]
            if isinstance(entry.get("conditions"), dict):
                held["conditions"] = entry["conditions"]
            if isinstance(entry.get("scores"), dict):
                held["scores"] = entry["scores"]
            for code in entry.get("codes") or []:
                code = LC.upgraded(code, None)
                if code and code not in held["codes"]:
                    held["codes"].append(code)
            for seen in entry.get("seen") or []:
                _add_seen(held, dict(seen))
            for check in entry.get("verified") or []:
                if check not in held["verified"]:
                    held["verified"].append(check)
            if isinstance(entry.get(retired.BACK), dict):
                held[retired.BACK] = entry[retired.BACK]
            for one in entry.get("classes") or []:
                if isinstance(one, dict) and one not in held.setdefault("classes", []):
                    held["classes"].append(dict(one))
        imported = part.get("kind") in (DEX, BUNDLE)
        for key, held_run in (part.get("executions") or {}).items():
            executions.setdefault(str(key), dict(held_run))
        for row in part.get("chains") or []:
            key = like(row) + (row.get("science"),) + tuple(str(row.get(k)) for k in RUN_AGAIN)
            kept = chains.get(key)
            if kept is None:
                chains[key] = dict(row, via=part["name"]) if imported else dict(row)
            elif row.get("run") and not kept.get("run") and (row.get("source"), row.get("folder")) == (
                    kept.get("source"), kept.get("folder")):
                kept["run"] = row["run"]
            elif (row.get("source"), row.get("folder")) != (kept.get("source"), kept.get("folder")):
                once = {"source": row.get("source"), "campaign_id": row.get("campaign_id"), "host": row.get("host"),
                        **({"folder": row["folder"]} if row.get("folder") else {}),
                        **({"run": row["run"]} if row.get("run") else {})}
                if once not in (kept.get("again") or []) and len(kept.get("again") or []) < AGAIN_KEPT:
                    kept.setdefault("again", []).append(once)
                filled_again(kept, row, once)
        for row in part.get("rungs") or []:
            rungs.setdefault((row.get("law"), row.get("n"), row.get("source"), row.get("campaign_id"),
                              row.get("folder")), dict(row, via=part["name"]) if imported else dict(row))
        for zone in part.get("zones") or []:
            carried.setdefault("zones", []).append(zone)
        for region in part.get("regions") or []:
            regions.setdefault((str(region.get("study") or ""), int(region.get("number") or 0)), region)
        for hit in part.get("lucky") or []:
            lucky.setdefault(str(hit.get("law")), hit)
        for source in part.get("sources") or []:
            sources.setdefault(str(source.get("name")), source)
    order = ranked(laws, sha)
    sizes: dict[str, set] = {}
    for row in chains.values():
        if row.get("n"):
            sizes.setdefault(str(row.get("law")), set()).add(int(row["n"]))
    from graph_scale_dynamics.operations import dex_claims
    for place, law in enumerate(order):
        laws[law]["score"] = standing(laws[law], sha)
        laws[law]["rank"] = place + 1
        laws[law]["sizes"] = sorted(sizes.get(law) or ())
        claim = dex_claims.claim_of(laws[law], sha, claims.get(law))
        if claim:
            laws[law]["claim"] = claim
    for region in regions.values():
        for zone in region.get("zones") or []:
            centre = laws.get(str(zone.get("centre"))) or {}
            claimed = (centre.get("claim") or {}).get("n")
            wanted = [int(v) for v in (zone.get("held_to"), claimed) if v]
            if wanted:
                zone["verify_to"] = max(wanted)
    levels = [v for v in [level_of(verify_to)] + [level_of(part.get("verify_to")) for part in parts] if v]
    from graph_scale_dynamics.observability import schemes as S
    return {"contract": CONTRACT, "made_utc": utc_now(), "made_by": made_by, "science": science,
            "schemes": S.catalogue(), **({"verify_to": max(levels)} if levels else {}),
            "sources": list(sources.values()), "laws": [laws[law] for law in order],
            "top": [law for law in order if laws[law]["score"]][:TOP], "regions": list(regions.values()),
            "lucky": [hit for _law, hit in sorted(lucky.items())], "hosts": hosts,
            "zones_read_in": list(carried.get("zones") or []),
            "chains": list(chains.values()), "rungs": list(rungs.values()), "executions": executions,
            **({"heals": heals} if heals else {}), **registers_of(parts)}


def registers_of(parts: list[dict]) -> dict:
    from graph_scale_dynamics.operations import names
    held = [part[names.KEY] for part in parts if isinstance(part.get(names.KEY), dict)]
    if not held:
        return {}
    registry = names.empty()
    for one in held:
        registry = names.merged(registry, one)
    return {names.KEY: registry}


def written_jobs(rows) -> set[str]:
    return {str(row["job_id"]) for row in rows if row.get("job_id")}


def filled_again(kept: dict, row: dict, once: dict) -> None:
    for part, fields in FILLED.items():
        if all(kept.get(field) is None for field in fields) and any(row.get(field) is not None for field in fields):
            kept.update({field: row.get(field) for field in fields})
            kept.setdefault("filled_from", {})[part] = dict(once)


def like(row: dict) -> tuple:
    return (str(row.get("law")), row.get("n"), row.get("seed"), row.get("replicate"), row.get("chain"), row.get("init"),
            row.get("moves"))


def verify(recorded_rows: list[dict], own_chains: list[dict], *, by: str, science: str | None) -> dict[str, dict]:
    recorded: dict[tuple, list[dict]] = {}
    starts: set[tuple] = set()
    for row in recorded_rows:
        if row.get("science") == science and row.get("source") != by and row.get("ran"):
            recorded.setdefault(like(row), []).append(row)
            starts.add(like(row)[:6])
    found: dict[str, dict] = {}
    for row in sorted(own_chains, key=lambda row: json.dumps(row, sort_keys=True, default=str)):
        if not row.get("ran"):
            continue
        check = found.setdefault(str(row["law"]), _check(by))
        check["chains"] += 1
        earlier = recorded.get(like(row)) or []
        if not earlier:
            if like(row)[:6] in starts:
                check["other_length"] += 1
            continue
        outcomes = {json.dumps([r.get(k) for k in RUN_AGAIN], sort_keys=True, default=str): r for r in earlier}
        differing = [outcomes[key] for key in sorted(outcomes) if any(row.get(k) != outcomes[key].get(k) for k in RUN_AGAIN)]
        same = not differing
        check["agree" if same else "differ"] += 1
        if len(outcomes) > 1:
            check["conflicts"] += 1
        check["sizes"] = sorted(set(check["sizes"]) | {int(row["n"])})
        check["against"] = sorted(set(check["against"]) | {str(r.get("source")) for r in earlier})
        if differing and "first_differ" not in check:
            other = differing[0]
            check["first_differ"] = {"n": row.get("n"), "seed": row.get("seed"), "chain": row.get("chain"),
                                     **{k: [other.get(k), row.get(k)] for k in RUN_AGAIN if row.get(k) != other.get(k)}}
    for check in found.values():
        check["complete"] = bool(check["chains"] and check["agree"] + check["differ"] == check["chains"])
        check["basis"] = "recorded execution counters, not a graph digest"
    return {law: check for law, check in found.items() if check["agree"] or check["differ"]}


def _check(by: str) -> dict:
    from graph_scale_dynamics.domain.version import BUILD_NUMBER
    from graph_scale_dynamics.scaleflow import certified
    return {"by": by, "at": utc_now(), "build": BUILD_NUMBER, "rule": certified.CONTRACT, "agree": 0, "differ": 0,
            "other_length": 0, "sizes": [], "against": [], "chains": 0, "conflicts": 0}


def _gz(rows) -> bytes:
    buffer = io.BytesIO()
    with gzip.GzipFile(fileobj=buffer, mode="wb", compresslevel=6, mtime=0) as out:
        for row in rows:
            out.write(json.dumps(row, sort_keys=True, separators=(",", ":"), default=str).encode("utf-8") + b"\n")
    return buffer.getvalue()


def registered(dex: dict) -> dict:
    from graph_scale_dynamics.operations import register
    if dex.get("register") is None:
        dex["register"] = register.of(dex, None, dex.get("zones_read_in"))
    return dex["register"]


def document(dex: dict) -> dict:
    from graph_scale_dynamics.operations import retired
    held = registered(dex)
    laws = dex["laws"]
    found = ((dex.get("classes") or {}).get("found") or {}).get("counts") or {}
    counts = dict(held["counts"], chains=len(dex["chains"]), sources=len(dex["sources"]),
                  lucky=len(dex.get("lucky") or []), regions=len(dex["regions"]),
                  searched=sum(len(r.get("zones") or []) for r in dex["regions"]),
                  top=len(dex["top"]),
                  verified=sum(1 for e in laws if any(int(v.get("agree") or 0) and not int(v.get("differ") or 0)
                                                     for v in e.get("verified") or [])),
                  differs=sum(1 for e in laws if any(int(v.get("differ") or 0) for v in e.get("verified") or [])),
                  claims=sum(1 for e in laws if (e.get("claim") or {}).get("n")),
                  fingerprints=sum(1 for e in laws if e.get("fingerprint")),
                  conditions=sum(1 for e in laws if e.get("conditions")),
                  made=sum(1 for e in laws if ((e.get("scores") or {}).get("makes") or {}).get("score")),
                  retired=sum(1 for e in laws if e.get("retired") and not retired.runs(e["retired"])),
                  archived=sum(1 for e in laws if retired.archived(e)),
                  members=sum(1 for e in laws if not retired.archived(e)),
                  hosts=len(dex.get("hosts") or {}), outcomes=int(found.get("outcomes") or 0),
                  classes=int(found.get("classes") or 0))
    kept = {key: value for key, value in dex.items()
            if key not in ("chains", "rungs", "laws", "top", "regions", "lucky", "register", "zones_read_in",
                           "executions")}
    return kept | {"contract": CONTRACT, "zones": held["zones"], "regions_alone": held["regions_alone"],
                   "check": held["check"], "counts": counts}


def readme() -> dict:
    return {"contract": CONTRACT, "files": {
        NAME: ("the register: `zones`, and nothing beside them. A zone is one record: its `status` (mapped, not "
               "mapped, parked, or one reading: a lucky hit or a law alone, a zone of one reading not yet mapped), "
               "its `class` as the scheme in force named it and `found`, the class the instrument's tolerance "
               "finds for it, its `terms` and `dynamics`, its `centre`, its `central` law, its `edges` at each "
               "size, its `box` and the size its edges held to, whether a run in the folder that wrote this read "
               "it as recorded (`verified`: to the bit, within the probes' tolerances, or otherwise, which is one "
               "more reading of its range and never an error), its readings counted by size, run here or "
               "imported (`sizes`), and its `laws`: each law's make-up (`spec`, whose fingerprint is its id), the "
               "codes it was known by, its `role` (centre, central or member), every reading of its score "
               "(`seen`), every run again checked against the chains recorded for it (`verified`), its `claim`, "
               "and the reading of its eight starts at N=4,096 (`fingerprint`, `conditions`, with the reading one "
               "size up under `above` where it was taken). A law is no entry of its own: it is read inside its "
               "zone. `region`, where a search mapped the zone: the region as the search left it, every search "
               "under its `zones`; `lucky` the hits that read their kind with no zone around them. `classes`: "
               "`found`, the outcomes a start ends as (what it ends as and d_s, d_V, d_w, two readings one "
               "outcome where the calibration's tolerance cannot tell them apart, unsettled readings in none) and "
               "the classes of zones that reach the same outcomes, with the rule in words; `central`, the central "
               "laws grouped by their exponents; `table`, each class of eight settled words with its members, and from "
               "1111 the members' `tags` counted, as each law's entry carries its own `tags` beside its `classes`: what "
               "each start's word holds at the class's size (a dark start by why, a line on pieces or on a giant, every "
               "start's shape from its curvature), never in the class's key. `check`: how the dex this folder read in was taken (as recorded, "
               "one reading a zone, or every law). `science`: the hash of the probes, the starts' reading, the "
               "score, the catalogue, the engine and the calibration table's cells every reading here was made "
               "under; `schemes`: every named part of reading; `hosts`: the machines that ran its chains, a "
               "benchmark and never science; `sources`: every dex, bundle and folder merged into it; `changes`: "
               "what this register adds to the one read in; `held_back`: what was read in and is not written "
               "here, because no run in this folder verified it (a law read here apart from the record is written "
               "as read here, and named under `differ`), each law of it under `held` with its spec, its code, "
               "where it came from and why, so the register names every law it was given: what a dex carries on "
               "was run or verified where it was written"),
        READINGS: ("every reading by its size: one row per zone, law, size, source and campaign, with `here` "
                   "(run in the folder that wrote this register) or not, and then `source` the folder or bundle "
                   "that ran it and `via` the file it was read in from; its seeds (`seed_list`), its starts, how "
                   "many chains, the hosts they ran on, and what the probes read over the rung with their standard "
                   "errors, the chain from empty's in its own fields and every start's in `per_start` (start to "
                   "quantity to [mean, standard error], read over the seeds as the class reads them); an imported "
                   "row has `per_start` where this folder read the same seeds to the same numbers; `over_run` what the "
                   "law page draws of the run: for each seed the sweeps from which each start stayed at rest (`at`, "
                   "null where it never did), every check with the share of its whole descent the start that fell most "
                   "was still falling, how the seed ended, and `gap`, the widest energy gap a node between the start "
                   "from empty and any other, the seeds' median at 37 points evenly spaced on log(1 + sweeps) up to "
                   "`to`; a row with "
                   "`summary` false has chains and no rung summary"),
        EXECUTIONS: ("one row per way a run was made, by its key: the job's execution (its one-shot policy with its "
                     "budget, given starts and work weights, its sweeps multiplier and proposal locality), its record "
                     "points and the engine's version; a chain's `run` names its row, so a chain can be run again from "
                     "the dex alone (tools/zone_benchmark.py)"),
        CHAINS: ("one row per law, size, seed and start from every source, with its zone: what a run again on the "
                 "same science must reproduce to the bit (moves, accepted moves, edges, largest degree, work), "
                 "its seconds and the seed's peak memory with the id of the host they were taken on; `again` "
                 "names every other folder that ran the same chain to the same bits; `certified`, `refused` and "
                 "`seed_ended` are the seed's verdict, the same on every chain of the seed, and `held_back` and "
                 "`held_by` the chain's own (false where the chain passed its own tests); from a run of build 1107 "
                 "on, to N=65,536, `accepted_by_kind` its accepted adds, deletes and double swaps, `start_counts` "
                 "the edges of its own start and how many of them it still holds at its end and held at its least, "
                 "`largest_piece` its largest piece's share, cycle rank, leaves, largest degree and degrees, and "
                 "`artifact` the run a reading of it names (`input_artifact`); from build 1109, from the seed's "
                 "newest measurement, `probes` its own reading of that start (each probe's value and error, or its "
                 "refusal's code, its reach, its small-world flag) and `census` its end graph's structure census")},
        "reading": ("data only: no report, no page; read by operations/dex.py, which reads a dex of contract "
                    f"{LAWS_FIRST} as before (its laws first, each a zone of its own until grouped)")}


def members(dex: dict, top: str) -> list[tuple[str, bytes]]:
    held = registered(dex)
    place = held["zone_of_law"]
    runs = [(f"{top}/{EXECUTIONS}", _gz(row for _key, row in sorted((dex.get("executions") or {}).items())))]
    return [(f"{top}/{NAME}", json.dumps(document(dex), sort_keys=True, indent=1, default=str).encode("utf-8")),
            *(runs if dex.get("executions") else []),
            (f"{top}/{CHAINS}", _gz(dict(row, zone=place.get(str(row.get("law")))) for row in dex["chains"])),
            (f"{top}/{READINGS}", _gz(held["readings"])),
            (f"{top}/{README}", json.dumps(readme(), indent=1, sort_keys=True).encode("utf-8"))]


def members_of_contract(dex: dict, top: str, table: bytes | None, contract: str) -> list[tuple[str, bytes]]:
    from graph_scale_dynamics.operations import dex3
    second = members(dex, top)
    if contract == CONTRACT:
        return second
    found = {name.split("/", 1)[1]: payload for name, payload in second}
    third = dex3.pack(found, table, name_of_table="the folder's calibration table" if table is not None else None, contract=contract)
    order = [dex3.MANIFEST] + [name for name in third if name != dex3.MANIFEST]
    return [(f"{top}/{name}", third[name]) for name in order] + [
        (f"{top}/{README}", json.dumps(dex3.readme(contract), indent=1, sort_keys=True).encode("utf-8"))]


def folder_table() -> bytes | None:
    from graph_scale_dynamics.calibration import durable_artifact_path
    path = durable_artifact_path()
    return path.read_bytes() if path.is_file() else None


def write(dex: dict, folder: Path, label: str, *, contract: str | None = None, table: bytes | None = None) -> Path:
    from graph_scale_dynamics.operations import dex3
    contract = contract or WRITTEN_AS
    if contract in dex3.CONTRACTS and table is None:
        table = folder_table()
    top = f"{PREFIX}{label}_{clock.name_stamp()}"
    return archived(Path(folder) / f"{top}.tar.zst", members_of_contract(dex, top, table, contract))


def archived(target: Path, members: list[tuple[str, bytes]]) -> Path:
    zstd = shutil.which("zstd")
    if not zstd:
        raise ValueError("writing a dex needs the zstd executable")
    target.parent.mkdir(parents=True, exist_ok=True)
    partial = target.with_name(target.name + ".partial")
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w") as archive:
        for name, payload in members:
            info = tarfile.TarInfo(name)
            info.mtime, info.mode, info.uid, info.gid, info.uname, info.gname = 0, 0o644, 0, 0, "", ""
            info.size = len(payload)
            archive.addfile(info, io.BytesIO(payload))
    done = subprocess.run([zstd, f"-{ZSTD_LEVEL}", "-q", "-f", "-o", str(partial)], input=buffer.getvalue(),
                          stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, check=False)
    if done.returncode != 0:
        partial.unlink(missing_ok=True)
        raise ValueError(f"zstd failed writing the dex: {done.stderr.decode('utf-8', 'replace').strip()[:200]}")
    partial.replace(target)
    return target


def _third_of(path) -> dict[str, bytes]:
    from graph_scale_dynamics.operations import dex3
    path = Path(str(path)).expanduser()
    if path.is_dir():
        root = _root_of(path)
        return {name: (root / name).read_bytes() for name in (dex3.MANIFEST, dex3.TABLE) if (root / name).is_file()}
    return _third_of_archive(path)


def manifest_in(path) -> dict | None:
    from graph_scale_dynamics.operations import dex3
    third = _third_of(path)
    if dex3.MANIFEST not in third or not dex3.is_manifest(third[dex3.MANIFEST]):
        return None
    return json.loads(third[dex3.MANIFEST])


def table_in(path) -> bytes | None:
    from graph_scale_dynamics.operations import dex3
    third = _third_of(path)
    return dex3.table_of(third) if dex3.MANIFEST in third and dex3.is_manifest(third[dex3.MANIFEST]) else None


def _third_of_archive(path: Path) -> dict[str, bytes]:
    from graph_scale_dynamics.operations import dex3
    zstd = shutil.which("zstd")
    if not zstd:
        raise ValueError("reading a .tar.zst needs the zstd executable; give the unpacked folder instead")
    third = {}
    with subprocess.Popen([zstd, "-dc", str(path)], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as unzip:
        with tarfile.open(fileobj=unzip.stdout, mode="r|") as archive:
            for member in archive:
                parts = member.name.split("/", 1)
                name = parts[1] if len(parts) == 2 else parts[0]
                if member.isfile() and name in (dex3.MANIFEST, dex3.TABLE):
                    handle = archive.extractfile(member)
                    third[name] = handle.read() if handle is not None else b""
        unzip.stdout.close()
        unzip.kill()
    return third


def converted(path, folder: Path, *, contract: str, table: bytes | None = None) -> Path:
    from graph_scale_dynamics.operations import dex3
    from graph_scale_dynamics.reporting import science_contract
    found = files(path, DEX_FILES + (README,))
    if NAME not in found:
        raise ValueError(f"{path} is not a dex: it holds no {NAME}")
    top = name_of(path)
    target = Path(folder) / f"{top}.tar.zst"
    if Path(str(path)).expanduser().resolve() == target.resolve():
        raise ValueError("a dex is converted into another folder, never over itself")
    if contract == CONTRACT:
        order = (EXECUTIONS, NAME, CHAINS, RUNGS, READINGS, README)
        return archived(target, [(f"{top}/{name}", found[name]) for name in order if name in found])
    science = json.loads(found[NAME]).get("science") or {}
    table = table if table is not None else table_in(path)
    if table is None:
        own = folder_table()
        if own is not None and science_contract.cells_sha256(own) == science.get("calibration_cells_sha256"):
            table = own
    third = dex3.pack(found, table, name_of_table=None if table is None else "the cells the dex's science names", contract=contract)
    order = [dex3.MANIFEST] + [name for name in third if name != dex3.MANIFEST]
    members = [(f"{top}/{name}", third[name]) for name in order] + [
        (f"{top}/{README}", json.dumps(dex3.readme(contract), indent=1, sort_keys=True).encode("utf-8"))]
    return archived(target, members)


def seeding(part: dict) -> dict:
    from graph_scale_dynamics.operations import law_code as LC
    from graph_scale_dynamics.operations import register, retired
    sha = (part.get("science") or {}).get("sha256")
    order = ranked(part["laws"], sha)
    specs = {law: part["laws"][law]["spec"] for law in order}
    codes = {law: register.first_named(part["laws"][law].get("codes"), law[:10]) for law in order}
    scoring, laws_only = [], []
    for place, law in enumerate(order):
        here = standing(part["laws"][law], sha)
        if here:
            scoring.append({"law": law, "campaign": "0", "score": int(here), "number": place, "code": codes[law]})
        else:
            laws_only.append(law)
    regions = []
    for region in part.get("regions") or []:
        holders = [law for law in region.get("holders") or region.get("laws") or [] if law in specs]
        if holders:
            regions.append(dict(region, holders=holders,
                                labels=[LC.upgraded(label, region.get("study")) for label in region.get("labels") or []]))
    return {"name": part["name"], "kind": part["kind"], "built_utc": part.get("made_utc"), "build": part.get("build"),
            "study": str(part.get("study") or ""), "science": part.get("science") or {}, "specs": specs,
            "scoring": scoring, "laws_only": laws_only, "regions": regions, "codes": codes,
            "verify_to": level_of(part.get("verify_to")), "contract": part.get("contract"),
            "folder_id": part.get("folder_id"), "hosts": sorted(str(host) for host in part.get("hosts") or {}),
            **({"hand_fed": True} if part.get("hand_fed") else {}),
            "recorded": [law for law in order if register.has_reading(part["laws"][law])],
            "one_seed": [law for law in order if register.one_seed(part["laws"][law])],
            "retired": retired.of_part(part),
            "prior_laws": list(part.get("prior_laws") or []), "prior": part.get("prior"),
            "sha256": dex_sha256({"laws": list(part["laws"].values())})}


def study_campaigns(repo, study: str) -> list[str]:
    from graph_scale_dynamics.operations.central_work import is_central
    from graph_scale_dynamics.operations.study_membership import all_of
    return [cid for cid in all_of(repo).for_study(study, ordered=True)
            if not is_central((repo.campaign(str(cid)) or {}).get("spec"))]


def own_part(repo, *, study: str, blobs: Path | None, science: dict, state: dict | None = None) -> dict:
    from graph_scale_dynamics.operations import study_seed
    from graph_scale_dynamics.reporting import study_tables as T
    sha = science.get("sha256")
    name = f"study {study}'s folder"
    campaigns = study_campaigns(repo, study)
    read = campaigns
    points: dict = {}
    part(f"the rungs of {len(campaigns)} campaigns")
    rung_rows = list(T.rung_rows(repo, read, points))
    part("the laws")
    laws: dict[str, dict] = {}
    specs: dict[str, dict] = {}
    own_codes: dict[str, tuple[str, str]] = {}
    from graph_scale_dynamics.operations import behaviour_list
    listed = set(behaviour_list.campaigns(repo))
    for row in T.law_rows(repo, campaigns, points):
        law, spec = str(row["candidate_id"]), _dict(row.get("spec"))
        if spec:
            specs.setdefault(law, spec)
        if row.get("graph") is not None and row.get("code"):
            own_codes.setdefault(law, (str(row["code"]), str(row.get("campaign_id"))))
        score = int(_dict(row.get("law_score")).get("score") or 0)
        if spec and (score > 0 or str(row.get("campaign_id")) in listed):
            entry = laws.setdefault(law, _entry(law, spec))
            _add_seen(entry, _seen(name, study, row.get("code"), score, row.get("top_n"), sha, row.get("campaign_id")))
    for record in study_seed.records(state):
        if not study_seed.selected(record):
            continue
        for law, earlier in (record.get("laws") or {}).items():
            spec = specs.get(str(law))
            if not spec:
                continue
            entry = laws.setdefault(str(law), _entry(str(law), spec))
            _add_seen(entry, _seen(str(record.get("bundle") or ""), record.get("study"), earlier.get("code"),
                                   earlier.get("score"), None, record.get("science")))
        for law in record.get("laws_only") or []:
            spec = specs.get(str(law))
            if spec:
                entry = laws.setdefault(str(law), _entry(str(law), spec))
                _add_seen(entry, _seen(str(record.get("bundle") or ""), record.get("study"),
                                       (record.get("codes") or {}).get(str(law)), None, None, record.get("science")))
    from graph_scale_dynamics.operations import zone_search
    for held in [z["central"] for z in zone_search.zones(state) if z.get("central")] + list((state or {}).get("central")
                                                                                            or []):
        spec = specs.get(str(held.get("law")))
        if spec:
            entry = laws.setdefault(str(held["law"]), _entry(str(held["law"]), spec))
            _add_seen(entry, _seen(name, study, held.get("label"), None, None, sha, held.get("of")))
    from graph_scale_dynamics.operations import register
    for law, entry in laws.items():
        if law in own_codes and register.hashed_only(entry["codes"]):
            code, campaign = own_codes[law]
            _add_seen(entry, _seen(name, study, code, None, None, sha, campaign))
    from graph_scale_dynamics.operations import hosts as H
    folder = folder_id(repo)
    seen_hosts = H.history(repo)
    part(f"where the runs of {len(laws)} laws ran")
    finished = _finished(repo, read, set(laws)) if seen_hosts and laws else {}
    chains = []
    executions: dict[str, dict] = {}
    runs: dict[str, str] = {}
    if blobs is not None and Path(blobs).is_dir() and laws:
        from graph_scale_dynamics.operations import zone_bench
        runs, executions = zone_bench.executions_of(repo, read, set(laws))
    part(f"the evidence of the runs of {len(laws)} laws read")
    kept = kept_by_the_last_write(science)
    if blobs is not None and Path(blobs).is_dir() and laws:
        from graph_scale_dynamics.artifact_store.blobstore import BlobStore
        from graph_scale_dynamics.operations.graph_keep import names_of
        named = names_of(blobs)
        rows = [row for row in T.chain_rows(repo, read, BlobStore(Path(blobs)), laws=set(laws),
                                            **({"kept": kept} if kept is not None else {}))
                if row.get("candidate_id") is not None]
        chains = [dict(_chain(row, str(row["candidate_id"]), name, sha, study), folder=folder,
                       host=H.at(seen_hosts, finished.get(str(row.get("job_id")))),
                       **({"run": runs[str(row.get("job_id"))]} if str(row.get("job_id")) in runs else {}),
                       **({"final_graph": named[(str(row.get("job_id")), str(row.get("chain")))]}
                          if (str(row.get("job_id")), str(row.get("chain"))) in named else {}))
                  for row in rows]
        if kept is not None:
            kept.only(written_jobs(rows))
    part(f"what the probes read of {len(laws)} laws")
    from graph_scale_dynamics.operations import dex_claims
    filled = dex_claims.FILLED[0]
    if kept is not None:
        kept.restored(dex_claims.restore(repo, kept.probes))
    for law, found in _probes_from(repo, campaigns, set(laws)).items():
        laws[law]["claim"] = {"probes_from": found}
    if kept is not None:
        kept.probes = dex_claims.kept_of(repo)
        kept.save()
    if dex_claims.FILLED[0] != filled:
        rung_rows = list(T.rung_rows(repo, read, {}))
    part(f"each of {len(laws)} laws' class")
    from graph_scale_dynamics.observability import fingerprint as F
    from graph_scale_dynamics.operations import dex_groups
    read, classed = dex_groups.prints(repo), dex_groups.conditions(repo)
    for held in [z["central"] for z in zone_search.zones(state) if z.get("central")]:
        law, of = str(held.get("law")), held.get("of")
        if law in laws and of and (law not in read or law not in classed):
            found = dex_groups.chains_of(repo, str(of), law)
            if found and F.of_chains(found, F.AT_N) is not None:
                read.setdefault(law, F.of_chains(found, F.AT_N))
                mine = dex_groups.conditions_of(repo, str(of), law, F.AT_N, found)
                if mine is not None:
                    classed.setdefault(law, mine)
    for law, found in read.items():
        if law in laws:
            laws[law]["fingerprint"] = found
    from graph_scale_dynamics.observability import schemes as S
    for law, found in classed.items():
        if law in laws:
            laws[law]["conditions"] = found
            laws[law]["scores"] = {"makes": S.of("scorer", "makes")({"conditions": found}),
                                   "scheme": found.get("scheme") or S.DEFAULT}
    rungs = [dict(_rung(row, str(row["candidate_id"]), name, sha, study), folder=folder) for row in rung_rows
             if str(row["candidate_id"]) in laws]
    regions = _regions_of({"regions": (state or {}).get("regions") or []}, study, set(laws), name)
    lucky = [{"law": str(e["law"]), "label": e.get("label"), "campaign": e.get("of"), "kind": e.get("kind"),
              "why": e.get("why"), "study": study, "source": name, "spec": specs[str(e["law"])]}
             for e in (state or {}).get("done") or [] if e.get("stage") == "unconfirmed" and not e.get("seeded")
             and specs.get(str(e.get("law")))]
    return {"name": name, "kind": OWN, "study": study, "made_utc": utc_now(), "science": science, "laws": laws,
            "folder": folder,
            "regions": regions, "lucky": lucky, "chains": chains, "rungs": rungs, "hosts": H.table(seen_hosts),
            "executions": executions,
            "sources": [{"name": name, "kind": OWN, "study": study, "made_utc": utc_now(), "science": sha,
                         "laws": len(laws)}]}


def kept_by_the_last_write(science: dict | None):
    root = getattr(_PARTS, "root", None)
    if root is None:
        return None
    from graph_scale_dynamics.operations import dex_kept
    found = dex_kept.opened(root, build=getattr(_PARTS, "build", None), science=(science or {}).get("sha256"))
    _PARTS.kept = found
    return found


def folder_id(repo) -> str | None:
    getter = getattr(repo, "research_instance_id", None)
    try:
        found = getter() if callable(getter) else None
    except Exception:  # noqa: BLE001
        found = None
    return str(found) if found else None


def _finished(repo, campaigns: list[str], laws: set[str]) -> dict[str, str]:
    if not campaigns or not laws:
        return {}
    among, held = ",".join("?" for _ in campaigns), sorted(laws)
    out: dict[str, str] = {}
    for row in repo.conn.execute(
            "SELECT a.job_id AS job_id, MAX(a.finished_utc) AS at FROM attempts a JOIN jobs j ON j.job_id=a.job_id "
            f"WHERE j.campaign_id IN ({among}) AND j.candidate_id IN ({','.join('?' for _ in held)}) "
            "AND j.kind='simulate' AND j.status='done' GROUP BY a.job_id", (*campaigns, *held)).fetchall():
        if row["at"]:
            out[str(row["job_id"])] = str(row["at"])
    return out


def _probes_from(repo, campaigns: list[str], laws: set[str]) -> dict[str, dict]:
    from graph_scale_dynamics.operations import dex_claims
    if not campaigns or not laws:
        return {}
    held = sorted(laws)
    found: dict[str, list[dict]] = {}
    for row in repo.conn.execute(
            f"SELECT campaign_id, candidate_id FROM campaign_candidates WHERE campaign_id IN "
            f"({','.join('?' for _ in campaigns)}) AND candidate_id IN ({','.join('?' for _ in held)})",
            (*campaigns, *held)).fetchall():
        found.setdefault(str(row["candidate_id"]), []).append(
            dex_claims.probes_of_law(repo, str(row["campaign_id"]), str(row["candidate_id"])))
    return {law: merged for law, blocks in found.items() if (merged := dex_claims.merged_probes(blocks))}


def imported_parts(state: dict | None, import_folder: Path | None) -> list[dict]:
    from graph_scale_dynamics.operations import imports, study_seed
    if import_folder is None or not Path(import_folder).is_dir():
        return []
    wanted = {str(r.get("bundle")) for r in study_seed.records(state) if study_seed.selected(r)}
    out = []
    for path in sorted(Path(import_folder).iterdir(), key=lambda p: p.name):
        if imports.is_bundle(path) and name_of(path) in wanted:
            try:
                out.append(read_in(path))
            except (OSError, ValueError, KeyError):
                continue
    return out


def read_in(path) -> dict:
    from graph_scale_dynamics.operations import prior
    return prior.kept_apart(read_part(path))


def of_folder(repo, *, blobs: Path | None, import_folder: Path | None, build=None) -> dict:
    return of_folder_and_export(repo, blobs=blobs, import_folder=import_folder, build=build)[0]


def of_folder_and_export(repo, *, blobs: Path | None, import_folder: Path | None, build=None) -> tuple[dict, dict]:
    from graph_scale_dynamics.operations import dex_export, focus, heal, prior, register
    from graph_scale_dynamics.reporting import science_contract
    state = focus.load(repo)
    study = str((state or {}).get("study") or "")
    if not study:
        found = focus.studies(repo)
        study = str(found[0]["study"]) if len(found) == 1 else ""
    if not study:
        raise ValueError("this folder holds no single study to write a dex of")
    science = science_contract.science()[0]
    own = own_part(repo, study=study, blobs=blobs, science=science, state=state)
    part("the dexes read in")
    parts = imported_parts(state, import_folder)
    part(f"{len(own['chains'])} chains run here checked against the record")
    from graph_scale_dynamics.operations.graph_keep import held_now
    archived = held_now(blobs) if blobs is not None else None
    made_by = {"study": study, "build": build, "folder": own["name"], "folder_id": own.get("folder"),
               "host": register.host_here(), **({"graph_archive": archived} if archived else {})}
    checks = verify([row for part in parts for row in part.get("chains") or []], own["chains"], by=own["name"],
                     science=science.get("sha256"))
    part("the register assembled")
    full = _assembled(repo, parts, own, state, science, made_by, checks)
    full["central"] = central_of(full, blobs, parts)
    part("the dexes read in healed")
    heals = healed_at_write(state, import_folder, own, repo)
    part("what is written out chosen")
    if heals:
        full["heals"] = heals
    differ = sorted(set(dex_export.differing(state, checks)) | {law for log in heals for law in log["denied"]})
    keep = dex_export.verified_laws(full, state, checks) - set(differ)
    kept = [dex_export.kept_part(part, keep) for part in parts]
    own_kept = dex_export.kept_own(own, keep)
    denied = {law for log in heals for law in log["denied"]}
    if denied:
        own_kept = dex_export.kept_part(own_kept, {str(law) for law in own_kept.get("laws") or {}} - denied)
    cannot = (((state or {}).get("cannot_run") or {}).get("laws")) or {}
    gone = dex_export.held_back(parts + [own], kept + [own_kept], differ,
                                {str(law): f"cannot run here: {why}" for law, why in cannot.items()})
    if not gone["laws"] and not gone["chains"] and not gone["rungs"] and not gone["zones"]:
        exported = dict(full)
    else:
        exported = _assembled(repo, kept, own_kept, state, science, made_by, checks, before=parts)
    exported["central"] = full["central"]
    kept_prior = prior.total(parts)
    if kept_prior:
        gone["prior"] = kept_prior
    under = (exported.get("register") or {}).get("under_seeds")
    if under:
        gone["under_seeds"] = under
    cut = (exported.get("register") or {}).get("cut_short")
    if cut:
        gone["cut_short"] = cut
    exported["held_back"] = gone
    if heals:
        exported["heals"] = heals
    exported["changes"] = dict(exported.get("changes") or {},
                               words=list((exported.get("changes") or {}).get("words") or [])
                               + dex_export.words(gone) + prior.words(kept_prior)
                               + [heal.write_words(log) for log in heals])
    return full, exported


def central_of(document: dict, blobs, parts: list[dict] | None = None) -> dict:
    from graph_scale_dynamics.artifact_store import central_store as CS
    from graph_scale_dynamics.observability import central_held as CH
    carried: dict = {}
    rows: list[dict] = []
    for one in parts or []:
        for key, held in CH.carried_by(one).items():
            CH.merged(carried.setdefault(key, {}), held)
        rows.extend((one.get("central") or {}).get("readings") or [])
    try:
        store = CS.CentralStore(CS.root_of(blobs)) if blobs is not None else None
        return CH.of_dex(document, store=store, carried=carried, carried_rows=rows)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return {"contract": CH.CONTRACT, "error": f"{type(exc).__name__}: {exc}"[:300]}


def read_in_bounds(repo, state: dict | None) -> tuple[int | None, int | None, set[str] | None]:
    from graph_scale_dynamics.operations import dex_check, dex_level, study_seed
    home = study_seed.campaign_of(state) if state else None
    if repo is None or home is None or not callable(getattr(repo, "campaign", None)):
        return None, None, None
    _sizes, level, seeds = dex_check.level_of(dex_level.spec_of(repo, home))
    lister = getattr(repo, "candidates", None)
    from graph_scale_dynamics.domain.model import TERMINAL_CANDIDATE_STATES
    ended = ({str(row["candidate_id"]) for row in lister(str(home))
              if str(row.get("state")) in TERMINAL_CANDIDATE_STATES}
             if callable(lister) else None)
    return (int(level) if level else None), (int(seeds) if seeds else None), ended


def healed_at_write(state: dict | None, import_folder: Path | None, own: dict, repo=None) -> list[dict]:
    from graph_scale_dynamics.operations import dex_check, heal, register
    if import_folder is None or not Path(import_folder).is_dir():
        return []
    level, seeds, ended = read_in_bounds(repo, state)
    out = []
    for bundle, mode in register.modes(state).items():
        path = dex_check.path_of(Path(import_folder), bundle) if mode == register.PRIOR else None
        if path is None:
            continue
        try:
            record = read_part(path)
        except (OSError, ValueError, KeyError):
            continue
        out.append(dict(heal.at_write(record, own, level=level, seeds=seeds, ended=ended), at=utc_now()))
    return out


def _assembled(repo, parts: list[dict], own: dict, state: dict | None, science: dict, made_by: dict,
               checks: dict[str, dict], *, before: list[dict] | None = None) -> dict:
    from graph_scale_dynamics.operations import dex_groups, register
    dex = merge(parts + [own], science=science, made_by=dict(made_by))
    for entry in dex["laws"]:
        check = checks.get(entry["law"])
        if check is not None:
            check = dict(check, **({"folder": own["folder"]} if own.get("folder") else {}))
            entry["verified"] = [v for v in entry["verified"]
                                 if not register.here_by(v, own["name"], own.get("folder"))] + [check]
    from graph_scale_dynamics.operations import dex_changes
    dex["changes"] = dex_changes.between(dex_changes.view_of_parts(parts if before is None else before),
                                         dex_changes.view(dex))
    central = (state or {}).get("universality") or {}
    dex["classes"] = {"found": ((state or {}).get(dex_groups.STATE) or {}).get("found"),
                      "central": {key: central.get(key) for key in ("contract", "said", "classes", "laws", "at")
                                  if central.get(key) is not None} or None}
    from graph_scale_dynamics.observability import schemes as S
    from graph_scale_dynamics.operations import names, retired
    dex[names.KEY] = names.load(repo)
    dex["changes"]["words"] = [*dex["changes"]["words"], *retired.words(retired.mark(dex, state), parts)]
    with_trails(dex)
    with_decisions(dex, state)
    dex["register"] = register.of(dex, state, dex.get("zones_read_in"))
    return with_classes(dex, scheme=S.here(repo))


TRAIL_CONTRACT = "gsd-law-trail-1"
CLASS_TABLE_CONTRACT = "gsd-class-table-2"
NOT_CLASSED = "not classed"
TAGS = "tags"
SHOWN_TAGS = 24
TAGS_RULE = ("beside each law's class, never in its key: what each start's word holds at the size the class is read at, "
             "as `start: tag` (research/richer_words.py): a dark start by why, a line on pieces or on a giant, every start's "
             "shape from its curvature; a class's row counts its members' tags")
CLASS_RULE = ("a class is a law's eight settled words: what each start reaches at N=4,096 and still reaches at "
              "N=16,384, read by the folder's class reading or, where it did not read the law, from the law's own "
              "recorded readings at those sizes; its number is the one the names' registry first gave those words; a "
              "law not read at both sizes from every start is not classed, and a law with a start that was not read there "
              "(refused or unread) waits: it has no class of its own")


def trail_of(rows) -> dict:
    sizes: dict[int, dict] = {}
    for row in rows or []:
        n = int(row.get("n") or 0)
        if not n or not row.get("ran"):
            continue
        held = sizes.setdefault(n, {"seeds": set(), "certified": set(), "refused": {}, "unjudged": set(),
                                    "utc": [], "sources": set()})
        seed = (str(row.get("source") or ""), str(row.get("folder") or ""), row.get("seed"), row.get("replicate"))
        held["seeds"].add(seed)
        if row.get("certified") is True:
            held["certified"].add(seed)
        elif row.get("certified") is False or row.get("refused"):
            held["refused"].setdefault(str(row.get("refused") or "refused"), set()).add(seed)
        else:
            held["unjudged"].add(seed)
        if row.get("recorded_utc"):
            held["utc"].append(str(row["recorded_utc"]))
        if row.get("source"):
            held["sources"].add(str(row["source"]))
    return {"contract": TRAIL_CONTRACT, "sizes": {str(n): {
        "seeds": len(held["seeds"]), "certified": len(held["certified"]),
        "refused": {why: len(seeds) for why, seeds in sorted(held["refused"].items())},
        "unjudged": len(held["unjudged"] - held["certified"]),
        "first_utc": min(held["utc"]) if held["utc"] else None, "last_utc": max(held["utc"]) if held["utc"] else None,
        "sources": sorted(held["sources"])} for n, held in sorted(sizes.items())}}


def with_trails(dex: dict) -> dict:
    by_law: dict[str, list[dict]] = {}
    for row in dex.get("chains") or []:
        by_law.setdefault(str(row.get("law")), []).append(row)
    for entry in dex.get("laws") or []:
        entry["trail"] = trail_of(by_law.get(str(entry["law"])) or [])
    return dex


KEPT, HEALED, INVALIDATED, RERUN, OWED, READ_HERE = "kept", "healed", "invalidated", "run again", "owed", "read here"
DECIDED = {"confirmed": KEPT, "read": HEALED, "denied": INVALIDATED, "unmatched": RERUN, "carried": KEPT}
DECISION_RULE = ("a reading read in is kept where its runs here are the record's to the bit, or where the folder took "
                 "the dex as recorded and did not run it again (carried), healed where it carried no verdict and a run "
                 "here read it again (the reading here replaces it), invalidated where a run here at the record's own "
                 "length differs from it, run again where the record holds no chain to compare, and owed until its law "
                 "has read here; a hand-fed law carries no reading of its own, and its runs here are its reading (read "
                 "here)")


def with_decisions(dex: dict, state: dict | None) -> dict:
    from graph_scale_dynamics.operations import dex_check, register, study_seed
    checked = ((state or {}).get(dex_check.STATE) or {}).get("laws") or {}
    taken = register.modes(state or {})
    records = [r for r in study_seed.records(state) if study_seed.selected(r)]
    read_in = {str(law): str(record.get("bundle")) for record in records
               for law in [*(record.get("laws") or {}), *(record.get("laws_only") or {})]}
    for entry in dex.get("laws") or []:
        law = str(entry["law"])
        if law not in read_in:
            continue
        check = checked.get(law) or {}
        verdict = check.get("verdict")
        trail = entry.setdefault("trail", {"contract": TRAIL_CONTRACT, "sizes": {}})
        decision = READ_HERE if check.get("hand_fed") and verdict == "read" else DECIDED.get(str(verdict), OWED)
        trail["read_again"] = {"record": read_in[law], "decision": decision,
                               "verdict": verdict, "agree": check.get("agree"), "differ": check.get("differ"),
                               "sizes": check.get("sizes"),
                               "prior": bool(check.get("prior")) or taken.get(read_in[law]) == register.PRIOR,
                               "rule": DECISION_RULE}
    return dex


def conditions_of(dex: dict, *, scheme: str | None = None, held: dict | None = None) -> dict[str, dict]:
    from graph_scale_dynamics.operations import dex_groups
    read = dex_groups.read_from_readings(dex.get("rungs") or [],
                                         {str(entry["law"]): entry.get("spec") for entry in dex.get("laws") or []},
                                         scheme)
    return conditions_held(registered(dex) if held is None else held, read)


def with_classes(dex: dict, *, scheme: str | None = None) -> dict:
    from graph_scale_dynamics.operations import names
    from graph_scale_dynamics.research import richer_words
    held = registered(dex)
    registry = dex.get(names.KEY) if isinstance(dex.get(names.KEY), dict) else names.empty()
    dex[names.KEY] = registry
    conditions = conditions_of(dex, scheme=scheme, held=held)
    now = classes_now(held, registry, conditions)
    table = with_centres(class_table(held, now["found"], now["numbers"], conditions),
                         {str(entry["law"]): entry.get("spec") for entry in dex.get("laws") or []})
    dex["classes"] = dict(dex.get("classes") or {}, **now, table=table)
    joined = {str(row["number"]): row for row in table["classes"]}
    by = str((dex.get("made_by") or {}).get("folder") or (dex.get("made_by") or {}).get("study") or "")
    laws_of = {str(entry["law"]): entry for entry in dex.get("laws") or []}
    for zone in held.get("zones") or []:
        for law, entry in (zone.get("laws") or {}).items():
            number = now["numbers"].get(str(law))
            words = None if number is None else joined[str(number)]["words"]
            history = [dict(one) for one in (laws_of.get(str(law)) or {}).get("classes") or entry.get("classes") or []]
            last = (history[-1].get("number"), history[-1].get("words")) if history else (None, None)
            if (history and last != (number, words)) or (not history and number is not None):
                history.append({"number": number, "name": NOT_CLASSED if number is None else f"C{int(number)}",
                                "words": words, "since": dex.get("made_utc"), "by": by})
            if history:
                entry["classes"] = history
                if str(law) in laws_of:
                    laws_of[str(law)]["classes"] = history
            tags = richer_words.searchable(richer_words.of_conditions(conditions.get(str(law))))
            entry[TAGS] = tags
            if str(law) in laws_of:
                laws_of[str(law)][TAGS] = tags
    return dex


def conditions_held(held: dict, read: dict[str, dict] | None = None) -> dict[str, dict]:
    conditions = {str(law): entry["conditions"] for zone in held.get("zones") or []
                  for law, entry in (zone.get("laws") or {}).items() if isinstance(entry.get("conditions"), dict)}
    for law, found in sorted((read or {}).items()):
        conditions.setdefault(str(law), found)
    return conditions


def class_table(held: dict, found: dict, numbers: dict[str, int], conditions: dict[str, dict]) -> dict:
    from graph_scale_dynamics.classes import reader as R
    from graph_scale_dynamics.observability import conditions as C
    from graph_scale_dynamics.research import richer_words
    zone_of = {str(law): zone for zone in held.get("zones") or [] for law in (zone.get("laws") or {})}
    named = {str(number): name for number, name in (found.get("zone_class") or {}).items()}
    said = {entry["name"]: entry["said"] for entry in found.get("classes") or []}
    rows: dict[int, dict] = {}
    for law, number in sorted(numbers.items(), key=lambda item: (int(item[1]), item[0])):
        row = rows.setdefault(int(number), {"number": int(number), "name": f"C{int(number)}",
                                            "words": dict(zip(C.ORDER, R.settled_words(conditions[law]), strict=True)),
                                            "members": [], "regions": [], "outcomes": [], "centre": None,
                                            "cores": {}, TAGS: {}})
        row["members"].append(law)
        for tag in richer_words.searchable(richer_words.of_conditions(conditions.get(law))):
            row[TAGS][tag] = row[TAGS].get(tag, 0) + 1
        zone = zone_of.get(law) or {}
        region = (zone.get("region") or {}).get("name")
        if region and region not in row["regions"]:
            row["regions"].append(region)
        for label, terms in ((zone.get("region") or {}).get("cores") or {}).items():
            row["cores"].setdefault(str(label), sorted(str(term) for term in terms or []))
        outcome = said.get(named.get(str(zone.get("zone"))) or "")
        if outcome and outcome not in row["outcomes"]:
            row["outcomes"].append(outcome)
    rest = sorted(law for law in zone_of if law not in numbers)
    waiting: dict[tuple, list[str]] = {}
    for law in rest:
        if len((conditions.get(law) or {}).get("starts") or {}) == len(C.ORDER):
            waiting.setdefault(R.settled_words(conditions[law]), []).append(law)
    held_back = {law for laws in waiting.values() for law in laws}
    rest = [law for law in rest if law not in held_back]
    return {"contract": CLASS_TABLE_CONTRACT, "rule": CLASS_RULE, "tags_rule": TAGS_RULE,
            "classes": [dict(row, laws=len(row["members"]), **{TAGS: dict(sorted(row[TAGS].items(), key=lambda kv: (-kv[1], kv[0])))})
                        for _number, row in sorted(rows.items())],
            "waiting": [{"words": dict(zip(C.ORDER, words, strict=True)), "members": laws}
                        for words, laws in sorted(waiting.items(), key=lambda item: (-len(item[1]), item[0]))],
            "not_classed": {"name": NOT_CLASSED, "laws": len(rest), "members": rest}}


CENTRE_RULE = ("a class's laws taken by their signature (terms, dynamics, parameters): in each, the centre is the law "
               "with the most others within the focus plan's confirm radius, then the nearest to the rest on average "
               "(the zone choice's rule), and its bounds each parameter's least and greatest over the class's laws; "
               "the class's centre is the centre of its largest signature")


def class_radius() -> float:
    from graph_scale_dynamics.operations import focus
    return float(focus.plan()["neighbourhood"]["confirm_radius"])


def class_groups(members, specs: dict[str, dict], radius: float) -> list[dict]:
    from graph_scale_dynamics.operations import zone_choice as Z
    from graph_scale_dynamics.research import neighbourhood as N
    from graph_scale_dynamics.research import perturb as P
    by_signature: dict[tuple, list[str]] = {}
    for law in sorted(str(member) for member in members):
        if isinstance(specs.get(law), dict):
            by_signature.setdefault(N.signature(specs[law]), []).append(law)
    out = []
    for laws in by_signature.values():
        centre = Z._centre(laws, {law: {"spec": specs[law]} for law in laws}, radius)
        spec = specs[centre["law"]]
        out.append({"centre": centre["law"], "laws": len(laws), "terms": Z.term_set(spec),
                    "dynamics": Z.dynamics_of(spec), "near": len(centre["near"]) + 1,
                    "mean": round(centre["mean"], 6), "widest": round(centre["widest"], 6),
                    "bounds": {P.label(path): [min(P.value_of(specs[law], path) for law in laws),
                                               max(P.value_of(specs[law], path) for law in laws)]
                               for path in P.parameters(spec)}})
    out.sort(key=lambda group: (-group["laws"], group["centre"]))
    return out


def with_centres(table: dict, specs: dict[str, dict], radius: float | None = None) -> dict:
    radius = class_radius() if radius is None else float(radius)
    for row in table.get("classes") or []:
        groups = class_groups(row.get("members") or [], specs, radius)
        row["centre"] = groups[0]["centre"] if groups else None
        row["groups"] = groups
    return dict(table, centre_rule=CENTRE_RULE, radius=radius)


SHOWN_GROUPS = 3


def compression_of(dex: dict) -> dict:
    from graph_scale_dynamics.research import compression
    return compression.of_dex(dex)


def doubling_of(dex: dict) -> dict:
    from graph_scale_dynamics.observability import doubling
    return doubling.of_dex(dex)


def early_gate_of(dex: dict) -> dict:
    from graph_scale_dynamics.research import early_gate
    return early_gate.of_dex(dex)


def heal_said(log: dict) -> dict:
    return {key: log.get(key) for key in ("record", "record_study", "folder", "seeds", "by_size", "law_verdicts",
                                          "differs_count", "zero_temperature_longer_here", "unread", "at")
            if log.get(key) is not None} | {"denied": len(log.get("denied") or [])}


def class_rows(dex: dict, *, most: int = SHOWN_GROUPS) -> dict:
    from graph_scale_dynamics.observability import central_held as CH
    table = (dex.get("classes") or {}).get("table") or {}
    codes = {str(entry.get("law")): (entry.get("codes") or [None])[0] for entry in dex.get("laws") or []}
    held = CH.by_law(dex.get("central"))
    rows = []
    for row in table.get("classes") or []:
        groups = [dict(group, code=codes.get(str(group.get("centre")))) for group in row.get("groups") or []]
        rows.append({"number": row.get("number"), "name": row.get("name"), "words": row.get("words") or {},
                     "laws": int(row.get("laws") or 0), "regions": list(row.get("regions") or []),
                     "outcomes": list(row.get("outcomes") or []), "centre": row.get("centre"),
                     "code": codes.get(str(row.get("centre"))), "signatures": len(groups), "groups": groups[:most],
                     "held": held.get(str(row.get("centre"))) or {},
                     TAGS: dict(list((row.get(TAGS) or {}).items())[:SHOWN_TAGS])})
    central = dex.get("central") or {}
    return {"contract": table.get("contract"), "rule": table.get("centre_rule"), "radius": table.get("radius"),
            "tags_rule": table.get("tags_rule"),
            "classes": rows, "not_classed": int((table.get("not_classed") or {}).get("laws") or 0),
            "required": [{key: need.get(key) for key in ("name", "sizes", "seeds", "version")}
                         for need in central.get("requirements") or []],
            "held_counts": central.get("counts") or {}, "held_said": CH.SAID, "held_error": central.get("error")}


def classes_now(held: dict, registry: dict | None, conditions: dict[str, dict] | None = None) -> dict:
    from graph_scale_dynamics.classes import reader
    from graph_scale_dynamics.operations import universality as U
    zones = [{"number": zone.get("zone"), "laws": list((zone.get("laws") or {}).keys()), "terms": zone.get("terms")}
             for zone in held.get("zones") or []]
    if conditions is None:
        conditions = conditions_held(held)
    raw = folder_table()
    table = json.loads(raw) if raw else None
    from graph_scale_dynamics.operations import names
    return {"found": U.found(zones, conditions, registry), "read": reader.read(zones, conditions, table),
            "numbers": names.numbered_laws(registry, conditions) if isinstance(registry, dict) else {}}


WATCHED = (("mapped", "zone", "mapped"), ("pushes", "push", "ended"), ("classes", "class", "added"),
           ("confirmed", "law", "of the dex verified here"), ("verified", "zone", "verified here"),
           ("hits", "lucky hit", "listed"))


def held_now(state: dict | None) -> dict:
    from graph_scale_dynamics.operations import dex_groups, register, zone_search
    state = state or {}
    groups = state.get(dex_groups.STATE) or {}
    found = (groups.get("found") or {}).get("counts") or {}
    noted = (register.held(state).get("verified") or {})
    return {"regions": len(state.get("regions") or []),
            "mapped": sum(1 for zone in zone_search.zones(state) if zone.get("stage") == "mapped"),
            "pushes": len(state.get("pushed_done") or []),
            "classes": len(groups.get("classes") or []) + int(found.get("classes") or 0)
                       + len((state.get("universality") or {}).get("classes") or []),
            "confirmed": int(((state.get("dex_check") or {}).get("counts") or {}).get("confirmed") or 0),
            "verified": sum(1 for entry in noted.values() if entry.get("here")),
            "hits": len(state.get("hits") or [])}


_PARTS = threading.local()


def part(name: str) -> None:
    say = getattr(_PARTS, "say", None)
    if callable(say):
        say(str(name))


def _writing(repo, step: str | None, started: float, done: dict[str, float], *, by: dict | None = None,
             parts: dict | None = None) -> None:
    from graph_scale_dynamics.operations import helper_program
    setter = getattr(repo, "set_flag", None)
    if not callable(setter):
        return
    names = [key for key, _ in WRITE_STEPS]
    try:
        setter(WRITING, "" if step is None else json.dumps(
            {"step": step, "index": names.index(step) + 1, "of": len(names), "words": dict(WRITE_STEPS)[step],
             "started": started, "utc": utc_now(), "done": done, **(by or helper_program.mark()),
             **({"part": parts["now"], "parts": parts["took"], "parts_done": len(parts["took"]),
                 "parts_of": OWN_PARTS} if parts and parts.get("now") else {})},
            sort_keys=True))
    except Exception:  # noqa: BLE001
        return


def writing(repo) -> dict | None:
    getter = getattr(repo, "get_flag", None)
    raw = getter(WRITING, "") if callable(getter) else ""
    try:
        return json.loads(raw) if raw else None
    except ValueError:
        return None


def writing_now(repo, *, now: float | None = None) -> dict | None:
    from graph_scale_dynamics.operations import helper_program
    found = writing(repo)
    if not found or helper_program.gone(found):
        return None
    clock = time.time() if now is None else float(now)
    return found if clock - float(found.get("started") or 0.0) < WRITING_STALE_SECONDS else None


def ended_unfinished(repo) -> dict | None:
    from graph_scale_dynamics.operations import helper_program
    found = writing(repo)
    if not found or not helper_program.gone(found):
        return None
    where = f"step {found.get('index')} of {found.get('of')}" + (f", {found['part']}" if found.get("part") else "")
    if helper_program.names_no_process(found):
        return {"at": float(found.get("started") or 0.0), "no_process": True,
                "why": f"a write claimed at {where} named no process (a claim from before a dex was written in a "
                       f"process of its own), so nothing could end it: set aside, never finished"}
    return {"at": float(found.get("started") or 0.0), "why": f"the write stopped at {where}, its process "
                                                              f"(pid {found.get('pid')}) gone before it finished"}


def claim_writing(repo, by: dict | None = None) -> None:
    _writing(repo, "own", time.time(), {}, by=by)
    setter = getattr(repo, "set_flag", None)
    if callable(setter):
        setter(WRITE_FAILED, "")


def write_failed(repo) -> dict | None:
    getter = getattr(repo, "get_flag", None)
    raw = getter(WRITE_FAILED, "") if callable(getter) else ""
    try:
        said = json.loads(raw) if raw else None
    except ValueError:
        said = None
    unfinished = ended_unfinished(repo)
    if unfinished is not None and (not isinstance(said, dict) or float(said.get("at") or 0) < unfinished["at"]):
        return unfinished
    return said


def write_folder(repo, root: Path, *, blobs: Path | None, build=None, why: str | None = None) -> Path:
    root = Path(root)
    started, done, mark = time.time(), {}, [time.monotonic()]
    parts: dict = {"now": None, "took": {}, "since": time.monotonic(), "step": "own"}

    def step(name: str | None, finished: str | None = None) -> None:
        now = time.monotonic()
        if finished is not None:
            done[finished] = round(now - mark[0], 2)
        if parts["now"] is not None:
            parts["took"][parts["now"]] = round(now - parts["since"], 2)
        mark[0] = now
        parts.update(now=None, step=name)
        _writing(repo, name, started, dict(done))

    def said(name: str) -> None:
        now = time.monotonic()
        if parts["now"] is not None:
            parts["took"][parts["now"]] = round(now - parts["since"], 2)
        parts.update(now=name, since=now)
        if parts["step"] is not None:
            _writing(repo, parts["step"], started, dict(done), parts={"now": name, "took": dict(parts["took"])})

    step("own")
    _PARTS.say = said
    _PARTS.read = {}
    _PARTS.root, _PARTS.build, _PARTS.kept = root, build, None
    try:
        return _write_folder(repo, root, blobs=blobs, build=build, why=why, step=step, done=done, took=parts["took"])
    finally:
        _PARTS.say = None
        _PARTS.read = None
        _PARTS.root, _PARTS.build, _PARTS.kept = None, None, None
        _writing(repo, None, started, done)


def _write_folder(repo, root: Path, *, blobs, build, why, step, done, took: dict | None = None) -> Path:
    from graph_scale_dynamics.operations import focus, imports
    state = focus.load(repo)
    full, dex = of_folder_and_export(repo, blobs=blobs, import_folder=root / imports.FOLDER, build=build)
    step("archive", "own")
    took = dict(took or {})
    held = getattr(_PARTS, "kept", None)
    dex["took"] = {"own": done.get("own"), "parts": took, **({"kept": held.said()} if held is not None else {})}
    path = write(dex, root / FOLDER, str(dex["made_by"]["study"]))
    step("kept", "archive")
    from graph_scale_dynamics.operations import names
    names.save(repo, full[names.KEY])
    names.save(repo, dex[names.KEY])
    names.note_law_numbers(repo, (full.get("classes") or {}).get("numbers") or {})
    keep = getattr(repo, "put_study_state", None)
    if callable(keep) and isinstance((full.get("classes") or {}).get("read"), dict):
        from graph_scale_dynamics.classes import reader
        keep(reader.ROW, json.dumps(full["classes"]["read"], sort_keys=True, separators=(",", ":")))
        from graph_scale_dynamics.classes import pages
        pages.kept(repo, full)
    counts = document(dex)["counts"]
    from graph_scale_dynamics.operations import dex_history as DH
    getter = getattr(repo, "get_flag", None)
    try:
        before = json.loads(getter(HISTORY_FLAG, "") or "[]") if callable(getter) else []
    except ValueError:
        before = []
    written = DH.growth(before if isinstance(before, list) else [], counts, utc=utc_now(), path=path.name)
    repo.set_flag(HISTORY_FLAG, json.dumps(written, sort_keys=True))
    found_history = DH.tree(dex)
    from graph_scale_dynamics.operations import register, study_seed
    register.note_top(repo, document(full), state, study_seed.campaign_of(state) if state else None)
    gone = prune(root / FOLDER, str(dex["made_by"]["study"]), keep=path)
    repo.set_flag(FLAG, json.dumps({"at": time.time(), "utc": utc_now(), "path": str(path), "counts": counts,
                                    "why": why or "written on the Map page", **held_now(state),
                                    "changes": (dex.get("changes") or {}).get("words") or [],
                                    "check": dex["register"]["check"], "pruned": len(gone),
                                    "laws": sorted(str(e["law"])[:KEPT_ID] for e in dex["laws"]),
                                    "seeds": seeds_read(repo), "steps": dict(done), "parts": took,
                                    "held_back": held_said(dex.get("held_back")), "since": DH.since(written),
                                    "class_table": class_rows(dex), "compression": compression_of(dex),
                                    "early_gate": early_gate_of(dex), "doubling": doubling_of(dex),
                                    "heals": [heal_said(log) for log in full.get("heals") or []],
                                    "classes_in_order": DH.classes_in_order(found_history)}, sort_keys=True))
    step(None, "kept")
    return path


def held_said(held: dict | None) -> dict:
    found = dict(held or {})
    if isinstance(found.get("held"), list):
        found["held"] = [{key: value for key, value in one.items() if key != "spec"}
                         for one in found["held"][:HELD_SHOWN] if isinstance(one, dict)]
    return found


def stamp_of(path: Path) -> tuple[int, ...] | None:
    found = clock.utc_of_name(name_of(path))
    return (found.year, found.month, found.day, found.hour, found.minute, found.second) if found else None


def kept_of(stamps: list[tuple[int, ...]]) -> set[tuple[int, ...]]:
    newest_first = sorted(stamps, reverse=True)
    keep: set[tuple[int, ...]] = set()
    for width, most, before_the_newest in ((4, KEPT_HOURLY, False), (3, KEPT_DAILY, False), (2, KEPT_MONTHLY, True)):
        seen: list[tuple[int, ...]] = []
        newest = newest_first[0][:width] if newest_first and before_the_newest else None
        for stamp in newest_first:
            if stamp[:width] == newest or stamp[:width] in seen:
                continue
            if len(seen) == most:
                break
            seen.append(stamp[:width])
            keep.add(stamp)
    return keep


def prune(folder: Path, label: str, *, keep: Path | None = None) -> list[Path]:
    folder = Path(folder)
    if not folder.is_dir():
        return []
    ours = {}
    for path in folder.iterdir():
        if path.is_file() and path.name.startswith(f"{PREFIX}{label}_") and path.name.endswith(".tar.zst"):
            stamp = stamp_of(path)
            if stamp is not None and name_of(path) == f"{PREFIX}{label}_" + STAMP.search(name_of(path)).group(0)[1:]:
                ours[path] = stamp
    held = kept_of(list(ours.values()))
    gone = [path for path, stamp in sorted(ours.items()) if stamp not in held and path != keep]
    for path in gone:
        path.unlink(missing_ok=True)
    return gone


def scoring_here(repo, study: str) -> set[str]:
    from graph_scale_dynamics.observability import score_board
    from graph_scale_dynamics.operations import focus
    out = set()
    for campaign_id in focus.own_campaigns(repo, str(study)):
        for law, score in (score_board.board(repo, campaign_id).get("scores") or {}).items():
            if int(score.get("score") or 0) > 0:
                out.add(str(law))
    return out


def seeds_read(repo) -> int:
    conn = getattr(repo, "conn", None)
    if conn is None:
        return 0
    try:
        row = conn.execute("SELECT COUNT(*) AS c FROM analysis_queue WHERE status='done'").fetchone()
    except Exception:  # noqa: BLE001
        return 0
    return int((row["c"] if row is not None else 0) or 0)


def long_seeds_read(repo, since_utc: str | None) -> list[dict]:
    from graph_scale_dynamics.operations.start_costs import _chains
    from graph_scale_dynamics.scaleflow import certified
    conn = getattr(repo, "conn", None)
    if conn is None or not since_utc:
        return []
    try:
        rows = conn.execute(
            "SELECT m.candidate_id AS law, m.n AS n, m.seed AS seed, m.metrics_json AS metrics, "
            "s.chains_json AS chains FROM measurements m JOIN seed_chains s ON s.campaign_id=m.campaign_id "
            "AND s.candidate_id=m.candidate_id AND s.n=m.n AND s.start=m.start AND s.seed=m.seed WHERE m.created_utc > ?",
            (str(since_utc),)).fetchall()
    except Exception:  # noqa: BLE001
        return []
    out = []
    for row in rows:
        seconds = sum(float(chain.get("seconds") or 0.0) for chain in _chains(row["chains"]))
        if seconds < LONG_SEED_SECONDS:
            continue
        try:
            metrics = json.loads(row["metrics"]) if isinstance(row["metrics"], str) else row["metrics"]
        except ValueError:
            continue
        if certified.seed(metrics)["certified"]:
            out.append({"law": str(row["law"]), "n": int(row["n"]), "seed": int(row["seed"]), "seconds": seconds})
    return out


def news(repo, state: dict, last: dict) -> str | None:
    known = set(last.get("laws") or [])
    new = {law[:KEPT_ID] for law in scoring_here(repo, str(state.get("study") or ""))} - known
    if new:
        return f"{len(new)} law{'' if len(new) == 1 else 's'} scoring here that the last dex does not hold"
    now = held_now(state)
    if now["regions"] > int(last.get("regions") or 0):
        more = now["regions"] - int(last.get("regions") or 0)
        return f"{more} zone{'' if more == 1 else 's'} mapped since the last dex"
    for key, what, did in WATCHED:
        more = now[key] - int(last.get(key) or 0)
        if more > 0:
            plural = "" if more == 1 else "es" if what.endswith("ss") else "s"
            return f"{more} {what}{plural} {did} since the last dex"
    return None


_LOOKED: dict[str, float] = {}


def written(repo) -> dict:
    try:
        found = json.loads(repo.get_flag(FLAG, "") or "null")
    except (TypeError, ValueError):
        return {}
    return found if isinstance(found, dict) else {}


def started(repo, root: Path, *, blobs: Path | None, why: str | None = None, **_kwargs) -> dict:
    from graph_scale_dynamics.operations import dex_writer
    from graph_scale_dynamics.db.connection import service_database_reference
    by = dex_writer.start(service_database_reference(repo.db_target), Path(root), blobs=blobs,
                          why=why or "written on the Dex page")
    claim_writing(repo, by)
    return by


def keep(repo, root: Path, *, blobs: Path | None, now: float | None = None, build=None, write=None):
    from graph_scale_dynamics.operations import focus
    write = write_folder if write is None else write
    state = focus.load(repo)
    if state is None:
        return None
    clock = time.time() if now is None else float(now)
    last = written(repo)
    if not last:
        if writing_now(repo, now=clock) is not None:
            return None
        return write(repo, root, blobs=blobs, build=build, why="the first of this folder")
    since = clock - float(last.get("at") or 0.0)
    if since < NEW_GAP_SECONDS or clock - _LOOKED.get(str(root), -1e18) < LOOK_SECONDS:
        return None
    if writing_now(repo, now=clock) is not None:
        return None
    _LOOKED[str(root)] = clock
    why = news(repo, state, last)
    if why is None:
        long = long_seeds_read(repo, last.get("utc"))
        if long:
            first = max(long, key=lambda seed: seed["seconds"])
            why = (f"{len(long)} seed{'' if len(long) == 1 else 's'} of an hour or more certified at rest and probed "
                   f"since the last (the longest {first['law'][:8]} at N={first['n']:,}, "
                   f"{first['seconds'] / 3600:.1f} h)")
    from graph_scale_dynamics.operations import register
    if why is None and focus.by_hand(state) and register.top_written_before(repo):
        why = "the Top page's rows were written by an earlier build, without each class's laws"
    if why is None and since >= EVERY_SECONDS:
        more = seeds_read(repo) - int(last.get("seeds") or 0)
        why = f"an hour since the last, {more} seed{'' if more == 1 else 's'} read since" if more > 0 else None
    return None if why is None else write(repo, root, blobs=blobs, build=build, why=why)


def is_dex_path(path: Path) -> bool:
    from graph_scale_dynamics.operations import hand_fed
    if path.name.startswith("."):
        return False
    if path.is_file():
        return (path.name.startswith(PREFIX) and path.name.endswith(ARCHIVE_ENDINGS)) or hand_fed.is_file(path)
    from graph_scale_dynamics.operations import dex3
    return path.is_dir() and ((path / NAME).is_file() or len(list(path.glob(f"*/{NAME}"))) == 1
                              or dex3.is_folder(path) or len([p for p in path.glob(f"*/{dex3.MANIFEST}")
                                                              if dex3.is_folder(p.parent)]) == 1)


def absorb(repo, import_folder: Path | None, *, steady: set[str] | None = None, studies: bool = False,
           again: set[str] = frozenset()) -> list[dict]:
    from graph_scale_dynamics.operations import dex_check, focus, hand_fed, imports, study_seed
    if import_folder is None or not Path(import_folder).is_dir():
        return []
    state = focus.load(repo)
    if state is None:
        return []
    known = {str(r.get("bundle")) for r in study_seed.records(state)} - set(again)
    one_at_a_time, read = dex_check.first(state), False
    done = []
    for path in sorted(Path(import_folder).iterdir(), key=lambda p: p.name):
        if not (is_dex_path(path) or (studies and imports.is_bundle(path))) or name_of(path) in known:
            continue
        if steady is not None and path.name not in steady:
            continue
        stamp = [path.stat().st_size, path.stat().st_mtime_ns]
        if _TRIED.get(str(path)) == stamp:
            continue
        a_dex = not (path.is_file() and hand_fed.is_file(path))
        if one_at_a_time and a_dex and (read or dex_check.in_hand(repo, state)):
            continue
        _TRIED[str(path)] = stamp
        try:
            done.append(study_seed.seed(repo, path))
            read = read or a_dex
        except ValueError as exc:
            done.append({"bundle": name_of(path), "refused": str(exc)[:300]})
    return done


__all__ = ["SHOWN_TAGS", "TAGS", "TAGS_RULE", "OWN_PARTS", "HELD_SHOWN", "held_said", "central_of", "CENTRE_RULE", "SHOWN_GROUPS", "WRITTEN_AS", "class_rows", "compression_of", "early_gate_of", "heal_said", "read_in_bounds", "CONTRACT", "CONTRACTS", "FOLDER", "LAWS_FIRST", "NAME", "READINGS", "TOP", "absorb",
           "class_groups", "class_radius", "document", "files", "folder_id", "healed_at_write", "held_now",
           "is_dex_path", "keep",
           "filled_again", "kept_of", "written_jobs", "level_of", "like", "merge", "news", "of_folder", "of_folder_and_export", "own_part",
           "part_of_bundle", "part_of_dex", "prune", "read_in", "read_part", "registered", "scoring_here", "seeding",
           "stamp_of", "standing", "verify", "with_centres", "write", "write_folder", "writing", "writing_now",
           "written", "part", "ended_unfinished", "started"]
