# Build 1022: a class's whole exploration in its own campaigns, a class held by its words

**Type: the focus and the Explorer, at the operator's words of 2026-12-08 12:29 and 14:11** ("1 campaign per class
and a law can thus only be in 1 campaign at a time"; "keep the law where it was originally found, the class's campaign
would indeed create its own dedicated campaign to explore its first/original law"). Made on 1021. No engine, no
schema, no frozen source; no run, decision or reading of a law changes; no output of a law moves
(`tools/outputs_of_a_law.py --against` 1021's: 0 outputs changed, both engines).

## What changed

- **The zone's search runs in the class's own campaigns.** 1014 gave a class its neighbourhoods (N) and seeds (S);
  now the zone's edges (E) and their verification on the record's seeds (V) are the class's too
  (`focus.SEARCH_PARTS`): when the focus takes a class, the search campaigns of the class before it are set aside
  (those made before any class kept as the shared ones), and the zone search makes the class's own when it first
  needs one (`zone_search.campaign`, `edges_campaign`, recording it with `focus.owned_by_the_class`, its search seed
  salted by the class). A class taken up again finds its search where it ran. **A class's every run of its
  exploration is in its own campaigns.**
- **A class is held by its words** (`focus.class_key`): its eight settled words as the register keys them
  (`names.class_key`), its number only naming it (`focus.class_label`, the campaigns' names say `C<n>`). A class
  numbered after its campaigns began keeps one key; one held under `C<n>` by 1014 to 1021 is moved under its words with
  its campaigns the first time it is taken again (`_held_under_its_words`). A law no class has numbered is held under
  its own label until it has one, as at 1014.
- **The Explorer names a law's class campaigns** beside the campaign it was found in (the field
  `class_campaigns`, "N 13, S 14, E 21", `study_explorer.class_campaigns_of` from the folder's focus and register;
  `with_class_campaigns`; filled when the bundle is written).

## Not made here, and why

- **The push stays one campaign.** The plan put the push per class too; the push list is the operator's queue across
  classes, a pushed law's ladder runs in the campaign its push began in, and moving it with the class in focus would
  strand a push in flight. It stays shared; whether it should follow the law's class is asked in
  `docs/ROADMAP.md`, "Questions for the operator".
- **The Dex page as the register** is page work planned since 1007 (`docs/agent/PLAN_1007.md`), left as it stands: the
  register is the folder's (`class_register.json` in every bundle since 1013).

## Duplicates folded

- **A class's key twice** (`C<n>` in the focus, the words in the register): one, the register's words.

## The tests

- `tests/unit/test_a_class_runs_in_its_own_campaigns.py`: a class keyed by its words and named by its number, one
  held under its number before 1022 moved under its words with its campaigns; the zone search's campaigns the class's
  own (the shared ones kept, another class's search in a campaign of its own, a class taken up again where it ran,
  the push left the operator's queue); the Explorer naming a law's class campaigns beside where it was found. The
  three tests of 1014 pass unchanged.
- `tests/integration/test_a_register_of_this_host_and_science_is_read_in_with_no_law_run_again_postgres.py` (918) read
  a zone's centre in the shared edges campaign; its class's search now runs in the class's own, and the test finds the
  centre read there (the first gate of 1022 failed on it, the tree back at 1021, no number spent).

## Verification

5134 passed, 41 skipped in 1966.55s (3 lanes at once)
