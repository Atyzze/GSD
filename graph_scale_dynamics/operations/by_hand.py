from __future__ import annotations

CONTRACT = "gsd-by-hand-1"
KEY = "by_hand"
WORDS = ("this study runs the laws its design lists and every law of the dex read in: it takes no zone, pushes no law and "
         "reads no central law by itself; a press on a law's page runs first")
CHECKING = "the dex read in is being checked: every law of it runs again, the laws of the design's list beside it"

MODE_NAMES = {"zone": "the dex run again", "blind": "the listed laws"}


def kept(state: dict | None) -> bool:
    from graph_scale_dynamics.operations import zone_search
    return bool(zone_search.planned(state, KEY, False))


def said(state: dict) -> str:
    from graph_scale_dynamics.operations import dex_check
    return "; ".join(one for one in (WORDS, dex_check.words(state)) if one)


def beside(state: dict | None) -> str:
    return "the list of the design" if kept(state) else "the blind draw"


__all__ = ["CHECKING", "CONTRACT", "KEY", "MODE_NAMES", "WORDS", "beside", "kept", "said"]
