"""Native medulla ingestion for Technitium DNS records.

CONCEPT:AU-KG.ingest.enterprise-source-extractor. Connector-specific mappers emit
canonical node_type nodes and relationship edges through the
``scion_sdk.ingest`` knowledge-ingest facade, which owns the transaction
and raises ``IngestError`` when the authoritative engine cannot commit.
"""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

from scion_sdk.ingest import (
    ContractSource,
    KnowledgeIngest,
    SourceStream,
)
from scion_sdk.links import (
    HAS_LINK_KEY,
    LINK_KEY_NODE_TYPE,
    LinkContractError,
    declaration_problem,
    get_contract,
    key_node_id,
    normalize_key,
)

#: The local declaration the engine must have accepted: the connector's mappings.
_DECLARATION = Path(__file__).parent / "ontology" / "mappings" / "source.yaml"

#: The contract every binding of this connector runs under; its digest is the
#: SHA-256 of the shipped mapping declaration, so a changed declaration is
#: refused (``contract_not_accepted``) until the engine accepts the new one.
CONTRACT = ContractSource(digest=hashlib.sha256(_DECLARATION.read_bytes()).hexdigest())

STREAM = SourceStream.for_package(__package__.split(".")[0], "technitium", CONTRACT)


def _unwrap(resp: Any, key: str) -> list[dict[str, Any]]:
    """Pull a list out of a Technitium API response (``{status, response:{<key>:[...]}}``)."""
    if resp is None:
        return []
    data = resp
    if isinstance(resp, dict):
        data = resp.get("response", resp)
    if isinstance(data, dict):
        items = data.get(key)
    elif isinstance(data, list):
        items = data
    else:
        items = None
    if isinstance(items, dict):
        items = [items]
    return [i for i in (items or []) if isinstance(i, dict)]


def _zone_entity(zone: dict[str, Any], node: str | None) -> dict[str, Any]:
    name = zone.get("name")
    ent = {
        "id": f"technitium:zone:{name}",
        "node_type": "DnsZone",
        "name": name,
        "zoneType": zone.get("type"),
        "dnssecStatus": zone.get("dnssecStatus"),
        "disabled": zone.get("disabled"),
        "internal": zone.get("internal"),
        "technitiumId": name,
    }
    if node:
        ent["node"] = node
    return {k: v for k, v in ent.items() if v is not None}


async def ingest_zones(
    zones_resp: Any,
    *,
    node: str | None = None,
    ingest: KnowledgeIngest | None = None,
) -> dict[str, int]:
    """Map a ``list_zones`` response → ``:DnsZone`` (+ ``:DnsServerNode``) nodes and ingest."""
    zones = _unwrap(zones_resp, "zones")
    entities: list[dict[str, Any]] = []
    relationships: list[dict[str, Any]] = []
    node_id = f"technitium:node:{node}" if node else None
    if node_id:
        entities.append(
            {
                "id": node_id,
                "node_type": "DnsServerNode",
                "name": node,
                "technitiumId": node,
            }
        )
    for zone in zones:
        if not zone.get("name"):
            continue
        ent = _zone_entity(zone, node)
        entities.append(ent)
        if node_id:
            relationships.append(
                {"source": ent["id"], "target": node_id, "relationship": "hostedOnNode"}
            )
    return await STREAM.entities(entities, relationships, ingest=ingest)


def _render_rdata(rec: dict[str, Any]) -> str | None:
    """Best-effort flatten of a record's ``rData`` payload to a text value."""
    rdata = rec.get("rData")
    if rdata is None:
        return None
    if isinstance(rdata, str):
        return rdata
    if isinstance(rdata, dict):
        for k in (
            "ipAddress",
            "cname",
            "nameServer",
            "text",
            "value",
            "exchange",
            "target",
            "ptrName",
            "domain",
        ):
            if rdata.get(k):
                return str(rdata[k])
        # Fall back to a compact rendering of the whole payload.
        return ", ".join(f"{k}={v}" for k, v in rdata.items() if v is not None) or None
    return str(rdata)


#: The link contract every record takes part in, as a peer.
LINK_CONTRACT = "network-edge-link"


def record_fqdn(name: str, zone: str) -> str:
    """The fully qualified name of a record: a relative name or ``@`` joins its zone."""
    host, apex = name.strip().rstrip("."), zone.strip().rstrip(".")
    if host in ("", "@"):
        return apex
    if host.lower() == apex.lower() or host.lower().endswith("." + apex.lower()):
        return host
    return f"{host}.{apex}"


def link_records(
    pairs: list[tuple[str, str]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], int]:
    """Key nodes, ``hasLinkKey`` edges and the refusal count for ``(record id, fqdn)`` pairs.

    The key is the contract's own normalization; a name that is no usable key is
    refused for that edge alone and counted.
    """
    problem = declaration_problem(LINK_CONTRACT, "peer", "DnsRecord", HAS_LINK_KEY)
    if problem is not None:
        raise problem
    contract = get_contract(LINK_CONTRACT)
    keys: dict[str, dict[str, Any]] = {}
    edges: list[dict[str, Any]] = []
    refused = 0
    for record_id, fqdn in pairs:
        try:
            key = normalize_key(contract, fqdn)
        except LinkContractError:
            refused += 1
            continue
        node_id = key_node_id(contract, key)
        keys.setdefault(
            node_id,
            {
                "id": node_id,
                "node_type": LINK_KEY_NODE_TYPE,
                "contract": contract.name,
                "key": key,
            },
        )
        edges.append(
            {"source": record_id, "target": node_id, "relationship": HAS_LINK_KEY}
        )
    return list(keys.values()), edges, refused


def _record_id(name: Any, rtype: Any, idx: int) -> str:
    return f"technitium:record:{name}|{rtype}|{idx}"


async def ingest_records(
    records_resp: Any,
    zone: str,
    *,
    node: str | None = None,
    ingest: KnowledgeIngest | None = None,
) -> dict[str, int]:
    """Map a ``get_records`` response → ``:DnsRecord`` nodes (+ ``:recordInZone``) and ingest."""
    records = _unwrap(records_resp, "records")
    zone_id = f"technitium:zone:{zone}"
    entities: list[dict[str, Any]] = []
    relationships: list[dict[str, Any]] = []
    for idx, rec in enumerate(records):
        name = rec.get("name")
        rtype = rec.get("type")
        if name is None or rtype is None:
            continue
        rid = _record_id(name, rtype, idx)
        ent = {
            "id": rid,
            "node_type": "DnsRecord",
            "name": name,
            "recordType": rtype,
            "ttl": rec.get("ttl"),
            "disabled": rec.get("disabled"),
            "recordData": _render_rdata(rec),
            "zone": zone,
            "technitiumId": f"{name}|{rtype}",
        }
        entities.append({k: v for k, v in ent.items() if v is not None})
        relationships.append(
            {"source": rid, "target": zone_id, "relationship": "recordInZone"}
        )
    return await STREAM.entities(entities, relationships, ingest=ingest)


async def ingest_record_links(
    records_resp: Any,
    zone: str,
    *,
    ingest: KnowledgeIngest | None = None,
) -> dict[str, int]:
    """Write the shared hostname keys of a zone's records and their ``hasLinkKey`` edges.

    The records are the ones ``ingest_records`` wrote from the same response; each
    keeps its id. A name that is no key is refused for that edge and counted.
    """
    named = [
        (_record_id(rec["name"], rec["type"], idx), record_fqdn(str(rec["name"]), zone))
        for idx, rec in enumerate(_unwrap(records_resp, "records"))
        if rec.get("name") is not None and rec.get("type") is not None
    ]
    keys, edges, refused = link_records(named)
    if not edges:
        return {"nodes": 0, "edges": 0, "link_refusals": refused}
    result = await STREAM.entities(keys, edges, ingest=ingest)
    return {**(result or {}), "link_refusals": refused}
