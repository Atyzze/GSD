import json
import subprocess
import sys
import tempfile
from pathlib import Path

import from_scratch

CROSSING = from_scratch.ENGINE[from_scratch.ENGINE.index("        } else if (links > 1) {"):from_scratch.ENGINE.index("        if ((double)t >= next * n)")]
MOVED = """        } else if (links) {
            int at = below(links), a = end_a[at], b = end_b[at], x = below(n), y = below(n - 1), squares;
            if (y >= x) y++;
            if (!LINKED(x, y)) {
                int before = squares_on[a][b];
                double change = cut(a, b);
                change += cost_to_join(x, y, &squares);
                if (chance() < exp(-beta * change)) { join(x, y, squares); energy += change; }
                else { squares_through(x, y, -1, &ignored); put_back(a, b, before); }
            }
        }
"""
CONTROLS = (
    ("as it is", {}, range(101, 113), 40_000_000),
    ("one link moved anywhere in place of two crossed", {"moved": True}, (101, 102), 40_000_000),
    ("no reward for squares", {"weights": (5, 0, 0)}, (201, 202), 3_000_000),
    ("twice as warm", {"beta": 2}, (201, 202), 3_000_000),
    ("zero temperature", {"beta": 1e6}, range(301, 321), 3_000_000),
)


def built(folder, moved):
    if not moved:
        return from_scratch.built(folder)
    source, program = Path(folder) / "moved.c", Path(folder) / "moved"
    source.write_text(from_scratch.ENGINE.replace(CROSSING, MOVED))
    subprocess.run(["gcc", "-O3", "-march=native", "-o", program, source, "-lm"], check=True)
    return program


def main(share):
    with tempfile.TemporaryDirectory() as folder:
        programs = {moved: built(folder, moved) for moved in (False, True)}
        for said, changed, seeds, sweeps in CONTROLS:
            asked = dict(changed)
            program = programs[asked.pop("moved", False)]
            for seed in seeds:
                run = from_scratch.run(program, seed, 64, int(sweeps * share), **asked)
                found = from_scratch.judge(64, run["links"])
                print(json.dumps({"control": said, "seed": seed, "sweeps": run["sweeps"], "energy": found["energy"], "squares": found["squares"], "shape": found["shape"]}), flush=True)


if __name__ == "__main__":
    main(float(sys.argv[1]) if len(sys.argv) > 1 else 1.0)
