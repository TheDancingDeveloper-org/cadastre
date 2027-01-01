"""VPN collector (Tailscale).

Supplies `network` membership and `reachable_from`. Note the vocabulary
boundary: the word *tailnet* appears in this file and nowhere else. What leaves
is `network: {class: private}` (DESIGN §2.4).

Must run where it can reach the API; the device list comes from the control
plane, not from the local daemon, so the collector host does not need to be on
the tailnet itself.
"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import replace
from datetime import UTC, datetime
from typing import Any

from cadastre.core.provenance import format_timestamp
from cadastre.plugins.collectors import serve_collector
from cadastre.plugins.collectors.http import (
    Endpoint,
    HttpError,
    get_json,
    open_no_redirects,
)
from cadastre.plugins.collectors.http import _from_status as from_status
from cadastre.plugins.protocol import Reply, Request, ok

NAME = "vpn-tailscale"
VERSION = "1"
CAPABILITIES = ("Network",)

DEFAULT_ENDPOINT = "https://api.tailscale.com"
OAUTH_TOKEN_URL = f"{DEFAULT_ENDPOINT}/api/v2/oauth/token"


def _liveness(item: dict[str, Any]) -> dict[str, Any]:
    """The tailnet's own view of a device: is it up, when was it last seen,
    where does it answer, and what is it (#34). Carried as evidence, not as
    neutral host fields — the model has no home for any of it, and a node the
    control plane reports as long-gone must not read as a current host.
    """
    evidence: dict[str, Any] = {}
    online = item.get("connectedToControl", item.get("online"))
    if isinstance(online, bool):
        evidence["online"] = online
    if isinstance(item.get("sshEnabled"), bool):
        evidence["ssh"] = item["sshEnabled"]
    last_seen = item.get("lastSeen") or item.get("last_seen")
    if isinstance(last_seen, str) and last_seen:
        evidence["last_seen"] = last_seen
    addresses = [
        str(address)
        for address in item.get("addresses") or []
        if isinstance(address, str) and address
    ]
    if addresses:
        evidence["addresses"] = addresses
    os_name = item.get("os")
    if isinstance(os_name, str) and os_name:
        evidence["os"] = os_name
    return evidence


def transform(payload: Any, options: dict[str, Any]) -> dict[str, Any]:
    """Device list -> a network entity and the hosts reachable from it."""
    network_id = str(options.get("network") or "vpn-0")
    id_map = options.get("id_map") or {}
    devices = payload.get("devices") if isinstance(payload, dict) else payload
    hosts = []
    for item in devices or []:
        if not isinstance(item, dict):
            continue
        hostname = str(item.get("hostname") or "").rstrip(".")
        dns_name = str(item.get("name") or "").rstrip(".")
        short_name = (dns_name or hostname).split(".")[0]
        if not short_name:
            continue
        host_id = str(id_map.get(short_name, short_name))
        entity: dict[str, Any] = {
            "id": host_id,
            "role": str(options.get("role") or "server"),
            "reachable_from": [network_id],
        }
        tags = [
            str(tag).removeprefix("tag:")
            for tag in item.get("tags") or []
            if isinstance(tag, str)
        ]
        if tags:
            entity["tags"] = sorted(tags)
        liveness = _liveness(item)
        names = {hostname, dns_name, short_name}
        aliases = sorted((names | set(liveness.get("addresses", []))) - {"", host_id})
        if aliases:
            entity["aliases"] = aliases
        if liveness:
            entity["x-tailscale"] = liveness
        hosts.append(entity)
    hosts.sort(key=lambda h: str(h["id"]))
    return {
        "entities": {
            "network": [{"id": network_id, "class": "private"}],
            "host": hosts,
        }
    }


def _oauth_endpoint(endpoint: Endpoint, config: dict[str, Any]) -> Endpoint:
    if endpoint.base_url != DEFAULT_ENDPOINT:
        raise HttpError("invalid_config", "Tailscale OAuth requires the Tailscale API")
    client_id = os.environ.get(str(config.get("oauth_client_id_env") or ""))
    client_secret = os.environ.get(str(config.get("oauth_client_secret_env") or ""))
    if not client_id or not client_secret:
        raise HttpError(
            "invalid_config", "Tailscale OAuth requires both credential variables"
        )
    data = urllib.parse.urlencode(
        {
            "grant_type": "client_credentials",
            "client_id": client_id,
            "client_secret": client_secret,
        }
    ).encode("ascii")
    token_request = urllib.request.Request(OAUTH_TOKEN_URL, data=data, method="POST")
    try:
        with open_no_redirects(token_request, timeout=endpoint.timeout) as response:
            payload = json.load(response)
    except urllib.error.HTTPError as exc:
        raise from_status(exc.code, OAUTH_TOKEN_URL, exc.headers) from exc
    except OSError as exc:
        raise HttpError(
            "unreachable", "Tailscale OAuth endpoint unavailable", retryable=True
        ) from exc
    except ValueError as exc:
        raise HttpError("internal", "Tailscale OAuth response was not JSON") from exc
    token = payload.get("access_token") if isinstance(payload, dict) else None
    if (
        not isinstance(token, str)
        or not token
        or not token.isascii()
        or not token.isprintable()
    ):
        raise HttpError(
            "internal", "Tailscale OAuth response lacked a usable access token"
        )
    return replace(
        endpoint,
        token=token,
        header="Authorization",
        scheme="Bearer",
        verify_tls=True,
        allow_redirects=False,
    )


def _collect(request: Request) -> Reply:
    config = request.config
    use_oauth = "oauth_client_id_env" in config or "oauth_client_secret_env" in config
    endpoint = Endpoint.from_config(
        {"endpoint": DEFAULT_ENDPOINT, **config}, required=not use_oauth
    )
    if use_oauth:
        endpoint = _oauth_endpoint(endpoint, config)
    scope = request.config.get("tailnet") or "-"
    tailnet = urllib.parse.quote(str(scope), safe="")
    payload = get_json(
        endpoint, f"/api/v2/tailnet/{tailnet}/devices", {"fields": "all"}
    )
    return ok(
        transform(payload, request.config), format_timestamp(datetime.now(tz=UTC))
    )


def main() -> int:
    return serve_collector(
        name=NAME,
        version=VERSION,
        capabilities=CAPABILITIES,
        methods={
            "network.list": _collect,
            "network.members": _collect,
        },
    )


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
