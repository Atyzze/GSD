from __future__ import annotations

import http.client
import re
import threading
from urllib.parse import urljoin, urlsplit

import pytest

from graph_scale_dynamics.services.web import main as web


@pytest.mark.parametrize("base,taken_away", [("", ""), ("/gsd", ""), ("", "/research"), ("/research", "/research")],
                         ids=["direct", "told its prefix", "behind a proxy that takes its prefix away",
                              "told its prefix, behind a proxy that takes it away"])
def test_every_file_the_shell_names_is_answered_from_every_address_it_is_served_at(base: str, taken_away: str):
    outside = taken_away or base
    server = web.BoundedThreadingHTTPServer(("127.0.0.1", 0), web.build_handler(
        api_host="127.0.0.1", api_port=1, bind_host="127.0.0.1", allowed_hosts=(), base_path=base, reports=None))
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    port = server.server_address[1]

    def asked(path: str) -> tuple[int, str, str]:
        conn = http.client.HTTPConnection("127.0.0.1", port, timeout=20)
        try:
            conn.request("GET", path)
            answer = conn.getresponse()
            return answer.status, answer.getheader("Content-Type") or "", answer.read().decode("utf-8", "replace")
        finally:
            conn.close()

    try:
        answers: dict[str, tuple[int, str]] = {}
        for page in sorted(web.SPA_SHELL_PATHS) + ["/class/9", "/class/9/"]:
            address = f"http://127.0.0.1:{port}{outside}{page}"
            status, kind, shell = asked(outside[len(taken_away):] + page)
            assert status == 200 and kind.startswith("text/html") and "__GSD_" not in shell, page
            named = re.findall(r'(?:src|href)="([^"#]*assets/[^"]+)"', shell)
            assert len(named) >= 7, page
            routed = re.findall(r'data-gsd-route="([^"]+)" href="([^"]+)"', shell)
            assert routed and all(urlsplit(urljoin(address, href)).path == outside + route for route, href in routed), page
            for name in named:
                path = urlsplit(urljoin(address, name)).path
                if path not in answers:
                    assert path.startswith(outside + "/assets/"), (page, name, path)
                    answers[path] = asked(path[len(taken_away):])[:2]
                want = "text/css" if path.endswith(".css") else "text/javascript"
                assert answers[path][0] == 200 and answers[path][1].startswith(want), (page, name, answers[path])
        law = "ad81" * 16
        for page in ("/candidate", f"/law/{law}", f"/law/{law}/"):
            status, kind, shell = asked(outside[len(taken_away):] + page)
            named = re.findall(r'(?:src|href)="([^"#]*assets/[^"]+)"', shell)
            assert status == 200 and kind.startswith("text/html") and len(named) == 4 and "candidateView" in shell, page
            for path in {urlsplit(urljoin(f"http://127.0.0.1:{port}{outside}{page}", name)).path for name in named}:
                assert path.startswith(outside + "/assets/"), (page, path)
                answers[path] = answers.get(path) or asked(path[len(taken_away):])[:2]
                assert answers[path][0] == 200 and answers[path][1].startswith("text/css" if path.endswith(".css") else "text/javascript"), (page, path, answers[path])
        assert asked(f"{base}/law/")[0] == asked(f"{base}/law/no-law")[0] == 404
        assert {path.rsplit("/", 1)[0] for path in answers} == {outside + "/assets"}
    finally:
        server.shutdown()
        server.server_close()
