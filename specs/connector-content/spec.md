# CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT — The connector serves its packaged content

Owner: technitium-dns-mcp. Cross-repo IDs: `SCION-CONNECTOR-CONTROL-R071`, `SCION-CONNECTOR-CONTROL-R073`.

## Purpose and user stories

The `technitium-dns-mcp` server serves its packaged skills, prompts and ontology to any client, with no wiring of its own.

## Delivery mapping

Component: technitium-dns-mcp connector
Part: conn.infra.technitium-dns-mcp — technitium-dns-mcp

Code: ../../technitium_dns_mcp/__init__.py

## Why a new spec

Searched `specs/` of `technitium-dns-mcp` with `git grep` for the terms of this spec. No other spec of this repository owns the capability, so this spec owns it.

## User Scenarios & Testing

### User Story 1 - Default content (Priority: P1)

The fleet operator and the engine rely on this behaviour of `technitium-dns-mcp`: `pyproject.toml` declares `technitium-dns-mcp` as the single `scion_sdk.connector` entry point. It is proven independently of the other stories.

**Acceptance Scenarios**:

1. **Given** the `technitium-dns-mcp` connector built from the default branch, **When** `tests/test_default_content_surfaces.py::test_default_content_surfaces` runs, **Then** `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt.

### User Story 2 - Declare access contracts for the competency reads of technitium-dns-mcp (Priority: P1)

The fleet operator and the engine rely on this behaviour of `technitium-dns-mcp`: Subsystem: connector `technitium-dns-mcp`. It is proven independently of the other stories.

**Acceptance Scenarios**:

1. **Given** the `technitium-dns-mcp` connector built from the default branch, **When** `tests/test_access_contracts.py::test_competency_contracts_certified` runs, **Then** test: `tests/test_access_contracts.py::test_competency_contracts_certified` (L2) runs the connector ontology certification and validates each recording against its contract.

### Edge Cases

- The vendor service is unreachable or rejects the credential: the connector returns the SDK typed error and never a partial result.
- An argument outside the documented inputs is refused with the SDK typed refusal and causes no effect on the vendor service.

## Requirements

- **FR-001**: Default content. Rows: `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R001`.
- **FR-002**: Declare access contracts for the competency reads of technitium-dns-mcp. Rows: `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R002`.
- **FR-003**: The packaged ontology extends only the core ontology and redeclares no core term (`CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R004`).
- **FR-004**: DNS administrator agent: publish, change and retire zones and records, and keep DNSSEC healthy. Rows: `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R007`.
- **FR-005**: Network operator agent. Rows: `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R008`.
- **FR-006**: Technitium DNS operator agent. Rows: `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R009`.
- **FR-007**: Platform administrator agent: control who can administer DNS, and keep backups of the server. Rows: `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R010`.

## Success Criteria

- **SC-001**: `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt. Rows: `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R001`.
- **SC-002**: Test: `tests/test_access_contracts.py::test_competency_contracts_certified` (L2) runs the connector ontology certification and validates each recording against its contract. Rows: `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R002`.
- **SC-003**: The prompt `technitium-dns-mcp-dns-administrator` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R007`.
- **SC-004**: The prompt `technitium-dns-mcp-network-operator` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R008`.
- **SC-005**: The prompt `technitium-dns-mcp-operator` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R009`.
- **SC-006**: The prompt `technitium-dns-mcp-platform-administrator` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R010`.

## Assumptions

- The `technitium-dns-mcp` package keeps the entry point and module layout named in the rows.
- The shared SDK supplies the transport, authentication, retry and certification helpers the rows reuse.

## Traceability

| Label | Rows | Design section | Test ID | Evidence |
|---|---|---|---|---|
| FR-001 | `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R001` | plan.md Production caller chain | T-001 | tests/test_default_content_surfaces.py::test_default_content_surfaces |
| FR-002 | `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R002` | plan.md Production caller chain | T-002 | tests/test_access_contracts.py::test_competency_contracts_certified |
| FR-003 | `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R004` | plan.md Production caller chain | T-004 | tests/test_ontology_extends_core.py::test_pack_declares_no_core_term |
| FR-004 | `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R007` | [plan.md](plan.md) | T-005 | [test-spec.md](test-spec.md) |
| FR-005 | `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R008` | [plan.md](plan.md) | T-006 | [test-spec.md](test-spec.md) |
| FR-006 | `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R009` | [plan.md](plan.md) | T-007 | [test-spec.md](test-spec.md) |
| FR-007 | `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R010` | [plan.md](plan.md) | T-008 | [test-spec.md](test-spec.md) |

## Cross-connector use cases

The technitium-dns-mcp connector's served record classes join with the classes other fleet connectors serve through the identities below. Each competency question joins a class this connector serves with a declared core class the fleet's queries read.

### CQ-1 Which served dns zone records reference a person through the managedBy link?

- Join keys: the served dns zone identity and the person it references through managedBy.
- OWL: infra:DnsZone :managedBy core:Person.
- SHACL: every served dns zone that follows managedBy resolves to a declared core:Person.
- UQL: SELECT ?d ?c WHERE { ?d a infra:DnsZone ; technitium:managedBy ?c . ?c a core:Person }.

### CQ-2 Which served dnssec key records do the fleet's resource queries cover?

- Join keys: the served dnssec key identity to the resource catalog it rolls up onto.
- OWL: :DnssecKey rdfs:subClassOf core:Resource.
- SHACL: every served dnssec key resolves to its declared core:Resource parent.
- UQL: SELECT ?x WHERE { ?x a technitium:DnssecKey }.

### CQ-3 Which served dns server node records do the fleet's server queries cover?

- Join keys: the served dns server node identity to the server catalog it rolls up onto.
- OWL: :DnsServerNode rdfs:subClassOf core:Server.
- SHACL: every served dns server node resolves to its declared core:Server parent.
- UQL: SELECT ?x WHERE { ?x a technitium:DnsServerNode }.
