# CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R001` | `tests/test_default_content_surfaces.py::test_default_content_surfaces` (planned) | `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt. |
| T-002 | `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R002` | `tests/test_access_contracts.py::test_competency_contracts_certified` (planned) | Test: `tests/test_access_contracts.py::test_competency_contracts_certified` (L2) runs the connector ontology certification and validates each recording against its contract. |
| T-003 | `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R003` | `tests/test_prompt_tools.py::test_dns_specialist_prompt_names_typed_tools_only` | The prompt lists `technitium_dns_list_zones` and contains no `action=` routing text. |
| T-004 | `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R004` | `tests/test_ontology_extends_core.py::test_pack_declares_no_core_term` | The packaged Turtle redeclares no core class or property. |

## Negative and boundary cases

Each proving test above includes the refusal or error case that its row names. A vendor outage or an unauthorised call must return the SDK typed error.

## Quality and release proof

Run `uv run pytest tests` and `pre-commit run --all-files` from the repository root. A planned test is added by the code change that lands the row.

## Row test entries

- `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R005.1`: `tests/test_surface_contracts.py::test_every_unbound_operation_is_served` (planned; the regenerating change adds the test): every operation of the measured universe is served by exactly one typed tool with its contract, link and location, and a second generation pass is byte-identical to the committed surface.
- `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R006`: `tests/test_surface_aggregator.py::test_the_served_surface_is_byte_identical` (planned): the served surface reads byte-identical through the declaration module alone and through the aggregator's reachable modules.
- `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R007`: `tests/test_served_effects.py::test_every_served_tool_is_named_in_the_explicit_effect_table`, `tests/test_served_effects.py::test_the_served_annotations_match_the_explicit_effect_table`, `tests/test_served_effects.py::test_every_write_verb_api_method_is_declared_destructive`, `tests/test_served_effects.py::test_every_explicit_get_declaration_is_declared_destructive`, `tests/test_closed_output_models.py::test_the_sso_status_read_serves_a_closed_allowlist_model`, `tests/test_closed_output_models.py::test_no_closed_model_field_is_named_for_a_secret`, `tests/test_closed_output_models.py::test_a_runtime_minted_secret_field_in_an_upstream_payload_is_dropped`: every served tool is named in the explicit tool-to-effect table with the annotation it declares; every write-verb Api method and every explicit GET declaration carries the destructive declaration; the SSO status read serves a closed fixed-field allowlist model and a runtime-minted secret field in an upstream payload is dropped.



## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R005.1` | n/a: the generation validates the pinned route table before any surface change | n/a: the generation input is the pinned route table; a missing or unparsable source refuses the generation before any surface changes | n/a: regeneration is a single build-time pass; no runtime state | `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R005.1` (a partially regenerated surface is never committed; the pass is all-or-nothing and the suite must stay green) | `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R005.1` (regeneration is deterministic: same input source, byte-identical output) | n/a: no runtime limit; the generation budget is set by the builder, not the served surface | n/a: the tool surface is the boundary; upstream auth stays with the existing token handling | `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R005.1` (a regeneration against a new route table re-points the pinned source and re-proves the row) |
| `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R006` | `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R006` (a malformed aggregator re-export refuses at the reader, naming the module and the line). | `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R006` (the reader follows the aggregator's in-package imports; without the reachable modules it reads nothing rather than a partial surface). | n/a: the audit reads the package offline and holds no shared state. | n/a: the audit reads every reachable module in one run and reports all gaps at once. | n/a: the read is deterministic over the package content. | n/a: the read sets no limit and walks the package only. | n/a: the audit reads the package and holds no credentials. | n/a: the re-export is a module shape inside the package; a rollback restores the single-module declaration file. |
| `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R007` | `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R007` (a served tool the declaration table does not name refuses the server build with UNDECLARED_TOOL instead of being served undeclared). | `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R007` (the mechanism reads the SDK declaration helpers; an SDK that drops them fails the enumeration tests rather than serving undeclared effects). | n/a: the declarations are applied once at import time and the alignment pass is single-threaded at build. | `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R007` (a write the caller has not confirmed is refused by the SDK confirmation gate and changes nothing upstream). | n/a: a declared write asks for confirmation on every call; idempotency is the SDK's per-verb hint, not a retry here. | n/a: no limit is added; the upstream timeout stays with the client. | `CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R007` (a value-bearing or write tool is served destructive, so the gateway gates it with owner approval; a read never gates). | n/a: the declarations live in one module re-applied at import, so a regeneration cannot drop them; a rollback restores the previous module. |
