from __future__ import annotations

import psutil

from graph_scale_dynamics.operations.subprocesses import process_tree

MEMORY_KEYS = ("rss_bytes", "uss_bytes", "pss_bytes", "vms_bytes")
CPU_KEYS = ("user_cpu_seconds", "system_cpu_seconds")


def sample_process_tree(pid: int, *, include_cpu: bool = False) -> dict:
    totals = dict.fromkeys(MEMORY_KEYS, 0)
    if include_cpu:
        totals.update(dict.fromkeys(CPU_KEYS, 0.0))
    try:
        members = process_tree(pid)
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        return totals
    for process in members:
        try:
            info = process.memory_info()
            totals["rss_bytes"] += int(info.rss)
            totals["vms_bytes"] += int(info.vms)
            try:
                full = process.memory_full_info()
                totals["uss_bytes"] += int(getattr(full, "uss", 0) or 0)
                totals["pss_bytes"] += int(getattr(full, "pss", 0) or 0)
            except (psutil.NoSuchProcess, psutil.AccessDenied, NotImplementedError, AttributeError):
                pass
            if include_cpu:
                cpu = process.cpu_times()
                totals["user_cpu_seconds"] += float(cpu.user)
                totals["system_cpu_seconds"] += float(cpu.system)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return totals


def update_peaks(peaks: dict, sample: dict, *, include_cpu: bool = False) -> None:
    for key in MEMORY_KEYS:
        peaks[key] = max(int(peaks.get(key) or 0), int(sample.get(key) or 0))
    if include_cpu:
        for key in CPU_KEYS:
            peaks[key] = max(float(peaks.get(key) or 0.0), float(sample.get(key) or 0.0))


def reservation_observation(sample: dict) -> int:
    return int(sample.get("pss_bytes") or sample.get("uss_bytes") or sample.get("rss_bytes") or 0)
