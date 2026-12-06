# Build 979: one GUI component library

**Type: correctness and shared infrastructure**

Follows build: 978

This is an unverified local candidate, not an approved release. Do not install it in a running study before the normal release gate passes. No new study bundle or live host observation was supplied.

## GUI component consolidation

`resources/ui/system.js` now owns the common table sort/filter, sort direction/arrow, row and table-shell rendering primitives. Top and Explorer delegate sorting and shell rendering, with each page retaining its own scientific tie-breakers, columns and specialized cells; Top keeps its column filters and custom row renderer. Explorer uses the existing DOM patcher for updates. Duration formatting now has named styles for budget, graph ladder, probe, band, live, Dex clock/long/hour, law place and age display; shared rounding and decomposition remain distinct from the policies. Graph, probe and map-run progress bars share normalized progress state and fill markup while retaining budget markers, probe segments and live map metadata. The candidate range formatter and other specialized charts remain specialized. The selection API's aggregate ladder is retained for API/report consumers and the browser aggregate for responsive local filtering, with a randomized Node/Python parity test over full, subset and empty selections. The browser's settled dictionary is prototype-free, so even unusual rule names agree with Python.

Checks: 14 focused Python tests (including randomized cross-language parity and architecture/comment checks), both Node smoke suites (including explicit duration boundaries, sort and progress policies), science freeze 78/78. No pixel-level or real-browser screenshots, native engine or live study-host tests; no full release gate.


## Verification

tests skipped (--skip-tests); this archive is not verified
