# CONN-TECHNITIUM-DNS-MCP — Technitium DNS ingestible sources

Owner: technitium-dns-mcp. Cross-repo IDs: SCION-SOURCE-INGEST-R004.19, SCION-SOURCE-INGEST-R004.21, ARBORA-OPS-R020.6.

## Purpose and user stories

An operator syncs Technitium DNS records into the knowledge graph. The connector declares which records it can ingest and which read-only tool pages them.

## Why a new spec

This repository had no local spec. The search `git grep -n ingest -- specs` found only the template. The SDK owns the declaration format and the runner. Arbora owns the served sync operations. This spec owns only the Technitium DNS declaration.

## Scope and interfaces

The connector ships `technitium_dns_mcp/ontology/ingest_sources.json`. The SDK serves it as the read-only `technitium_dns_ingest_sources` tool. Non-goals: write operations, scheduling and storage.

## Open questions

None.

## Delivery mapping

Component: technitium-dns-mcp connector
Part: conn.infra.technitium-dns-mcp — technitium-dns-mcp

Code: ../../technitium_dns_mcp/__init__.py

## User Scenarios & Testing

### User Story 1 - Declare the `zones` source (Priority: P1)

The fleet operator and the engine rely on this behaviour of `technitium-dns-mcp`: The connector ships `technitium_dns_mcp/ontology/ingest_sources.json` with the `zones` source. It is proven independently of the other stories.

**Acceptance Scenarios**:

1. **Given** the `technitium-dns-mcp` connector built from the default branch, **When** `tests/test_ingest_sources.py::test_declares_ingestible_sources` runs, **Then** `tests/test_ingest_sources.py::test_declares_ingestible_sources` validates the packaged file, resolves its tool to a client read operation and its record type to a manifest `schema_mappings` entry.

### Edge Cases

- The vendor service is unreachable or rejects the credential: the connector returns the SDK typed error and never a partial result.
- An argument outside the documented inputs is refused with the SDK typed refusal and causes no effect on the vendor service.

## Requirements

- **FR-001**: Declare the `zones` source. Rows: `CONN-TECHNITIUM-DNS-MCP-R001`.

## Success Criteria

- **SC-001**: `tests/test_ingest_sources.py::test_declares_ingestible_sources` validates the packaged file, resolves its tool to a client read operation and its record type to a manifest `schema_mappings` entry. Rows: `CONN-TECHNITIUM-DNS-MCP-R001`.

## Assumptions

- The `technitium-dns-mcp` package keeps the entry point and module layout named in the rows.
- The shared SDK supplies the transport, authentication, retry and certification helpers the rows reuse.

## Traceability

| Label | Rows | Design section | Test ID | Evidence |
|---|---|---|---|---|
| FR-001 | `CONN-TECHNITIUM-DNS-MCP-R001` | plan.md Production caller chain | T-001 | tests/test_ingest_sources.py::test_declares_ingestible_sources |

## Cross-connector use cases

The Technitium DNS record class joins with the classes other fleet connectors serve through the shared hostname key of the network-edge link. Each competency question joins it with the classes of at least two other fleet connectors.

### CQ-1 Which authoritative DNS records of Technitium name a host that caddy-mcp routes and cloudflare-mcp publishes?

- Join keys: hostname:{fqdn} from the record name qualified by its zone, lower-case, trailing dot removed, wildcard label kept (contract network-edge-link); the caddy-mcp route host matcher and the cloudflare-mcp record name carry the same key
- OWL: DnsRecord hasLinkKey LinkKey; Route hasLinkKey LinkKey; CloudflareOperation hasLinkKey LinkKey; the symmetric derived property sameHostname joins every record that shares the key node
- SHACL: every record whose name is a usable host carries one hasLinkKey whose key starts with hostname:
- UQL: SELECT ?d ?r WHERE { ?d a :DnsRecord ; core:sameHostname ?r . ?r a :Route }

### CQ-2 Which local DNS records are shadowed by an adguard-home-agent rewrite or published through a tunnel of tunnel-manager?

- Join keys: hostname:{fqdn} from the record name, the rewrite domain of adguard-home-agent and the tunnel public hostname of tunnel-manager
- OWL: DnsRecord hasLinkKey LinkKey; AdGuardRewrite hasLinkKey LinkKey; HostGroup hasLinkKey LinkKey; sameHostname is derived over the shared key node
- SHACL: two records with the same key node name the same lower-case fully qualified host
- UQL: SELECT ?d ?a ?t WHERE { ?d a :DnsRecord ; core:sameHostname ?a, ?t . ?a a :AdGuardRewrite . ?t a :HostGroup }

### CQ-3 Which upstream backends named in caddy-mcp have a DNS record in a Technitium zone, and does cloudflare-mcp publish the same name?

- Join keys: hostname:{fqdn} from the record name and from the dial host of a caddy-mcp upstream
- OWL: DnsRecord hasLinkKey LinkKey; Upstream hasLinkKey LinkKey; CloudflareOperation hasLinkKey LinkKey; sameHostname is derived over the shared key node
- SHACL: a record name that is no host name is refused for that edge and counted, never failing the ingestion
- UQL: SELECT ?d ?u ?c WHERE { ?d a :DnsRecord ; core:sameHostname ?u, ?c . ?u a :Upstream . ?c a :CloudflareOperation }
