# Build 956: the Top page the register alone, no hex codes, every start over N, and the new starts beside 186

**Type: the operator's points of 2026-12-04 15:30 on 955's pages, and the ladder and the ring on 186's read-in**
(asked 15:15). Made on 955. No frozen source is touched, no decision rule moves, the schema is the same, and no
output of a law moves (`tools/outputs_of_a_law.py --against` 955's record: 0 changed). A rung summary now also holds
each start's numbers.

## What changed

1. **The Top page is the register alone** (`map.js`, `index.html`): one table, its headings first. "verified" is
   gone: "verified up to" carries a tick and filters on it. "stop pushing" and "past N=..." are on the law page's push
   line beside "push to".
2. **No law is named by a hex string** (`register.hashed_only`, `first_named`; `dex.own_part`). A law whose every code
   is a campaign and a hash (16 of dex 186's 335 laws, 11 a zone's central law: 9 from 182, 6 from 181, 1 from 178) gets
   the code this folder gave it where it ran it, carried on in the dex. A zone name is kept.
3. **Each start is kept with its rung** (`observability/rung_starts.py`, contract `rung-starts-1`): `empty`, `given`
   and `more_given`, each quantity's mean, standard error and seeds, read as the class reads them. The analyzer writes
   them into every summary it rebuilds; one written before is filled once where the dex writer reads the law's chains
   (`dex_claims.filled_starts`, `AnalysisStore.fill_rung_starts`: the same seeds, a compare and set, no event). The
   view `rung_readings` (947) has rows at last: the law page's "each start over N" and the bundle's table read them.
4. **The dex's readings carry each start** (`study_tables.rung_row`, `per_start`; `register.shared`). A reading of the
   record this folder ran on the same seeds to the same numbers takes this folder's; one with its seeds unrecorded,
   other seeds or other numbers takes nothing. On dex 186 of 10:00Z with 186's summaries filled: every law to 4,096,
   101 readings at 16,384, 1,767 of the record's beside them; 39 laws to their deepest size, 295 with sizes above
   where the dex holds the chain from empty alone.
5. **The law page draws every start over N** (the dex tab; `dex_law`, `gsd-dex-law-2`): a line a start, this folder
   solid, the dex dashed, hollow and not verified here, to the dex's deepest size, a table a start, and where each
   start's numbers end. The Top page opens a law there (`?tab=dex`).
6. **The ladder and the ring beside the read-in** (`operations/beside.py`, the Dex page's button): one campaign, the
   read-in's spec with its random start first and the two after, each chain its own island, its study under
   `study_design.beside` so no study list reads it (no score, zone, class or push). The fleet gives it the blind
   ladder's share; the read-in's laws go in, read to its size on its seeds; its readings join the dex, its chains from
   empty and random drawn from the read-in's streams, so the dex's check reads them. A second press adds nothing.

## Tests

`tests/unit/test_each_start_s_numbers_are_kept_with_its_rung.py` (the analyzer on 823's real metrics too),
`tests/integration/test_each_start_s_numbers_fill_the_rung_summaries_written_before_postgres.py`,
`tests/integration/test_the_read_in_runs_the_longer_chain_its_record_ran_postgres.py` (the hex name, the own part,
the campaign beside), the slice's rows (at least one start read), and the three pages' smoke and browser checks.

## For the operator

- **956 goes into 186's folder**: its next dex names every law by a code and carries each start.
- **Press "run the ladder and ring beside the read-in" on the Dex page once 186 is done**, then send its bundle and
  dex with 185's bundle and dex 185.
- **957**: the one recompute, a reading a size above each law's own here (on dex 186, 505 readings of 296 laws, about
  105 chain-hours as recorded, plus probes); 187 brought up to date; the rest of 955's findings.

## Verification

4676 passed, 41 skipped in 1568.58s (3 lanes at once)
