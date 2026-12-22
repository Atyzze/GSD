from __future__ import annotations

import re

from graph_scale_dynamics.domain.campaign import CampaignDescriptor

CONTRACT = "gsd-law-code-2"
UNCLASSED = "C0"
_SHORT = re.compile(r"^(?:c(?P<number>\d+|\?)\s*)?(?P<head>[0-9a-f]{4})~(?P<middle>[0-9a-f]{8})~(?P<tail>[0-9a-f]{4})$")
_PARSE = re.compile(r"^(?:s(?P<study>[a-z0-9._]+?)-?)?c(?P<campaign>\d+)-?"
                    r"(?:g-?(?P<graph>\d+)|(?P<law>[0-9a-f]{6,64}))$")
_LABEL = re.compile(r"^C(?P<campaign>\d+)-(?:G(?P<graph>\d+)|(?P<law>[0-9a-f]{6,64}))$")
_LAW = re.compile(r"^[0-9a-f]{64}$")
_WHOLE = re.compile(r"^S(?P<study>[A-Za-z0-9._]+?)-?C(?P<campaign>\d+)-?(?:G(?P<graph>\d+)|(?P<law>[0-9a-f]{6,64}))$")


def code(study, campaign, graph=None, law=None) -> str:
    head = f"S{study}-" if study not in (None, "") else ""
    if graph is not None:
        return f"{head}C{campaign}-G{int(graph)}"
    return f"{head}C{campaign}-{str(law or '')[:8]}"


def short(law) -> str:
    text = str(law or "")
    if len(text) < 16:
        return text
    middle = (len(text) - 8) // 2
    return f"{text[:4]}~{text[middle:middle + 8]}~{text[-4:]}"


def name(law, number=None) -> str:
    return f"{UNCLASSED if number is None else f'C{int(number)}'} {short(law)}"


def named(text) -> dict | None:
    found = _SHORT.match(" ".join(str(text or "").split()).lower())
    if found is None:
        return None
    number = found["number"]
    return {"class": None if number in (None, "?", "0") else int(number), "head": found["head"],
            "middle": found["middle"], "tail": found["tail"]}


def names_law(text, law) -> bool:
    found = named(text)
    return found is not None and short(law) == f"{found['head']}~{found['middle']}~{found['tail']}"


def codes_of(repo) -> dict[str, str]:
    known: dict = {}
    out: dict[str, str] = {}
    for campaign in repo.all_campaigns():
        campaign_id = str(campaign["campaign_id"])
        study = study_of(repo, campaign_id, known)
        for law, graph in graphs(repo, campaign_id).items():
            out[code(study, campaign_id, graph, law)] = law
    return out


def codes_in(node) -> dict[str, str]:
    found: dict[str, str] = {}

    def walk(value, law=None) -> None:
        if isinstance(value, dict):
            here = str(value.get("law") or law or "")
            for field in ("label", "code"):
                text = value.get(field)
                if here and isinstance(text, str) and parse(text) is not None:
                    found.setdefault(text, here)
            for key, inner in value.items():
                whole = _LAW.match(str(key)) is not None
                if whole and isinstance(inner, str) and parse(inner) is not None:
                    found.setdefault(inner, str(key))
                walk(inner, str(key) if whole else None)
        elif isinstance(value, list):
            for inner in value:
                walk(inner)

    walk(node)
    return found


def parse(text) -> dict | None:
    found = _PARSE.match(re.sub(r"\s+", "", str(text or "")).lower())
    if found is None:
        return None
    return {"study": found["study"], "campaign": found["campaign"],
            "graph": None if found["graph"] is None else int(found["graph"]), "law": found["law"]}


def same(text, other) -> bool:
    a, b = parse(text), parse(other)
    if a is None or b is None or a["campaign"] != b["campaign"]:
        return False
    if a["study"] is not None and b["study"] is not None and a["study"] != b["study"]:
        return False
    if a["graph"] is not None or b["graph"] is not None:
        return a["graph"] == b["graph"]
    return bool(a["law"]) and bool(b["law"]) and (a["law"].startswith(b["law"]) or b["law"].startswith(a["law"]))


def upgraded(label, study) -> str | None:
    if label is None:
        return label
    found = _LABEL.match(str(label))
    if found is not None:
        return label if study in (None, "") else code(study, found["campaign"], found["graph"], found["law"])
    whole = _WHOLE.match(str(label))
    if whole is None:
        return label
    return code(whole["study"], whole["campaign"], whole["graph"], whole["law"])


def study_of(repo, campaign_id, known: dict | None = None):
    key = str(campaign_id)
    if known is not None and key in known:
        return known[key]
    campaign = repo.campaign(key) if callable(getattr(repo, "campaign", None)) else None
    study = CampaignDescriptor.from_row(campaign).label_study
    if known is not None:
        known[key] = study
    return study


def graphs(repo, campaign_id) -> dict[str, int]:
    return {str(row["candidate_id"]): int(row["g"]) for row in repo.conn.execute(
        "SELECT candidate_id, MIN(graph_ordinal) AS g FROM jobs WHERE campaign_id=? AND kind='simulate' "
        "AND graph_ordinal IS NOT NULL GROUP BY candidate_id", (str(campaign_id),)).fetchall()}


def of(repo, campaign_id, law, *, graph=None, known: dict | None = None) -> str:
    if graph is None:
        row = repo.conn.execute(
            "SELECT MIN(graph_ordinal) AS g FROM jobs WHERE campaign_id=? AND candidate_id=? AND kind='simulate' "
            "AND graph_ordinal IS NOT NULL", (str(campaign_id), str(law))).fetchone()
        graph = None if row is None or row["g"] is None else int(row["g"])
    return code(study_of(repo, campaign_id, known), campaign_id, graph, law)


__all__ = ["CONTRACT", "UNCLASSED", "code", "codes_in", "codes_of", "graphs", "name", "named", "names_law", "of", "parse", "same",
           "short", "study_of", "upgraded"]
