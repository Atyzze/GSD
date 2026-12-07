# Build 985: the door, kept simple

**Type: the dashboard's door** (the operator, 2026-12-06 14:25: "keep it simple"; 15:08, with 984's archive: "next
build please"). Made on 984 by `docs/agent/PLAN_985_993.md`, "The login" and "A press". No frozen source is touched
(78 frozen, 0 drifted), the schema is 966's, no output of a law moves (`tools/outputs_of_a_law.py --against` the record
written here on the untouched 984 tree: 0 changed) and `tests/fixtures/committed_readings.json` does not move.

## What it changes on a host

- **The browser keeps the admin token.** The admin link opened once is accepted, kept by the browser and gone from the
  address; every page and new tab is admin until **sign out** on the top bar, which signs every tab of that browser
  out, or until the next start, whose link the old token does not survive: the page lets it go and says so.
- **`?snek=` is a tab's login.** The passphrase leaves the address at once, is kept for that tab only and ends with
  it; a new tab is a viewer. The server says which kind a token is (`/api/access`, `by`), so the browser never keeps
  a passphrase, however it was typed.
- **One passphrase file for every study.** `.admin-passphrase` is looked for in the folder, then in each folder above
  it; the nearest decides, and an empty one turns it off for its folder alone. A file above is taken only when the
  fleet's own user owns it. System, "Who may change the fleet", tells an admin whether one is in force and from which
  file, never its text.
- **A wrong token waits a second, one at a time.** The plan said a fixed second, counted, no table of addresses, no
  lockout. A second each would not have held: the API answers on 16 threads, so sixteen guesses at once would have
  slept on all of them and stopped the dashboard for everyone. So one wrong token waits; while it does, nothing but
  this run's admin link is judged, and the rest is told to try again, which the page does by itself. Guesses come one
  a second from everywhere together and are counted on the System page. The cost: while someone keeps guessing, a
  passphrase login is mostly told to try again; the admin link never is. No address is kept, nobody is locked out.
- **A page asks before it uses a token**: one request offers it, and only an accepted token rides on the rest.
- **A refused press says why in its row**, in the server's words, until that row is pressed again. A press a rule
  will refuse is greyed beforehand, the reason on it and once under the table (`push.press_refusal`, the rule
  `press_campaign` itself applies; a read that writes nothing).
- **With no token the law page greys its controls**, as the other pages do.
- **A standing control's page says it is one**, by its label, and names its two starts: from empty and from its
  answer. The table that called the lattice's chain "random" names it by the lattice.

## What was found on the way

- **The press on C8-G1 is refused as 984 read it**, now run: the standing controls' chains are four times the base
  length where the push's campaign runs the base, so the keys differ at every size.
- **Why `test_a_restart_makes_a_new_admin_link` failed in a detached lane** (928: "not explained"; again on the
  untouched 984 tree here: 1 failed, 4,888 passed). A shell with no job control starts `&` with signal 2 ignored,
  every child inherits it, and the fleet the test starts never hears its Ctrl-C. The release sets its own handler,
  which is why its gate passed. `tools/test_suite.py` now starts every lane with the signals a terminal gives.

## What it does not do

- The fleet ladder's work cell keeps one unit a cell: the operator has not asked for each number in its own.
- A passphrase login has no clock: "for a while" is the tab's life until they name a time.
- No pull request is opened: 938 to 984 stand as their archives, and this session was not asked to push.

## The tests

`tests/unit/test_the_door_in_a_browser.py` is the plan's acceptance, in Chromium against the real web and API
processes: the admin link opened once; a law page in a new tab with no token in its address, a press accepted; a
refused press saying why in its row; a rule's refusal greyed; sign out greying the controls in both tabs; a passphrase
login that ends with its tab; a wrong token held a second and sent on one request only. Beside it:
`test_the_browser_keeps_the_admin_token.py`, `test_a_wrong_token_waits_and_only_one_waits_at_a_time.py`,
`test_one_passphrase_file_above_the_studies_serves_each.py`,
`test_a_press_a_rule_refuses_is_known_before_it_is_pressed.py`, `test_a_detached_lane_hears_an_interrupt.py`.

## Verification

4919 passed, 41 skipped in 1436.42s (3 lanes at once)
