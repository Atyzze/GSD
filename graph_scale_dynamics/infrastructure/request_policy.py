import ipaddress
from urllib.parse import urlparse

LOOPBACK_HOSTNAMES = frozenset({"127.0.0.1", "localhost", "::1", ""})
ADMIN_TOKEN_HEADER = "X-GSD-Admin-Token"
WRONG_TOKEN_WAIT_SECONDS = 1.0


def request_hostname(headers):
    host = (headers.get("Host") or "").strip().lower()
    if host.startswith("[") and "]" in host:
        return host[1:host.index("]")]
    return host.rsplit(":", 1)[0] if host.count(":") == 1 else host


def allowed_hostname(hostname, allowed_hosts, bind_host, *, normalize_names=False):
    hostname = (hostname or "").strip().lower()
    allowed = set(allowed_hosts)
    if normalize_names:
        hostname = hostname.rstrip(".")
        allowed = {str(host).strip().lower().rstrip(".") for host in allowed}
    if hostname in LOOPBACK_HOSTNAMES or hostname in allowed:
        return True
    if bind_host not in ("0.0.0.0", "::", "") and hostname == bind_host.lower():
        return True
    try:
        address = ipaddress.ip_address(hostname)
    except ValueError:
        return False
    return bool(address.is_loopback or address.is_private or address.is_link_local)


def route_path(request_path, base_path):
    path = urlparse(request_path).path
    if base_path and (path == base_path or path.startswith(base_path + "/")):
        path = path[len(base_path):] or "/"
    return path
