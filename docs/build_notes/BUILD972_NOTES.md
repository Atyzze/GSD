# Build 972: one truth for evidence

**Type: correctness and shared infrastructure**

Follows build: 971

This is an unverified local candidate, not an approved release. Do not install it in a running study before the normal release gate passes. No new study bundle or live host observation was supplied.

## What was made

The fingerprint and register share `observability/reading_comparison.py`, which extracts starts, compares structural states and probe levels, and records missing coverage. The grouping policy still requires matching trends and preserves its existing common-start policy; the register requires complete comparable probe records (explicit null values are valid observations of no reading). No overlap, different sizes or absent required probe fields cannot establish agreement. Completed comparisons without evidence are marked insufficient, not verified. Historical conflicting counter outcomes are denied even if one outcome matches; all compared sources are retained. Counter confirmation requires coverage of all locally recorded ran chains, not coverage of every historical run or a complete graph digest. The historical `to the bit` key is preserved for old criteria; the Dex interface describes agreement in execution counters. Ordinary non-conflicting counter differences may still be interpreted under the existing tolerance policy. No frozen scientific source is changed.

New exports default to gsd-dex-4, retaining the underlying gsd-dex-2 register document and table layouts. The root covers the entire manifest except its own digest, including reconstructive metadata, the document and calibration reference. This is a checksum, not a signature. The reader accepts v3 with its original root and validates required members, layouts, row counts, column names, absent indices and value counts; it refuses inconsistent zone and reading references when reconstructed. `tools/dex.py convert --to 2|3|4` permits explicit legacy export. Existing v2 and valid v3 files remain readable. Decoding remains whole-table and unbounded; that separate backlog item is not claimed complete.

## Checks and limitations

47 focused Python tests passed and one native-engine test was explicitly skipped with GSD_ENGINE=python; includes new differential evidence tests, Dex folder/archive round trips, register, fingerprint, and first-zone verification. Full gate not run due to missing native extension, psycopg and zstandard Python dependencies. The supplied 971 candidate, not a live repository or host, is the baseline. No release number is approved, no science ledger or schema changed, no PR opened.


## Verification

tests skipped (--skip-tests); this archive is not verified
