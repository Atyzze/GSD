# Build 978: one GUI foundation

**Type: correctness and shared infrastructure**

Follows build: 977

This is an unverified local candidate, not an approved release. Do not install it in a running study before the normal release gate passes. No new study bundle or live host observation was supplied.

## Shared UI and HTTP foundation

`resources/ui/system.js` owns the conditional JSON client, bounded ETag cache, status-bearing errors, same-path request coalescing, copy-on-read option and server clock observation. The law page uses an instance with its own existing counters and copy policy. Ordinary GET/POST use the same request and error mechanism. The Dex and Top refresh entry points use a common live resource with forced refresh coalescing and generation invalidation during Dex writes. Complex page-specific refresh policies remain in the application; they are not claimed to be fully generalized. Shared law URL construction handles study scope, campaign, tab, rung and base path; existing law grammar remains intact. Clipboard fallback is shared. The API and web proxy use `infrastructure/request_policy.py` for host extraction, allowed-host checking and route stripping, preserving their differing name-normalization policy and separate authorization boundaries. The candidate VM test now loads the actual shared UI script. Three stale dashboard assertions from 972 now reflect the accurate counter terminology without changing the existing verdict keys.

Checks: 29 focused request/API/web tests, 13 architecture/comment contract tests, both Node smoke suites (including coalescing, copy isolation, 304, 503, generation invalidation and navigation checks), science freeze 78/78. An overly broad initial pytest invocation timed out; the stated smaller successful runs are the evidence. No real browser screenshot or target-host integration test was performed. No full release gate.


## Verification

tests skipped (--skip-tests); this archive is not verified
