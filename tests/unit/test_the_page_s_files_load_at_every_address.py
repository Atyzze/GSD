from __future__ import annotations

import http.client
import re
import threading
from urllib.parse import urljoin, urlsplit

import pytest

from graph_scale_dynamics.services.web import main as web


@pytest.mark.parametrize("base", ["", "/gsd"])
def test_every_file_the_shell_names_is_answered_from_every_address_it_is_served_at(base: str):
    server = web.BoundedThreadingHTTPServer(("127.0.0.1", 0), web.build_handler(
        api_host="127.0.0.1", api_port=1, bind_host="127.0.0.1", allowed_hosts=(), base_path=base, report_root=None))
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
            address = f"http://127.0.0.1:{port}{base}{page}"
            status, kind, shell = asked(base + page)
            assert status == 200 and kind.startswith("text/html") and "__GSD_" not in shell, page
            named = re.findall(r'(?:src|href)="([^"#]*assets/[^"]+)"', shell)
            assert len(named) >= 7, page
            for name in named:
                path = urlsplit(urljoin(address, name)).path
                if path not in answers:
                    answers[path] = asked(path)[:2]
                want = "text/css" if path.endswith(".css") else "text/javascript"
                assert answers[path][0] == 200 and answers[path][1].startswith(want), (page, name, answers[path])
        assert {path.rsplit("/", 1)[0] for path in answers} == {base + "/assets"}
    finally:
        server.shutdown()
        server.server_close()
