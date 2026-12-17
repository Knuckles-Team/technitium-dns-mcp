# Technitium Dns

[Pages](https://knuckles-team.github.io/technitium-dns-mcp/) | [Canopy](https://knuckles-team.github.io/architecture/#repo=technitium-dns-mcp) | [Organization](https://knuckles-team.github.io/)

[![PyPI](https://img.shields.io/pypi/v/technitium-dns-mcp)](https://pypi.org/project/technitium-dns-mcp/) [![License](https://img.shields.io/pypi/l/technitium-dns-mcp)](LICENSE) [![CI](https://github.com/Knuckles-Team/technitium-dns-mcp/actions/workflows/connector.yml/badge.svg)](https://github.com/Knuckles-Team/technitium-dns-mcp/actions/workflows/connector.yml)

Manage a Technitium DNS server: zones and records, DNSSEC, block lists, DHCP, cache, query logs, users and settings.

## What you can ask

- List the zones on my DNS server and show the A records of home.example.com.
- Add a CNAME record for photos.home.example.com pointing at nas.home.example.com.
- Which domains were blocked most often today, and which clients asked for them?

## Use it through Arbora

```bash
arbora plugin install --harness <harness>
```

`<harness>` is one of `claude-code`, `opencode`, `codex`, `grok`. Then ask your harness to find the tools: `find(intent="Technitium Dns tools")`. Arbora serves this connector as the fleet server `technitium-dns-mcp`.

If `find` does not list the tools, the connector is not enabled in your Arbora yet. Ask the operator of your Arbora to enable `technitium-dns-mcp`, or start it yourself as below.

Without Arbora, install the package and start the server yourself:

```bash
pip install technitium-dns-mcp
TECHNITIUM_DNS_URL=https://dns.example.com:5380 TECHNITIUM_DNS_TOKEN=your-api-token technitium-dns-mcp --transport stdio
```

## Example

Returns the zones the server hosts with their types and status; nothing is changed.

```python
act(
    op="fleet.call",
    params={
        "server": "technitium-dns-mcp",
        "tool": "technitium_dns_list_zones",
        "arguments": {},
    },
)
```

## Tools by purpose

115 tools; 40 only read and change nothing. The last column names every tool that changes or removes data.

| Purpose | What you can do | Tools that change or remove data |
|---|---|---|
| Zones | List, create, clone, enable, disable, convert, import, export, resync and delete zones, and read or change their options. | `technitium_dns_clone_zone`, `technitium_dns_convert_zone_type`, `technitium_dns_create_zone`, `technitium_dns_delete_zone`, `technitium_dns_disable_zone`, `technitium_dns_enable_zone`, `technitium_dns_import_zone`, `technitium_dns_resync_zone`, `technitium_dns_set_zone_options` |
| Records | Read, add, update and delete DNS records in a zone. | `technitium_dns_add_record`, `technitium_dns_delete_record`, `technitium_dns_update_record` |
| DNSSEC | Sign and unsign zones, manage signing keys and rollovers, switch between NSEC and NSEC3, and read DNSSEC properties. | `technitium_dns_add_private_key`, `technitium_dns_convert_to_nsec`, `technitium_dns_convert_to_nsec3`, `technitium_dns_delete_private_key`, `technitium_dns_publish_all_private_keys`, `technitium_dns_retire_dnskey`, `technitium_dns_rollover_dnskey`, `technitium_dns_sign_zone`, `technitium_dns_unsign_zone`, `technitium_dns_update_dnskey_ttl`, `technitium_dns_update_nsec3_params`, `technitium_dns_update_private_key` |
| Allow and block lists | Manage the allowed and blocked domains, refresh the block lists and pause blocking for a while. | `technitium_dns_add_allowed`, `technitium_dns_add_blocked`, `technitium_dns_delete_allowed`, `technitium_dns_delete_blocked`, `technitium_dns_flush_allowed`, `technitium_dns_flush_blocked`, `technitium_dns_force_update_block_lists`, `technitium_dns_import_allowed`, `technitium_dns_import_blocked`, `technitium_dns_temporary_disable_blocking` |
| DHCP | Manage DHCP scopes, leases and reserved leases. | `technitium_dns_add_dhcp_reserved_lease`, `technitium_dns_convert_dhcp_lease_to_dynamic`, `technitium_dns_convert_dhcp_lease_to_reserved`, `technitium_dns_delete_dhcp_scope`, `technitium_dns_disable_dhcp_scope`, `technitium_dns_enable_dhcp_scope`, `technitium_dns_remove_dhcp_lease`, `technitium_dns_remove_dhcp_reserved_lease`, `technitium_dns_set_dhcp_scope` |
| Cache | List and flush the resolver cache and delete cached zones. | `technitium_dns_delete_cached_zone`, `technitium_dns_flush_cache` |
| Logs and statistics | Query and download query logs, read statistics and metrics, and delete logs or statistics. | `technitium_dns_delete_all_logs`, `technitium_dns_delete_all_stats`, `technitium_dns_delete_log` |
| Users and permissions | Manage users, groups and permissions, read and end sessions, and handle sign-in, tokens, passwords and two-factor login. | `technitium_dns_change_password`, `technitium_dns_create_api_token`, `technitium_dns_create_group`, `technitium_dns_create_single_use_token`, `technitium_dns_create_token`, `technitium_dns_create_user`, `technitium_dns_delete_admin_session`, `technitium_dns_delete_group`, `technitium_dns_delete_user`, `technitium_dns_delete_user_session`, `technitium_dns_disable_2fa`, `technitium_dns_enable_2fa`, `technitium_dns_initialize_2fa`, `technitium_dns_login`, `technitium_dns_logout`, `technitium_dns_set_group`, `technitium_dns_set_permissions`, `technitium_dns_set_user`, `technitium_dns_set_user_profile_details`, `technitium_dns_set_zone_permissions` |
| Apps | List, install, update, configure and uninstall DNS apps, including those in the app store. | `technitium_dns_download_and_install_app`, `technitium_dns_download_and_update_app`, `technitium_dns_set_app_config`, `technitium_dns_uninstall_app` |
| Server settings | Read and change the DNS settings, back up and restore them, and check for a new version. | `technitium_dns_restore_settings`, `technitium_dns_set_dns_settings` |
| Knowledge graph | Load the zones and records into the knowledge graph. | `technitium_ingest_zones` |

## Settings

| Setting | Required | What it does |
|---|---|---|
| `TECHNITIUM_DNS_URL` | yes | Address of the Technitium DNS web console. |
| `TECHNITIUM_DNS_TOKEN` | yes | An API token created in the Technitium DNS web console. |

Transport, port, TLS profile and telemetry settings that every connector shares come from the SDK (`SCION_*` and `MCP_*`; see the scion-sdk documentation). Secrets are never written to logs.

## Development

```bash
scripts/bootstrap.sh
uv run pytest
```

Architecture and the full environment-variable reference are in [`docs/`](docs/).

## License

MIT. See [LICENSE](LICENSE).
