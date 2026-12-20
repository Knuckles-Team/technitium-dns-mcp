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

### User Story 3 - Declared effects and closed credential-capable reads (Priority: P1)

The fleet operator and the gateway rely on this behaviour of `technitium-dns-mcp`: every tool the server serves declares its effect explicitly, so a gateway can gate writes and a scanner can prove no credential-capable read leaks a secret-capable field. It is proven independently of the other stories.

**Acceptance Scenarios**:

1. **Given** the `technitium-dns-mcp` connector built from the default branch, **When** `tests/test_served_effects.py::test_every_served_tool_is_named_in_the_explicit_effect_table` runs, **Then** every served tool is named in the explicit effect table and an undeclared tool fails the test.
2. **Given** the served surface, **When** `tests/test_served_effects.py::test_the_served_annotations_match_the_explicit_effect_table` runs, **Then** every tool carries the annotation its table entry declares (write tools serve `destructive_hint` true and not read-only; read tools serve `read_only_hint` true and not destructive).
3. **Given** the SSO status read, **When** `tests/test_closed_output_models.py::test_a_runtime_minted_secret_field_in_an_upstream_payload_is_dropped` runs, **Then** a secret-like field minted at run time in the upstream payload never reaches the caller: the served model keeps only its fixed allowlist fields.

### Edge Cases

- The vendor service is unreachable or rejects the credential: the connector returns the SDK typed error and never a partial result.
- An argument outside the documented inputs is refused with the SDK typed refusal and causes no effect on the vendor service.

## Requirements

- **FR-001**: Default content. Rows: `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R001`.
- **FR-002**: Declare access contracts for the competency reads of technitium-dns-mcp. Rows: `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R002`.
- **FR-003**: The packaged ontology extends only the core ontology and redeclares no core term (`CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R004`).
- **FR-004**: Every served tool declares its effect: every read tool returning configuration or credential-capable data has a closed named output model; value-bearing tools are destructive; every write tool is explicitly declared destructive (`CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R007`).

## Success Criteria

- **SC-001**: `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt. Rows: `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R001`.
- **SC-002**: Test: `tests/test_access_contracts.py::test_competency_contracts_certified` (L2) runs the connector ontology certification and validates each recording against its contract. Rows: `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R002`.
- **SC-003**: The whole-repo effect check prints `0 violation(s)` for every served tool, and the enumeration test over the explicit tool-to-effect table passes with no undeclared tool. Rows: `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R007`.

## Assumptions

- The `technitium-dns-mcp` package keeps the entry point and module layout named in the rows.
- The shared SDK supplies the transport, authentication, retry and certification helpers the rows reuse.

## Traceability

| Label | Rows | Design section | Test ID | Evidence |
|---|---|---|---|---|
| FR-001 | `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R001` | plan.md Production caller chain | T-001 | tests/test_default_content_surfaces.py::test_default_content_surfaces |
| FR-002 | `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R002` | plan.md Production caller chain | T-002 | tests/test_access_contracts.py::test_competency_contracts_certified |
| FR-003 | `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R004` | plan.md Production caller chain | T-004 | tests/test_ontology_extends_core.py::test_pack_declares_no_core_term |
| FR-004 | `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R007` | plan.md Production caller chain | T-005 | tests/test_served_effects.py::test_every_served_tool_is_named_in_the_explicit_effect_table and tests/test_closed_output_models.py::test_a_runtime_minted_secret_field_in_an_upstream_payload_is_dropped |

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
