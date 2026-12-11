from __future__ import annotations

from graph_scale_dynamics.db.repo import Repo
from graph_scale_dynamics.observability import selection_ladder
from graph_scale_dynamics.services.api import dashboard_limit

STUDY = "study"
def study_campaigns(repo) -> list[str]:
    from graph_scale_dynamics.operations.study_membership import budgeted_of
    return budgeted_of(repo).live_population()


def answer(repo, campaign: str) -> dict:
    ids = study_campaigns(repo) if str(campaign) == STUDY else [str(campaign)]
    found = selection_ladder.facts(repo, ids)
    return {"contract": selection_ladder.CONTRACT, "campaign": str(campaign), "campaigns": ids,
            "fields": list(selection_ladder.FIELDS), "facts": found, "ladder": selection_ladder.ladder(found)}


def get(handler, db_path: str, parts: list[str]) -> None:
    if len(parts) != 3:
        return handler._json({"error": "use /api/selection-ladder/<campaign id or study>"}, 404)
    try:
        def now():
            with Repo(db_path) as repo:
                return answer(repo, parts[2])
        handler._json(dashboard_limit.cached(handler, ("selection-ladder", db_path, parts[2]), now))
    except (dashboard_limit.Busy, dashboard_limit.Late) as why:
        dashboard_limit.refuse(handler, why)
    except Exception as exc:  # noqa: BLE001
        handler._json({"error": f"{type(exc).__name__}: {exc}"}, 500)


def hours(handler, db_path: str, parts: list[str]) -> None:
    from graph_scale_dynamics.observability import study_hours
    if len(parts) != 3:
        return handler._json({"error": "use /api/study-hours/<campaign id or study>"}, 404)
    try:
        def now():
            with Repo(db_path) as repo:
                ids = None if parts[2] == STUDY else [parts[2]]
                return study_hours.hours(repo, ids)
        handler._json(dashboard_limit.cached(handler, ("study-hours", db_path, parts[2]), now))
    except (dashboard_limit.Busy, dashboard_limit.Late) as why:
        dashboard_limit.refuse(handler, why)
    except Exception as exc:  # noqa: BLE001
        handler._json({"error": f"{type(exc).__name__}: {exc}"}, 500)


__all__ = ["STUDY", "answer", "get", "hours", "study_campaigns"]
