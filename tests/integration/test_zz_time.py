from __future__ import annotations
import time
from tests.integration.test_the_unfinished_work_goes_on_in_another_folder_postgres import folders
__all__ = ["folders"]
def test_t(folders):
    t = time.time(); f = folders(); print("folder", time.time() - t)
    for n in (64, 256):
        f.press(0.188203, [n], seeds=1)
        t = time.time(); r = f.run(); print(n, r["status"], time.time() - t)
    f.press(0.188203, [256], seeds=1)
    t = time.time(); r = f.run(stop_after=1.0); print("stopped", r["status"], time.time() - t)
    print([dict(x) for x in f.repo.conn.execute("SELECT error, wall_seconds FROM attempts").fetchall()])
