from __future__ import annotations

import datetime as dt
import re

NAME_STAMP = re.compile(r"_(\d{4})-(\d{2})-(\d{2})T(\d{2})-(\d{2})-(\d{2})(Z|[+-]\d{4})$")
LINE_STAMP = re.compile(r"^(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(\.\d+)?(Z|[+-]\d\d:\d\d) ")


def now() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)


def local(when: dt.datetime | None = None) -> dt.datetime:
    moment = now() if when is None else when
    if moment.tzinfo is None:
        raise ValueError("a moment without its zone cannot be shown on the local clock")
    return moment.astimezone()


def line_stamp(when: dt.datetime | None = None) -> str:
    return local(when).isoformat(timespec="milliseconds")


def name_stamp(when: dt.datetime | None = None) -> str:
    return local(when).strftime("%Y-%m-%dT%H-%M-%S%z")


def utc_text(when: dt.datetime | None = None) -> str:
    return (now() if when is None else when).astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _zone(text: str) -> dt.timezone:
    if text == "Z":
        return dt.timezone.utc
    digits = text[1:].replace(":", "")
    offset = dt.timedelta(hours=int(digits[:2]), minutes=int(digits[2:4]))
    return dt.timezone(offset if text[0] == "+" else -offset)


def utc_of_name(name: str) -> dt.datetime | None:
    found = NAME_STAMP.search(str(name or ""))
    if found is None:
        return None
    year, month, day, hour, minute, second = (int(part) for part in found.groups()[:6])
    return dt.datetime(year, month, day, hour, minute, second, tzinfo=_zone(found.group(7))).astimezone(dt.timezone.utc)


def utc_of_line(line: str) -> str | None:
    found = LINE_STAMP.match(str(line or ""))
    if found is None:
        return None
    moment = dt.datetime.fromisoformat(found.group(1)).replace(tzinfo=_zone(found.group(3)))
    return utc_text(moment)


__all__ = ["LINE_STAMP", "NAME_STAMP", "line_stamp", "local", "name_stamp", "now", "utc_of_line", "utc_of_name", "utc_text"]
