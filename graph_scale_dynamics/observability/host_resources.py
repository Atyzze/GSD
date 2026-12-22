from __future__ import annotations

import math
import os
import threading
import time
from pathlib import Path

import psutil

from graph_scale_dynamics import PROJECT_ROOT
from graph_scale_dynamics.domain.cadence import PAGE_SECONDS, SAMPLE_SECONDS
from graph_scale_dynamics.observability.membw_dashboard import MONITOR as MEMBW_MONITOR
from graph_scale_dynamics.operations import power_sidecar

SWITCHED_OFF = ("1", "true", "yes", "on")
PUBLISHER_RETRY_SECONDS = 30.0
_CPU_SENSOR_LOCK = threading.Lock()
_RAPL_ENERGY_STATE: dict[str, tuple[int, float]] = {}
_PUBLISHER: dict[str, float] = {"asked": -PUBLISHER_RETRY_SECONDS}


def power_switched_off() -> bool:
    return os.environ.get("GSD_DISABLE_POWER_TELEMETRY", "").strip().lower() in SWITCHED_OFF


def _read_number(path: Path) -> float | None:
    try:
        value = float(path.read_text(encoding="utf-8").strip())
    except (OSError, ValueError):
        return None
    return value if math.isfinite(value) else None


def _read_text(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8").strip()
    except OSError:
        return None


def temperature_sensors(hwmon_root: Path = Path("/sys/class/hwmon"),
                                    thermal_root: Path = Path("/sys/class/thermal")) -> list[dict]:
    search_paths: list[Path] = []
    seen_paths: set[str] = set()

    def add_search_path(path: Path) -> None:
        try:
            key = str(path.resolve())
            entries = list(path.iterdir())
        except OSError:
            return
        if key in seen_paths:
            return
        if any(item.name.startswith("temp") and item.name.endswith("_input") for item in entries):
            seen_paths.add(key)
            search_paths.append(path)

    try:
        hwmons = list(hwmon_root.iterdir())
    except OSError:
        hwmons = []
    for entry in hwmons:
        try:
            resolved = entry.resolve()
        except OSError:
            resolved = entry
        add_search_path(resolved / "device")
        add_search_path(resolved)

    records: list[dict] = []
    got_primary = False
    for base in search_paths:
        pname = _read_text(base / "name") or base.name
        try:
            files = list(base.iterdir())
        except OSError:
            continue
        for sensor in files:
            name = sensor.name
            if not (name.startswith("temp") and name.endswith("_input")):
                continue
            if "nvme" in str(sensor).lower():
                continue
            stem = name[:-6]
            label = _read_text(base / f"{stem}_label") or stem
            raw = _read_number(sensor)
            if raw is None:
                continue
            current = raw / 1000.0
            if not math.isfinite(current) or current < -20 or current > 150:
                continue
            sensor_name = f"{pname}/{label}"
            preferred = (label.startswith("Package id") or label.startswith("Tdie")
                         or label.startswith("SoC Temperature"))
            got_primary = got_primary or preferred
            records.append({
                "name": sensor_name,
                "group": pname,
                "label": label,
                "path": str(sensor),
                "temperature_celsius": current,
                "preferred": preferred,
            })

    if not got_primary:
        index = 0
        while True:
            zone = thermal_root / f"thermal_zone{index}"
            if not zone.exists():
                break
            raw = _read_number(zone / "temp")
            if raw is not None:
                current = raw / 1000.0
                if math.isfinite(current) and -20 <= current <= 150:
                    label = _read_text(zone / "type") or f"temp{index}"
                    records.append({
                        "name": f"thermal{index}/{label}",
                        "group": f"thermal{index}",
                        "label": label,
                        "path": str(zone / "temp"),
                        "temperature_celsius": current,
                        "preferred": False,
                    })
            index += 1
    return records


def _powercap_energy_zones(powercap_root: Path) -> list[Path]:
    try:
        roots = list(powercap_root.iterdir())
    except OSError:
        return []
    candidates: list[Path] = []
    seen: set[str] = set()

    def add(zone: Path) -> None:
        if not (zone / "energy_uj").is_file():
            return
        try:
            key = str(zone.resolve())
        except OSError:
            key = str(zone)
        if key not in seen:
            seen.add(key)
            candidates.append(zone)

    for entry in roots:
        add(entry)
        try:
            if entry.is_dir():
                for child in entry.iterdir():
                    add(child)
        except OSError:
            continue
    return candidates


def _read_number_diagnostic(path: Path) -> tuple[float | None, str | None]:
    try:
        raw = path.read_text(encoding="utf-8").strip()
    except FileNotFoundError:
        return None, "not found"
    except PermissionError:
        return None, "permission denied"
    except OSError as exc:
        return None, f"{exc.__class__.__name__}: {exc}"
    try:
        value = float(raw)
    except ValueError:
        return None, "non-numeric value"
    if not math.isfinite(value):
        return None, "non-finite value"
    return value, None


def published_power() -> dict:
    reading = power_sidecar.read_published(PROJECT_ROOT)
    now = time.monotonic()
    if not reading.get("published") and now - _PUBLISHER["asked"] >= PUBLISHER_RETRY_SECONDS:
        _PUBLISHER["asked"] = now
        threading.Thread(target=power_sidecar.ensure_publisher, args=(PROJECT_ROOT,), name="gsd-cpu-power", daemon=True).start()
    return reading


def sidecar_said(reading: dict) -> str:
    if not reading.get("published"):
        return f"btop sidecar: {reading.get('reason') or 'not running'}"
    age = reading.get("watts_age_seconds")
    said = (f"btop sidecar pid={reading.get('btop_pid')} path={reading.get('btop_path')} "
            f"published_age={reading.get('published_age_seconds', 0.0):.2f}s" + ("" if age is None else f" watts_age={age:.2f}s"))
    why = power_sidecar.why_no_watts(reading) if reading.get("watts") is None else None
    return f"{said}; {why}" if why else said


def _sample_rapl_zones(package_zones: list[Path]) -> tuple[float | None, float | None, int]:
    now = time.monotonic()
    watts_total = 0.0
    sampled = 0
    stalled = 0
    limit_total = 0.0
    limited = 0
    with _CPU_SENSOR_LOCK:
        for zone in package_zones:
            energy = _read_number(zone / "energy_uj")
            if energy is None:
                continue
            energy_i = int(energy)
            try:
                key = str((zone / "energy_uj").resolve())
            except OSError:
                key = str(zone / "energy_uj")
            previous = _RAPL_ENERGY_STATE.get(key)
            _RAPL_ENERGY_STATE[key] = (energy_i, now)
            if previous is not None:
                previous_energy, previous_time = previous
                elapsed = now - previous_time
                delta = energy_i - previous_energy
                if delta < 0:
                    maximum = _read_number(zone / "max_energy_range_uj")
                    if maximum is not None and maximum > 0:
                        delta += int(maximum)
                if elapsed > 0 and delta > 0:
                    watts = (delta / 1_000_000.0) / elapsed
                    if math.isfinite(watts) and 0 < watts <= 5000:
                        watts_total += watts
                        sampled += 1
                elif elapsed > 0 and delta == 0:
                    stalled += 1
            limit = _read_number(zone / "constraint_0_power_limit_uw")
            if limit is not None and limit > 0:
                limit_total += limit / 1_000_000.0
                limited += 1
    return (watts_total if sampled else None,
            limit_total if limited else None,
            stalled)


def rapl_power(powercap_root: Path = Path("/sys/class/powercap")) -> tuple[float | None, float | None, str]:
    exact_zone = powercap_root / "intel-rapl:0"
    exact_energy = exact_zone / "energy_uj"
    value, error = _read_number_diagnostic(exact_energy)
    exact_problem: str | None = None
    if value is not None:
        watts, limit, stalled = _sample_rapl_zones([exact_zone])
        detail = str(exact_energy)
        if watts is not None:
            return watts, limit, detail
        if stalled:
            exact_problem = f"{exact_energy} is readable but its energy counter did not advance between samples"
        else:
            detail += " (sampling primed; next dashboard poll yields watts)"
            return watts, limit, detail
    if exact_problem is not None:
        pass
    elif error == "permission denied":
        if Path(powercap_root) == Path("/sys/class/powercap"):
            reading = published_power()
            btop_detail = sidecar_said(reading)
            if reading.get("watts") is not None:
                return float(reading["watts"]), None, btop_detail
        exact_problem = f"permission denied reading {exact_energy}"
        if Path(powercap_root) == Path("/sys/class/powercap"):
            exact_problem += f"; {btop_detail}"
    else:
        exact_problem = f"{exact_energy}: {error}"

    package_zones: list[Path] = []
    for zone in _powercap_energy_zones(powercap_root):
        if zone == exact_zone or not (zone / "energy_uj").is_file():
            continue
        try:
            zone_name = (zone / "name").read_text(encoding="utf-8").strip().lower()
        except OSError:
            zone_name = zone.name.lower()
        if (zone_name.startswith("package-") or zone_name.startswith("package ")
                or zone_name == "package"):
            package_zones.append(zone)
    if package_zones:
        watts, limit, stalled = _sample_rapl_zones(package_zones)
        if watts is not None:
            return watts, limit, ", ".join(str(zone / "energy_uj") for zone in package_zones)
        if stalled:
            exact_problem = (f"{stalled} package zone(s) readable but their energy counters "
                             f"did not advance between samples: "
                             + ", ".join(str(zone / "energy_uj") for zone in package_zones))
        if limit is not None:
            return None, limit, exact_problem
    return None, None, exact_problem


def hwmon_power(root: Path = Path("/sys/class/hwmon")) -> tuple[float | None, float | None, str | None]:
    try:
        devices = list(root.glob("hwmon*"))
    except OSError:
        return None, None, None
    candidates: list[tuple[int, float, float | None, str]] = []
    cpu_names = ("zenpower", "fam15h_power", "amd_energy", "cpu", "rapl")
    gpu_names = ("amdgpu", "nouveau", "nvidia", "xe", "i915")
    for device in devices:
        try:
            name = (device / "name").read_text(encoding="utf-8").strip().lower()
        except OSError:
            name = ""
        if any(token in name for token in gpu_names):
            continue
        explicit_cpu_driver = any(token in name for token in cpu_names)
        for sensor in list(device.glob("power*_average")) + list(device.glob("power*_input")):
            stem = sensor.name.rsplit("_", 1)[0]
            try:
                label = (device / f"{stem}_label").read_text(encoding="utf-8").strip().lower()
            except OSError:
                label = ""
            cpuish = explicit_cpu_driver or any(
                token in label for token in ("cpu package", "package power", "cpu power", "socket power"))
            if not cpuish:
                continue
            microwatts = _read_number(sensor)
            if microwatts is None or microwatts <= 0:
                continue
            watts = microwatts / 1_000_000.0
            if not math.isfinite(watts) or watts > 5000:
                continue
            priority = 20 if sensor.name.endswith("_average") else 10
            if any(token in label for token in ("package", "cpu", "socket")):
                priority += 20
            if any(token in name for token in ("zenpower", "fam15h_power", "amd_energy", "rapl")):
                priority += 10
            cap = _read_number(device / f"{stem}_cap")
            candidates.append((priority, watts, None if cap is None or cap <= 0 else cap / 1_000_000.0, str(sensor)))
    if not candidates:
        return None, None, None
    _, watts, cap, path = max(candidates, key=lambda item: item[0])
    return watts, cap, path


def cpu_power() -> tuple[float | None, float | None, str | None, str | None]:
    watts, limit, detail = rapl_power()
    if watts is not None:
        return watts, limit, "btop sidecar" if detail.startswith("btop sidecar") else "RAPL", detail
    found, own_limit, _path = hwmon_power()
    if found is not None:
        return found, own_limit if own_limit is not None else limit, "hwmon", "CPU-specific hwmon fallback"
    return None, limit, None, detail


def cpu_temperature(hwmon_root: Path = Path("/sys/class/hwmon"),
                              thermal_root: Path = Path("/sys/class/thermal")) -> tuple[float | None, str | None, str | None]:
    records = temperature_sensors(hwmon_root, thermal_root)
    by_name = {str(record["name"]): record for record in records}
    override = os.environ.get("GSD_CPU_SENSOR", "").strip()
    if override and override in by_name:
        selected = by_name[override]
        return selected["temperature_celsius"], selected["name"], selected["path"]

    configured, _ = power_sidecar.configured_cpu_sensor()
    if configured and configured in by_name:
        selected = by_name[configured]
        return selected["temperature_celsius"], selected["name"], selected["path"]

    reading = power_sidecar.read_published(PROJECT_ROOT)
    if reading.get("temperature_celsius") is not None:
        return reading["temperature_celsius"], "btop sidecar", sidecar_said(reading)

    if not records:
        getter = getattr(psutil, "sensors_temperatures", None)
        if getter is None:
            return None, None, None
        try:
            groups = getter(fahrenheit=False) or {}
        except (AttributeError, NotImplementedError, OSError):
            return None, None, None
        for group_name, entries in groups.items():
            for entry in entries or ():
                try:
                    current = float(entry.current)
                except (AttributeError, TypeError, ValueError):
                    continue
                if math.isfinite(current) and -20 <= current <= 150:
                    label = str(getattr(entry, "label", "") or "temp")
                    return current, f"psutil:{group_name}/{label}", None
        return None, None, None

    for record in records:
        if record["preferred"]:
            return record["temperature_celsius"], record["name"], record["path"]

    k10_ccd = [record for record in records
               if str(record.get("group", "")).lower() == "k10temp"
               and str(record.get("label", "")).lower().startswith("tccd")]
    if k10_ccd:
        def ccd_index(record: dict) -> int:
            label = str(record.get("label", ""))
            digits = "".join(ch for ch in label if ch.isdigit())
            return int(digits) if digits else -1
        selected = max(k10_ccd, key=ccd_index)
        return selected["temperature_celsius"], selected["name"], selected["path"]

    cpuish = [record for record in records
              if "cpu" in str(record["name"]).lower()
              or "k10temp" in str(record["name"]).lower()]
    if cpuish:
        selected = cpuish[0]
        return selected["temperature_celsius"], selected["name"], selected["path"]

    selected = records[0]
    return selected["temperature_celsius"], selected["name"], selected["path"]


_DISK_IO_LOCK = threading.Lock()
_DISK_IO_STATE: tuple[tuple[float, int, int], ...] = ()
WINDOW_SECONDS = 1.0


def within_the_window(past, now: float) -> tuple:
    return tuple(sample for sample in past if 0.0 <= now - sample[0] <= WINDOW_SECONDS + PAGE_SECONDS / 2)


def disk_io_rates() -> tuple[float | None, float | None]:
    global _DISK_IO_STATE
    try:
        counters = psutil.disk_io_counters()
    except (OSError, RuntimeError):
        return None, None
    if counters is None:
        return None, None
    now = time.monotonic()
    read = int(counters.read_bytes or 0)
    write = int(counters.write_bytes or 0)
    with _DISK_IO_LOCK:
        past = within_the_window(_DISK_IO_STATE, now) or _DISK_IO_STATE[-1:]
        _DISK_IO_STATE = (*past, (now, read, write))
    if not past:
        return None, None
    prior = past[0]
    dt = now - prior[0]
    if dt <= 0:
        return None, None
    return max(0.0, (read - prior[1]) / dt), max(0.0, (write - prior[2]) / dt)


_CPU_SAMPLE: dict = {"at": 0.0, "value": None, "armed": False, "times": None, "iowait": None, "past": ()}
_CPU_MIN_INTERVAL_SECONDS = SAMPLE_SECONDS
_CPU_LOCK = threading.Lock()


def _cpu_totals(times) -> tuple[float, float, float]:
    fields = times._asdict() if hasattr(times, "_asdict") else dict(times)
    total = sum(float(v) for v in fields.values()) - float(fields.get("guest", 0.0)) - float(fields.get("guest_nice", 0.0))
    iowait = float(fields.get("iowait", 0.0))
    return total - float(fields.get("idle", 0.0)) - iowait, total, iowait


def cpu_percent_sampled(now: float | None = None) -> float | None:
    now = time.monotonic() if now is None else now
    with _CPU_LOCK:
        if _CPU_SAMPLE["armed"] and now - _CPU_SAMPLE["at"] < _CPU_MIN_INTERVAL_SECONDS:
            return _CPU_SAMPLE["value"]
        try:
            busy, total, iowait = _cpu_totals(psutil.cpu_times())
        except Exception:
            return _CPU_SAMPLE["value"]
        previous = _CPU_SAMPLE["times"]
        past = within_the_window(_CPU_SAMPLE["past"], now) if previous is not None else ()
        _CPU_SAMPLE.update(at=now, armed=True, times=(busy, total, iowait), past=(*past, (now, (busy, total, iowait))))
        previous = past[0][1] if past else previous
        if previous is None or total <= previous[1]:
            return _CPU_SAMPLE["value"]
        span = total - previous[1]
        _CPU_SAMPLE.update(value=round(max(0.0, min(100.0, 100.0 * (busy - previous[0]) / span)), 1),
                           iowait=round(max(0.0, min(100.0, 100.0 * (iowait - previous[2]) / span)), 2))
        return _CPU_SAMPLE["value"]


def cpu_iowait_sampled() -> float | None:
    cpu_percent_sampled()
    return _CPU_SAMPLE["iowait"]


def system_resources() -> dict:
    vm = psutil.virtual_memory()
    total, available = int(vm.total), int(vm.available)
    used = max(0, total - available)
    off = power_switched_off()
    watts, limit, source, detail = ((None, None, "operator-disabled", "GSD_DISABLE_POWER_TELEMETRY=1") if off
                                    else cpu_power())
    celsius, sensor, path = (None, "operator-disabled", None) if off else cpu_temperature()
    read, written = disk_io_rates()

    def rounded(value, digits: int = 1):
        return None if value is None else round(float(value), digits)
    return {
        "cpu_percent": cpu_percent_sampled(),
        "cpu_power_watts": rounded(watts), "cpu_power_limit_watts": rounded(limit), "cpu_power_source": source,
        "cpu_power_detail": detail, "cpu_temperature_celsius": rounded(celsius), "cpu_temperature_source": sensor,
        "cpu_temperature_path": path,
        "cpu_power_sidecar": None if off else power_sidecar.status(power_sidecar.read_published(PROJECT_ROOT)),
        "memory_total_bytes": total, "memory_used_bytes": used, "memory_free_bytes": available,
        "memory_load_percent": round(100.0 * used / total, 1) if total else 0.0,
        "memory_bandwidth": MEMBW_MONITOR.snapshot(start=True, wait_seconds=0.0),
        "disk_read_bytes_per_second": rounded(read), "disk_write_bytes_per_second": rounded(written),
    }
