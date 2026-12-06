# Build 973: one language for the domain

**Type: correctness and shared infrastructure**

Follows build: 972

This is an unverified local candidate, not an approved release. Do not install it in a running study before the normal release gate passes. No new study bundle or live host observation was supplied.

## What was made

`domain/campaign.py` owns campaign descriptors, study membership, and campaign ordering. `operations/study_membership.py` adapts repository rows and law-budget flags. Historical membership includes archived campaigns and preserves the study map's creation order or the Dex's numeric campaign order. The live population is explicitly budgeted non-archived campaigns plus focus/seed campaigns of those studies; the dashboard optionally includes standing controls. Consumers are the Dex, study map, selection route, dashboard workers and the related-campaign lookup in Dex groups. Campaign labels still use `operations/law_code.py`; the descriptor distinguishes the direct study from the beside-study label fallback. There is no schema change and no scientific population policy change intended.

`operations/law_reading.py` supplies the focus and study map with the same measurement preparation, declared starts, per-rung unique seed counts, minimum seed selection, and kind calculation. It preserves the existing Dex-group rule for reading the longest available matching seed and the existing scientific classification functions; it does not replace the serialized dictionaries. Compatibility functions retain meaningful names and delegate. No frozen source was edited.

## Checks and limitations

39 focused tests passed for the new membership and reading fixtures, dashboard membership, law code and seed-reading contracts, standing controls, study notes, and Dex behavior. The full native/PostgreSQL lane and production performance are unverified. No new study observation, approved release, or remote PR. The next stage is persistence before the first handover-only build 975.


## Verification

tests skipped (--skip-tests); this archive is not verified
