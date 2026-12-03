from __future__ import annotations

import json
from pathlib import Path

SOURCE = "a dex's table"


def this_host() -> str:
    from graph_scale_dynamics.operations import hosts
    return hosts.host_id(hosts.descriptor())


def import_folder(var) -> Path | None:
    from graph_scale_dynamics.operations import study
    return study.import_folder_of(var)


def candidates(var, *, host: str | None = None) -> list[dict]:
    from graph_scale_dynamics.operations import dex as D
    from graph_scale_dynamics.reporting import science_contract
    folder = import_folder(var)
    if folder is None or not folder.is_dir():
        return []
    here = host if host is not None else this_host()
    out = []
    for path in sorted(folder.iterdir(), key=lambda p: p.name, reverse=True):
        if not D.is_dex_path(path):
            continue
        try:
            raw = D.table_in(path)
            manifest = D.manifest_in(path)
        except (OSError, ValueError):
            continue
        if raw is None or manifest is None:
            continue
        science = manifest.get("science") or {}
        if science_contract.cells_sha256(raw) != science.get("calibration_cells_sha256"):
            continue
        made_on = (manifest.get("made_by") or {}).get("host")
        out.append({"path": path, "name": D.name_of(path), "table": json.loads(raw), "made_on": made_on,
                    "same_host": bool(made_on) and made_on == here})
    return out
