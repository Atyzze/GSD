import collections
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import count_sheets
import from_scratch

NODES, BETA, RUNS = 18, 1.4, 12
STOPS = "        if (energy < lowest + 1e-6) { there = 1; break; }\n"
SAMPLES = """        if (t % ((word)4000 * n) == 0 && energy < lowest + 1e-6) {
            printf("%s[", there++ ? "," : "");
            for (int i = 0; i < links; i++) printf("%s[%d,%d]", i ? "," : "", end_a[i], end_b[i]);
            printf("]");
        }
"""
SAYS = from_scratch.ENGINE[from_scratch.ENGINE.index('    printf("], \\"there\\"'):from_scratch.ENGINE.index('    printf("]}\\n");')]
COURSE = '        if ((double)t >= next * n) { printf(", [%.0f, %.1f, %d]", (double)t / n, energy, links); next *= 1.25; }\n'
OPENS = '    printf("{\\"links_at_start\\": %d, \\"course\\": [[0, %.1f, 0]", links, energy);\n'


def sampler(folder):
    code = from_scratch.ENGINE
    for old, new in ((STOPS, SAMPLES), (COURSE, ""), (OPENS, '    printf("{\\"seen\\": [");\n'), (SAYS, "")):
        if code.count(old) != 1:
            raise SystemExit("the second program has changed")
        code = code.replace(old, new)
    source, program = Path(folder) / "sampler.c", Path(folder) / "sampler"
    source.write_text(code)
    subprocess.run(["gcc", "-O3", "-march=native", "-o", program, source, "-lm"], check=True)
    return program


def main(sweeps):
    known = {count_sheets.named(count_sheets.lowest(NODES, links))[0]: (surface, symmetries, str(fold)) for surface, symmetries, fold, links in count_sheets.shapes(NODES)}
    total, runs, apart = sum(1 / one[1] for one in known.values()), [], 0
    with tempfile.TemporaryDirectory() as folder:
        program = sampler(folder)
        for seed in range(1, RUNS + 1):
            asked, seen = [program, NODES, seed, sweeps, 5, -6, 1, BETA], collections.Counter()
            for links in json.loads(subprocess.run([str(x) for x in asked], capture_output=True, text=True, check=True).stdout)["seen"]:
                if from_scratch.judge(NODES, links)["one piece"]:
                    seen[known[count_sheets.named(count_sheets.lowest(NODES, [tuple(sorted(link)) for link in links]))[0]]] += 1
                else:
                    apart += 1
            runs.append(seen)
    print("looks on the lowest energy:", sum(sum(seen.values()) for seen in runs) + apart, "of them two surfaces:", apart)
    for one in sorted(known.values(), key=lambda one: one[1]):
        shares = [seen[one] / sum(seen.values()) for seen in runs]
        mean = sum(shares) / RUNS
        error = (sum((share - mean) ** 2 for share in shares) / RUNS / (RUNS - 1)) ** 0.5
        print(f"{one[0]}, {one[1]} symmetries, {one[2]}: expected {1 / one[1] / total:.4f}, seen {mean:.4f} +- {error:.4f}")


if __name__ == "__main__":
    main(int(float(sys.argv[1])) if len(sys.argv) > 1 else 4_000_000)
