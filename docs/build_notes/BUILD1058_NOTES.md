# Build 1058: what every class's central law must hold

**Type: the register asks, the dex says; nothing runs yet** (the operator, 17:49 on the 11th: healing "should become
part of the general set of measurements that are asked/required/stored of every single central law of every class,
and when a new test/metric/probe is added that hasnt been filled in the dex yet it needs to automatically detect
missing measurements or outdated ones and start revalidating it"; `docs/agent/PLAN_1049.md`, "The operator's word of
17:49"). Made on 1057. No law, score, class or decision moves; the folder starts filling what is owed at 1059.

## What changed

- **The register asks** (`gsd-measurement-register-3`): every entry has `of_central_laws`, none or a requirement of
  each class's central law: its sizes, its seeds, its version, where it reads from, the function that reads it
  (`reads`) and the one that sums a size up for the dex (`said`). The first: **healing of the law's own space at
  1,024, 4,096 and 16,384, three seeds, version `gsd-own-space-healing-1+own_space_healing_criterion_3`**
  (`own_space_healing.VERSION`, its contract and the criterion in force; a test holds the register's version equal to
  the code's, so changing the reading changes the version and every reading held at the old one turns outdated). The
  register's page has a section "What every class's central law must hold"; its references, `reads` and `said`
  included, must point at code that exists.
- **The store** (`graph_scale_dynamics/artifact_store/central_store.py`, `gsd-central-store-1`), the blob root's
  sibling `central/`: one file a requirement, version, law, size and seed, written once, the records of every start.
- **The overview** (`graph_scale_dynamics/observability/central_held.py`, `gsd-central-held-1`): each central law of a
  dex's class table, each requirement **held** (every size on as many seeds at the version in force), **partial**,
  **outdated** (read only at another version) or **missing**, size by size, with what is owed; and each size's
  summary (for healing, each start's words at 250 and 2,500 sweeps and its distances, `own_space_screen.summary_of`).
  The folder's dex carries it as `central` (read from the folder's store and from the dexes read in), the dex press
  carries its parts', and a dex read in counts as held where its version is in force. The dex flag's class table
  carries each centre's statuses, the requirements and their counts.
- **The Dex page**: the register's class table has a column "what its centre must hold", each requirement's status
  and its sizes, and the caption counts the centres held, partial, outdated and missing.
- `tools/central_laws.py`: `show` (the overview of a dex, with a store if given), `owed` (what is missing or outdated,
  smallest size first), `keep` (the own-space screen's records into a store, a seed once all its starts are read).

## Read on the dex of 14:56 with the screen's readings

The screen of 1057 kept in a store (`tools/central_laws.py keep`, 45 seeds whole) and the dex of 14:56:19Z read
against it (`show`): **63 central laws, healing held at 1,024 on all three seeds for 14 of them (C1 to C14), on
fewer for 2 (C15, C30), and missing at 4,096 and 16,384 for every one**: 0 held whole, 16 partial, 47 missing; 175
sizes owed (`owed`), the smallest first. The dex's central section, with the sixteen sizes' summaries, is 110 KB as
indented JSON; at its three sizes for all 63 laws it would be about 0.6 MB beside the 6.8 MB of the dex's files, its
distances kept to three figures. On the folder, nothing is held until 1059 reads it there: the dex of the host's next
write says 63 missing.

## The tests

- `tests/unit/test_every_class_s_central_law_holds_what_the_register_asks_of_it.py`: the store writes each reading
  once and lists what it holds by version and size; held, partial, outdated and missing size by size; a version
  changed turns every reading outdated; the dex says each central law's readings and the words of what it holds, and
  owes the smallest size first; a dex read in carries its readings and they count where their version is in force;
  the register asks healing at the version in force; the class table of the Dex page says what each centre holds; a
  store that cannot be read is said and never stops the dex.
- `tests/ui/dashboard_smoke.js`, 1058: the centres' column and its counts on the Dex page.
- `tests/integration/test_a_study_is_seeded_from_a_dex_and_writes_its_own_postgres.py`: the folder's dex and its flag
  carry the central section and the requirements.

## Verification

5380 passed, 41 skipped in 1848.55s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.80s (0:03:03)
