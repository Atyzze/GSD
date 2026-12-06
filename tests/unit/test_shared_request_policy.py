from graph_scale_dynamics.infrastructure.request_policy import allowed_hostname, request_hostname, route_path


def test_shared_parsing_and_explicit_edge_policies():
    assert request_hostname({"Host": "[::1]:8000"}) == "::1"
    assert request_hostname({"Host": "EXAMPLE.COM:8000"}) == "example.com"
    assert route_path("/gsd/candidate?x=1", "/gsd") == "/candidate"
    assert route_path("/gsd-extra", "/gsd") == "/gsd-extra"
    assert not allowed_hostname("example.com.", ["example.com"], "0.0.0.0")
    assert allowed_hostname("example.com.", ["example.com"], "0.0.0.0", normalize_names=True)
    assert not allowed_hostname("other.example", ["example.com"], "0.0.0.0", normalize_names=True)
