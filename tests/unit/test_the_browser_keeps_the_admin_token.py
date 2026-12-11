from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
UI = ROOT / "graph_scale_dynamics" / "resources" / "ui"
NODE = shutil.which("node")
TOKEN = "this-run-s-token"
PHRASE = "open-the-fleet"

pytestmark = pytest.mark.skipif(NODE is None, reason="node is not installed")

BROWSER = """
const stored = (broken) => { const held = new Map(); return {
  getItem: k => (held.has(k) ? held.get(k) : null),
  setItem: (k, v) => { if (broken) throw new Error('storage is off'); held.set(k, String(v)); },
  removeItem: k => { held.delete(k); }, held }; };
function open(url, localStorage, sessionStorage) {
  const location = {href: url};
  const history = {state: null, replaceState: (_s, _t, next) => { location.href = String(next); }};
  __DOOR__
  return {door: DOOR, at: () => location.href};
}
const seen = d => ({token: d.door.offered(), headers: d.door.headers(), carried: d.door.carried(), at: d.at(),
                    how: d.door.held.how, sure: d.door.held.sure, kept: d.door.held.kept, refused: d.door.held.refused});
"""


def _door() -> str:
    system = (UI / "system.js").read_text(encoding="utf-8")
    return system[system.index("  const DOOR = (() => {"):system.index("  let doorOpened = Promise.resolve();")]


def _node(script: str):
    out = subprocess.run([NODE, "-e", BROWSER.replace("__DOOR__", _door()) + script], capture_output=True, text=True,
                         timeout=60)
    assert out.returncode == 0, out.stderr[-3000:]
    return json.loads(out.stdout)


def test_the_admin_link_opened_once_is_kept_by_the_browser_and_a_new_tab_is_admin_with_no_token_in_its_address():
    found = _node(f"""
const local = stored(), out = {{}};
const first = open('https://www.example.org/research/#admin={TOKEN}', local, stored());
out.before = seen(first);
first.door.heard('{TOKEN}', 'current', 'link');
out.accepted = seen(first);
out.kept = local.getItem('gsd-admin');
const tab = open('https://www.example.org/research/candidate?candidate=abc&campaign=8', local, stored());
out.tab_before = seen(tab);
tab.door.heard('{TOKEN}', 'current', 'link');
out.tab = seen(tab);
console.log(JSON.stringify(out));
""")
    assert found["before"]["token"] == TOKEN and found["before"]["headers"] == {}, (
        "a token the run has not accepted yet rides on no request but the one that asks")
    assert found["accepted"]["headers"] == {"X-GSD-Admin-Token": TOKEN} and found["accepted"]["how"] == "link"
    assert found["accepted"]["at"] == "https://www.example.org/research/", "kept, it leaves the address"
    assert found["kept"] == TOKEN and found["accepted"]["carried"] == "", "and no link has to carry it"
    assert found["tab_before"]["token"] == TOKEN and found["tab_before"]["headers"] == {}
    assert found["tab"]["sure"] and found["tab"]["headers"] == {"X-GSD-Admin-Token": TOKEN}
    assert found["tab"]["at"] == "https://www.example.org/research/candidate?candidate=abc&campaign=8"


def test_a_passphrase_login_is_the_tab_s_and_ends_with_it():
    found = _node(f"""
const local = stored(), session = stored(), out = {{}};
const page = open('https://www.example.org/home?x=1&snek={PHRASE}#tab=2', local, session);
out.before = seen(page);
page.door.heard('{PHRASE}', 'current', 'passphrase');
out.accepted = seen(page);
out.in_tab = session.getItem('gsd-admin'); out.in_browser = local.getItem('gsd-admin');
out.reloaded = seen(open('https://www.example.org/top', local, session));
out.new_tab = seen(open('https://www.example.org/top', local, stored()));
console.log(JSON.stringify(out));
""")
    assert found["before"]["at"] == "https://www.example.org/home?x=1#tab=2", (
        "the passphrase leaves the query at once, so no later request, shared address or log line holds it")
    assert found["before"]["token"] == PHRASE and found["before"]["how"] == "passphrase"
    assert found["accepted"]["headers"] == {"X-GSD-Admin-Token": PHRASE}
    assert found["accepted"]["at"] == "https://www.example.org/home?x=1#tab=2"
    assert found["in_tab"] == PHRASE and found["in_browser"] is None, "the tab keeps it; the browser does not"
    assert found["reloaded"]["token"] == PHRASE and found["reloaded"]["how"] == "passphrase", "a reload stays signed in"
    assert found["new_tab"]["token"] == "" and found["new_tab"]["headers"] == {}, "a new tab is a viewer"


def test_where_the_server_says_passphrase_the_browser_never_keeps_it_however_it_came():
    found = _node(f"""
const local = stored(), session = stored();
const page = open('https://www.example.org/#admin={PHRASE}', local, session);
page.door.heard('{PHRASE}', 'current', 'passphrase');
console.log(JSON.stringify({{page: seen(page), in_tab: session.getItem('gsd-admin'), in_browser: local.getItem('gsd-admin')}}));
""")
    assert found["in_tab"] == PHRASE and found["in_browser"] is None and found["page"]["how"] == "passphrase"


def test_a_token_the_run_refuses_is_let_go_and_a_kept_one_is_tried_in_its_place():
    found = _node(f"""
const local = stored(), out = {{}};
const wrong = open('https://www.example.org/?snek=a-guess', local, stored());
out.again = wrong.door.heard('a-guess', 'stale', null);
out.wrong = seen(wrong);
local.setItem('gsd-admin', 'an-earlier-run-s-token');
const old = open('https://www.example.org/', local, stored());
out.old_again = old.door.heard('an-earlier-run-s-token', 'stale', null);
out.old = seen(old); out.forgotten = local.getItem('gsd-admin');
local.setItem('gsd-admin', '{TOKEN}');
const bookmark = open('https://www.example.org/#admin=an-earlier-run-s-token', local, stored());
out.bookmark_again = bookmark.door.heard('an-earlier-run-s-token', 'stale', null);
out.bookmark = seen(bookmark);
out.busy = (() => {{ const p = open('https://www.example.org/', local, stored()); p.door.heard('{TOKEN}', 'busy', null); return seen(p); }})();
console.log(JSON.stringify(out));
""")
    assert found["again"] is False and found["wrong"]["token"] == "" and found["wrong"]["refused"] == "passphrase"
    assert found["wrong"]["headers"] == {} and found["wrong"]["at"] == "https://www.example.org/"
    assert found["old"]["refused"] == "link" and found["forgotten"] is None, "an earlier run's link is forgotten"
    assert found["bookmark_again"] is True and found["bookmark"]["token"] == TOKEN, (
        "an old bookmark of an admin link does not sign a browser out that holds this run's")
    assert found["bookmark"]["at"] == "https://www.example.org/" and found["bookmark"]["sure"] is False
    assert found["busy"]["token"] == TOKEN and found["busy"]["refused"] == "", "not judged is not refused"


def test_a_browser_that_keeps_nothing_carries_the_token_in_its_links_as_before():
    found = _node(f"""
const page = open('https://www.example.org/?snek={PHRASE}', stored(true), stored(true));
page.door.heard('{PHRASE}', 'current', 'passphrase');
console.log(JSON.stringify(seen(page)));
""")
    assert found["kept"] is False and found["carried"] == PHRASE
    assert found["at"] == f"https://www.example.org/#admin={PHRASE}", "it rides in the fragment, which no server sees"
    assert found["headers"] == {"X-GSD-Admin-Token": PHRASE}


def test_sign_out_forgets_the_browser_s_token_and_the_tab_s_and_other_tabs_follow():
    found = _node(f"""
const local = stored(), session = stored(), out = {{}};
const page = open('https://www.example.org/#admin={TOKEN}', local, session);
page.door.heard('{TOKEN}', 'current', 'link');
const other = open('https://www.example.org/top', local, stored());
other.door.heard('{TOKEN}', 'current', 'link');
const typed = open('https://www.example.org/top?snek={PHRASE}', local, stored());
typed.door.heard('{PHRASE}', 'current', 'passphrase');
page.door.signOut();
out.page = seen(page); out.kept = local.getItem('gsd-admin');
out.other_changed = other.door.elsewhere(null); out.other = seen(other);
out.typed_changed = typed.door.elsewhere(null); out.typed = seen(typed);
const viewer = open('https://www.example.org/', local, stored());
out.viewer_changed = viewer.door.elsewhere('{TOKEN}'); out.viewer = seen(viewer);
out.same = viewer.door.elsewhere('{TOKEN}');
console.log(JSON.stringify(out));
""")
    assert found["page"]["token"] == "" and found["page"]["headers"] == {} and found["kept"] is None
    assert found["other_changed"] is True and found["other"]["token"] == "" and found["other"]["headers"] == {}
    assert found["typed_changed"] is False and found["typed"]["token"] == PHRASE, "a passphrase tab is its own"
    assert found["viewer_changed"] is True and found["viewer"]["token"] == TOKEN and found["viewer"]["sure"] is False, (
        "a tab open before the link was opened elsewhere takes it up, and asks before it uses it")
    assert found["same"] is False


TOP_BAR = """
const badge = {hidden: true, textContent: '', className: '', title: ''}, out = {hidden: true}, door = {innerHTML: ''};
const document = {documentElement: {dataset: {}}, getElementById: id => ({gsdAdmin: badge, gsdSignOut: out, gsdDoor: door})[id] || null};
const api = p => p, pageName = () => 'home', esc = v => String(v ?? ''), fmt = n => Number(n || 0).toLocaleString();
const asked = [];
let answer = null, waits = 0;
const fetch = async (path, given) => { asked.push(given.headers['X-GSD-Admin-Token'] || null);
  const now = typeof answer === 'function' ? answer() : answer;
  if (now === 'down') throw new Error('down');
  return {ok: true, json: async () => now}; };
const setTimeout = (run) => { waits += 1; run(); };
const page = open(__URL__, stored(), stored());
const DOOR = page.door;
__BAR__
const shows = () => ({admin: document.documentElement.dataset.admin, hidden: badge.hidden, text: badge.textContent,
                      cls: badge.className, sign_out_hidden: out.hidden, door: door.innerHTML, sent: DOOR.headers()});
"""


def _bar(url: str, script: str):
    system = (UI / "system.js").read_text(encoding="utf-8")
    bar = system[system.index("  const ADMIN_SAYS = {"):system.index("  try { paintAccess(); } catch (_) {}\n  doorOpened = refreshAccess()")]
    bar = system[system.index("  const GET_DEADLINE_MS"):system.index("  const BOXES = new Map();")] + bar
    return _node(TOP_BAR.replace("__URL__", json.dumps(url)).replace("__BAR__", bar) + script)


def test_the_top_bar_says_who_the_page_is_and_offers_sign_out_only_to_an_admin():
    told = {"refused": {"stale": 0, "none": 2}, "guesses": {"wrong": 3, "not_judged": 1, "wait_seconds": 1},
            "admin_rule": "the rule"}
    found = _bar(f"https://www.example.org/#admin={TOKEN}", f"""
(async () => {{
  const results = {{}};
  answer = Object.assign({{link: 'current', by: 'link', passphrase: {{said: 'in force, from /data/GSD/.admin-passphrase, a folder above this one'}}}}, {json.dumps(told)});
  await refreshAccess(); results.link = shows();
  answer = 'down'; await refreshAccess(); results.down = shows();
  answer = Object.assign({{link: 'stale', by: null}}, {json.dumps(told)});
  await refreshAccess(); results.stale = shows();
  await refreshAccess(); results.after = shows();
  results.asked = asked.slice();
  await signOut(); results.signed_out = shows();
  console.log(JSON.stringify(results));
}})();
""")
    assert found["link"]["admin"] == "current" and found["link"]["text"] == "admin" and found["link"]["cls"] == "gsd-admin-link ok"
    assert found["link"]["sign_out_hidden"] is False and found["link"]["sent"] == {"X-GSD-Admin-Token": TOKEN}
    assert "in force, from /data/GSD/.admin-passphrase" in found["link"]["door"] and "3 since this run began" in found["link"]["door"]
    assert TOKEN not in found["link"]["door"]
    assert found["down"] == found["link"], "an unreachable API changes nothing the page last knew"
    assert found["stale"]["admin"] == "stale" and "earlier run" in found["stale"]["text"] and found["stale"]["cls"] == "gsd-admin-link warn"
    assert found["stale"]["sign_out_hidden"] is True and found["stale"]["sent"] == {}
    assert found["after"]["admin"] == "stale", "the page goes on saying why it is no longer admin"
    assert found["asked"] == [TOKEN, TOKEN, TOKEN, None], "a token let go is offered to no later request"
    assert found["signed_out"]["admin"] == "none" and found["signed_out"]["hidden"] is True


def test_a_passphrase_s_tab_says_so_and_a_wrong_one_says_it_was_not_taken():
    found = _bar(f"https://www.example.org/?snek={PHRASE}", """
(async () => {
  const results = {};
  let turn = 0;
  answer = () => (turn++ === 0 ? {link: 'busy'} : {link: 'current', by: 'passphrase'});
  await refreshAccess(); results.taken = shows(); results.waits = waits; results.asked = asked.slice();
  answer = {link: 'stale'}; await refreshAccess(); results.wrong = shows();
  console.log(JSON.stringify(results));
})();
""")
    assert found["waits"] == 1 and found["asked"] == [PHRASE, PHRASE], "not judged while another's guess waited: asked again"
    assert found["taken"]["admin"] == "current" and found["taken"]["text"] == "admin, this tab"
    assert found["taken"]["sign_out_hidden"] is False
    assert found["wrong"]["admin"] == "stale" and found["wrong"]["text"] == "passphrase not taken"
    assert found["wrong"]["sent"] == {} and PHRASE not in found["wrong"]["door"]


def test_a_viewer_is_shown_no_badge_and_asked_nothing_twice():
    found = _bar("https://www.example.org/", """
(async () => {
  answer = {link: 'none', refused: {stale: 0, none: 0}, guesses: {wrong: 0, not_judged: 0, wait_seconds: 1}};
  await refreshAccess(); const first = shows();
  answer = 'down'; await refreshAccess();
  console.log(JSON.stringify({first, then: shows(), waits, asked}));
})();
""")
    assert found["first"]["admin"] == "none" and found["first"]["hidden"] is True and found["first"]["sign_out_hidden"] is True
    assert "a viewer" in found["first"]["door"] and "passphrase" not in found["first"]["door"].split("wrong tokens")[0]
    assert found["then"] == found["first"] and found["waits"] == 0 and found["asked"] == [None, None]


def test_an_answer_that_names_no_link_lets_go_of_nothing():
    found = _bar(f"https://www.example.org/#admin={TOKEN}", """
(async () => {
  answer = {link: 'current', by: 'link'}; await refreshAccess(); const before = shows();
  answer = {}; await refreshAccess();
  console.log(JSON.stringify({before, after: shows(), waits}));
})();
""")
    assert found["after"] == found["before"] and found["after"]["admin"] == "current", (
        "a proxy's empty answer is no word of the run's: the browser's token stays")
    assert found["waits"] == 0, "and a page that is sure of its token does not ask again in a hurry"
