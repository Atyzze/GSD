#!/usr/bin/env python3
from __future__ import annotations

import argparse
import collections
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.research import richer_words as W  # noqa: E402

ZERO, FINITE, UNKNOWN = "zero temperature", "finite temperature", "temperature not recorded"
NAMED = 15


def temperature_of(spec: dict | None) -> str:
    from graph_scale_dynamics.dsl.dsl import dynamics_regime
    try:
        regime = dynamics_regime(spec or {})
    except (TypeError, ValueError, KeyError):
        return UNKNOWN
    return ZERO if regime == "zero_temperature" else FINITE if regime else UNKNOWN


def reading(bundle: Path) -> dict:
    from tools import behaviour_reading as T
    from tools import study_194_reading as R
    held = T.opened(Path(bundle))
    words: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    by_heat: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    moves: collections.Counter = collections.Counter()
    stays: collections.Counter = collections.Counter()
    laws = 0
    for law, by_n in sorted(held["by_law"].items()):
        found = W.by_size(by_n, held["specs"].get(law))
        if not found:
            continue
        laws += 1
        heat = temperature_of(held["specs"].get(law))
        top = found[max(found)]
        tags = W.of_conditions(top)
        for start, read in (top.get("starts") or {}).items():
            word = str(read.get("state"))
            for tag in tags.get(start) or [None]:
                words[word][tag or "nothing beside"] += 1
                by_heat[f"{word}, {tag or 'nothing beside'}"][heat] += 1
        for one in W.between_sizes(found):
            key = (one["from"], one["to"], one["word"] if one["side"] is None else f"{one['word']} {one['side']}")
            (moves if one["changed"] else stays)[key] += 1
    chains = list(R.table(Path(bundle), "chains"))
    between = [{"from": low, "to": high, "word": word, "starts": moves[(low, high, word)] + stays[(low, high, word)],
                "another_word_then": moves[(low, high, word)]}
               for (low, high, word) in sorted(set(moves) | set(stays))]
    return {"contract": W.CONTRACT, "bundle": Path(bundle).name, "said": W.SAID, "laws": laws,
            "at_the_largest": {word: dict(counts.most_common()) for word, counts in sorted(words.items())},
            "by_temperature": {key: dict(counts) for key, counts in sorted(by_heat.items())},
            "between_sizes": between, "twins": W.twins_by_edges(chains), "einstein": W.einstein_by_seed(chains)}


def lines(found: dict) -> list[str]:
    out = [f"{found['laws']:,} laws read at their largest size, each start's word with what it holds beside it (deciding nothing)"]
    for word, counts in found["at_the_largest"].items():
        out.append(f"  {word}: " + ", ".join(f"{tag} {count:,}" for tag, count in counts.items()))
    out.append("by temperature:")
    out += [f"  {key}: " + ", ".join(f"{heat} {count:,}" for heat, count in sorted(counts.items()))
            for key, counts in found["by_temperature"].items()]
    out.append("from size to size, a start's word against the next size's:")
    out += [f"  {one['from']:,} to {one['to']:,}, {one['word']}: {one['another_word_then']:,} of {one['starts']:,} another word"
            for one in found["between_sizes"] if one["starts"]]
    twins = found["twins"]
    out.append(f"the empty and random starts: {twins['apart']:,} of {twins['pairs']:,} laws and sizes end in ranges of edges that do not meet")
    span = found["einstein"]["span"]
    out.append("the Einstein ratio d_s d_w / 2 d_V, seed by seed, against the frozen lattices' span at each size: "
               + ", ".join(f"N={int(n):,} {low:.3f} to {high:.3f} ({count:,} chains)" for n, (low, high, count) in span.items()))
    outside = found["einstein"]["every_seed_outside"]
    out.append(f"  {len(outside):,} starts with every seed outside it" + (":" if outside else ""))
    out += [f"    {one['law'][:12]} N={one['n']:,} {one['start']}: {', '.join(f'{r:.3f}' for r in one['ratios'])}"
            for one in outside[:NAMED]]
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/richer_words.py: see docs/TOOLS.md")
    parser.add_argument("bundle", help="a study bundle's folder or its .tar.zst")
    parser.add_argument("--json", help="write the reading as JSON here")
    args = parser.parse_args(argv)
    found = reading(Path(args.bundle))
    if args.json:
        Path(args.json).write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    print("\n".join(lines(found)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
