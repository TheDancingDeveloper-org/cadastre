"""VPN collector (Tailscale).

Supplies `network` membership and `reachable_from`. Note the vocabulary
boundary: the word *tailnet* appears in this file and nowhere else. What leaves
is `network: {class: private}` (DESIGN §2.4).

Must run where it can reach the API; the device list comes from the control
plane, not from the local daemon, so the collector host does not need to be on
the tailnet itself.
"""

from __future__ import annotations

import sys
from datetime import UTC, datetime
from typing import Any

from cadastre.core.provenance import format_timestamp
from cadastre.plugins.collectors import serve_collector
from cadastre.plugins.collectors.http import Endpoint, get_json
from cadastre.plugins.protocol import Reply, Request, ok

NAME = "vpn-tailscale"
VERSION = "1"
CAPABILITIES = ("Network",)

DEFAULT_ENDPOINT = "https://api.tailscale.com"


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


def _collect(request: Request) -> Reply:
    endpoint = Endpoint.from_config({"endpoint": DEFAULT_ENDPOINT, **request.config})
    scope = request.config.get("tailnet") or "-"
    payload = get_json(endpoint, f"/api/v2/tailnet/{scope}/devices", {"fields": "all"})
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
