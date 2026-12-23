import gzip
import json
from pathlib import Path


def gzip_json_rows(path, *, missing_ok=False):
    if missing_ok and not Path(path).is_file():
        return
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                yield json.loads(line)
