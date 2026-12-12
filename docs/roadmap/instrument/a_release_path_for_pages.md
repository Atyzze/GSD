# A release path for pages and appended files

Status: not built; moved from `docs/ROADMAP.md` at 1050, "Unscheduled"

**A release path for pages and appended files** (the operator, 2026-11-24 19:56: "that fast lane path for docs only
updates shouldnt take that long"): `package_release.py --fast` taking a build whose only changes are pages, readings
and files that no frozen source imports, without the PostgreSQL lane; today any change under
`graph_scale_dynamics/calibration/` or a frozen source takes the full lane, about 22 minutes on two cores.
