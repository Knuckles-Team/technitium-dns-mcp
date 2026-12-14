# CONN-TECHNITIUM-DNS-MCP — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `CONN-TECHNITIUM-DNS-MCP-R001` | `tests/test_ingest_sources.py::test_declares_ingestible_sources` | `tests/test_ingest_sources.py::test_declares_ingestible_sources` validates the packaged file, resolves its tool to a client read operation and its record type to a manifest `schema_mappings` entry. |

## Negative and boundary cases

Each proving test above includes the refusal or error case that its row names. A vendor outage or an unauthorised call must return the SDK typed error.

## Quality and release proof

Run `uv run pytest tests` and `pre-commit run --all-files` from the repository root. A planned test is added by the code change that lands the row.

## Adoption of scion-sdk 0.10.0 (`CONN-TECHNITIUM-DNS-MCP-R002`)

| Requirement | Test | Observation |
|---|---|---|
| `CONN-TECHNITIUM-DNS-MCP-R002` | `tests/test_scion_sdk_0_10_imports.py::test_every_scion_sdk_import_resolves_on_the_pinned_release` | Every `scion_sdk` import resolves on the pinned release; a removed path fails the test. |

## Row test entries

- `CONN-TECHNITIUM-DNS-MCP-R003`: `tests/test_scion_0_17.py::test_the_scion_sdk_0_17_line_is_served` — parses pyproject.toml, asserts every scion-sdk requirement holds >=0.17.1,<0.18, reads uv.lock for a resolved scion-sdk of 0.17 or newer, and imports the SDK RefusalError the served refusals ride on.
- `CONN-TECHNITIUM-DNS-MCP-R004`: `tests/test_link_emission.py::test_records_mint_the_shared_hostname_keys_through_the_contract` — builds keys and edges for recorded names and asserts the node ids and `hasLinkKey` relationships match the contract's normalization; `::test_an_unusable_name_is_refused_for_that_edge_not_the_ingestion` asserts the per-edge refusal, the record ids and replay stability; `::test_a_record_name_is_qualified_by_its_zone` asserts the qualification; `::test_the_served_declaration_reads_back_with_its_edge` reads the served `connector://resources` declaration end to end and asserts the edge survives the round trip.

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `CONN-TECHNITIUM-DNS-MCP-R003` | n/a: the row reads a manifest and a lock, it takes no input | n/a: the dependency set is fixed by pyproject.toml | n/a: resolution is single-threaded at build time | n/a: the manifest and the lock resolve whole or not at all | n/a: reading them is a pure read | n/a: no I/O beyond the local files | n/a: the row holds no credential | `CONN-TECHNITIUM-DNS-MCP-R003` (the bound test fails when a pin drops below the 0.17 floor or the lock resolves an older release) |
| `CONN-TECHNITIUM-DNS-MCP-R004` | `CONN-TECHNITIUM-DNS-MCP-R004` (a value that is no key is refused for that edge) | n/a: the row reads only the record the source tool already returned | n/a: the key is a pure function of one record and holds no shared state | `CONN-TECHNITIUM-DNS-MCP-R004` (one refused key leaves the record's other edges and every other record) | `CONN-TECHNITIUM-DNS-MCP-R004` (the same record mints the same key node on every replay) | n/a: the sync budget of the SDK bounds the run and the row adds one key per record | n/a: the edge reads fields of records the read-only source tool already returned | `CONN-TECHNITIUM-DNS-MCP-R004` (the bound test fails when the contract stops taking the declared class and role) |
