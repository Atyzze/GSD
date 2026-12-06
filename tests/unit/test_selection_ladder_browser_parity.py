import json
import random
import shutil
import subprocess
from pathlib import Path

import pytest
from graph_scale_dynamics.observability.selection_ladder import ladder


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_filtered_selection_ladders_share_one_contract():
    rng = random.Random(901)
    rows = [["1", "edge", [1024], "settled", "constructor", 1024, None, 1, 1024],
            ["1", "edge2", [1024], "settled", "__proto__", 1024, None, 0, None]]
    for i in range(120):
        n = rng.choice([1024, 4096, 16384])
        rows.append([str(i % 3), str(i), [r for r in (1024, 4096, 16384) if r <= n],
                     rng.choice(["under way", "waiting", "settled", "not started"]),
                     rng.choice([None, "budget", "cap"]), n, n * 4, i % 4, n])
    keep = {(r[0], r[1]) for r in rows[::3]}
    script = Path(__file__).resolve().parents[2] / "graph_scale_dynamics/resources/ui/selection.js"
    result = subprocess.run(["node", "-e", "const fs=require('fs');global.window=global;"
                             "eval(fs.readFileSync(process.argv[1],'utf8'));"
                             "const x=JSON.parse(fs.readFileSync(0,'utf8'));"
                             "console.log(JSON.stringify([GSD_SELECTION.ladder(x.rows),"
                             "GSD_SELECTION.ladder(x.rows,new Set(x.keep.map(x=>x.join('|')))),"
                             "GSD_SELECTION.ladder(x.rows,new Set())]));", str(script)],
                            input=json.dumps({"rows": rows, "keep": list(keep)}), text=True,
                            capture_output=True, check=True, timeout=20)
    assert json.loads(result.stdout) == [ladder(rows), ladder(rows, keep), ladder(rows, set())]
