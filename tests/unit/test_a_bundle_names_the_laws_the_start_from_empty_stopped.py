from __future__ import annotations

from tools.stopped_by_empty import found, lines


def _law(law: str, rule: str = "refused", n: int = 256) -> dict:
    return {"campaign_id": "4", "candidate_id": law, "decision": {"action": "stop", "rule": rule, "at_n": n}}


def _chains(law: str, n: int = 256, multiplier: int = 128, **starts) -> list[dict]:
    return [{"campaign_id": "4", "candidate_id": law, "n": n, "seed": seed, "chain": start, "sweeps_multiplier": multiplier,
             "refused_alone": said if said != "FULL" else None, "ended_at_cap": said == "FULL"}
            for start, by_seed in starts.items() for seed, said in enumerate(by_seed)]


def test_a_law_counts_where_empty_is_not_at_rest_and_another_start_is_on_every_seed():
    no, yes, one = ["AT_CEILING"] * 3, [None] * 3, [None, "AT_CEILING", None]
    laws = [_law(name) for name in ("saved", "full", "none", "empty fine")] + [_law("dense", rule="too_dense")]
    chains = (_chains("saved", empty=one, fcc=yes, bcc=one) + _chains("saved", n=64, empty=no, bcc=yes)
              + _chains("saved", multiplier=64, empty=yes, fcc=no) + _chains("full", empty=no, fcc=["FULL"] * 3)
              + _chains("none", empty=no, fcc=one) + _chains("empty fine", empty=["FULL"] * 3, fcc=no) + _chains("dense", empty=no, fcc=yes))
    read = found(laws, chains)
    assert (read["stopped"], read["by_empty"], read["by_n"]) == (4, 3, {256: 1})
    assert read["laws"] == [{"campaign_id": "4", "law": "saved", "n": 256, "starts_at_rest": ["fcc"]}], (
        "its longest run at the size it stopped at, the starts filled to the cap left out")
    said = lines(read)
    assert said[0].startswith("4 laws stopped at a size not at rest, 3 of them") and said[1] == "  saved of campaign 4 at N=256: fcc"
