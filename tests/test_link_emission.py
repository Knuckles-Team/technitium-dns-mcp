"""DNS records join the network-edge link by record name (CONN-TECHNITIUM-DNS-MCP-R004)."""

from __future__ import annotations

import asyncio
from types import SimpleNamespace
from typing import Any

import pytest
from scion_sdk.links import get_contract, normalize_key

from technitium_dns_mcp.kg_ingest import (
    ingest_record_links,
    ingest_records,
    link_records,
    record_fqdn,
)

CONTRACT = "network-edge-link"
ZONE = "example.test"
RESPONSE = {
    "status": "ok",
    "response": {
        "records": [
            {
                "name": "WWW.Example.test",
                "type": "A",
                "ttl": 60,
                "rData": {"ipAddress": "192.0.2.1"},
            },
            {
                "name": "api",
                "type": "CNAME",
                "ttl": 60,
                "rData": {"cname": "www.example.test"},
            },
            {
                "name": "@",
                "type": "MX",
                "ttl": 60,
                "rData": {"exchange": "mail.example.test"},
            },
            {"name": "bad name", "type": "TXT", "ttl": 60, "rData": {"text": "v=spf1"}},
        ]
    },
}


def _node(key: str) -> str:
    return f"linkkey:{CONTRACT}:{key}"


class _Ingest:
    def __init__(self) -> None:
        self.change_sets: list[Any] = []

    async def submit(self, binding: Any, change_set: Any) -> Any:
        self.change_sets.append(change_set)
        return SimpleNamespace(
            affected_count=len(change_set.entities),
            relationship_count=len(change_set.relationships),
        )


@pytest.mark.spec("CONN-TECHNITIUM-DNS-MCP-R004")
def test_a_record_name_is_qualified_by_its_zone() -> None:
    assert record_fqdn("www.example.test", ZONE) == "www.example.test"
    assert record_fqdn("api", ZONE) == "api.example.test"
    assert record_fqdn("@", ZONE) == ZONE
    assert record_fqdn("example.test.", ZONE) == ZONE


@pytest.mark.spec("CONN-TECHNITIUM-DNS-MCP-R004")
def test_records_mint_the_shared_hostname_keys_through_the_contract() -> None:
    contract = get_contract(CONTRACT)
    assert normalize_key(contract, "WWW.Example.test.") == "hostname:www.example.test"
    pairs = [
        ("r1", "WWW.Example.test."),
        ("r2", "*.example.test"),
        ("r3", "www.example.test"),
    ]
    keys, edges, refused = link_records(pairs)
    assert refused == 0
    assert {k["id"]: (k["contract"], k["key"]) for k in keys} == {
        _node("hostname:www.example.test"): (CONTRACT, "hostname:www.example.test"),
        _node("hostname:*.example.test"): (CONTRACT, "hostname:*.example.test"),
    }
    assert [(e["source"], e["target"], e["relationship"]) for e in edges] == [
        ("r1", _node("hostname:www.example.test"), "hasLinkKey"),
        ("r2", _node("hostname:*.example.test"), "hasLinkKey"),
        ("r3", _node("hostname:www.example.test"), "hasLinkKey"),
    ]


@pytest.mark.spec("CONN-TECHNITIUM-DNS-MCP-R004")
def test_an_unusable_name_is_refused_for_that_edge_not_the_ingestion() -> None:
    ingest = _Ingest()
    result = asyncio.run(ingest_record_links(RESPONSE, ZONE, ingest=ingest))
    assert result == {"nodes": 3, "edges": 3, "link_refusals": 1}
    (change_set,) = ingest.change_sets
    key_ids = {e.id for e in change_set.entities}
    assert key_ids == {
        _node("hostname:www.example.test"),
        _node("hostname:api.example.test"),
        _node("hostname:example.test"),
    }
    # The edges start at the ids ingest_records gave the records of the same response.
    assert {(r.source, r.target) for r in change_set.relationships} == {
        ("technitium:record:WWW.Example.test|A|0", _node("hostname:www.example.test")),
        ("technitium:record:api|CNAME|1", _node("hostname:api.example.test")),
        ("technitium:record:@|MX|2", _node("hostname:example.test")),
    }

    replay = _Ingest()
    asyncio.run(ingest_record_links(RESPONSE, ZONE, ingest=replay))
    assert [e.id for e in replay.change_sets[0].entities] == [
        e.id for e in change_set.entities
    ]
    empty = asyncio.run(
        ingest_record_links({"response": {"records": []}}, ZONE, ingest=_Ingest())
    )
    assert empty == {"nodes": 0, "edges": 0, "link_refusals": 0}


@pytest.mark.spec("CONN-TECHNITIUM-DNS-MCP-R004")
def test_the_served_declaration_reads_back() -> None:
    """``connector://resources`` serves the declaration and it parses again."""
    import json

    from fastmcp import Client
    from scion_sdk.connector import build_server
    from scion_sdk.manifest.sources import IngestSourceDeclaration

    async def read() -> str:
        server = build_server(
            "technitium_dns_mcp",
            command_args=["--transport", "stdio", "--auth-type", "none"],
        )[1]
        async with Client(server) as client:
            return (await client.read_resource("connector://resources"))[0].text

    declaration = IngestSourceDeclaration.model_validate(
        json.loads(asyncio.run(read()))
    )
    assert declaration.source("zones") is not None
