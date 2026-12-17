"""What Technitium Dns provides to the core (SCION-CONNECTOR-CONTROL-R075.9).

Declared in typed code; the served ``connector://resources`` is derived from it.
"""

from __future__ import annotations

from scion_sdk.manifest.connector_declaration import (
    ConnectorDeclaration,
    DashboardCard,
)
from scion_sdk.manifest.connector_profile import (
    ConnectorProfile,
    ProfileExample,
    ProfilePurpose,
    ProfileSetting,
)

PROFILE = ConnectorProfile(
    sentence="Manage a Technitium DNS server: zones and records, DNSSEC, block lists, DHCP, cache, query logs, users and settings.",
    asks=(
        "List the zones on my DNS server and show the A records of home.example.com.",
        "Add a CNAME record for photos.home.example.com pointing at nas.home.example.com.",
        "Which domains were blocked most often today, and which clients asked for them?",
    ),
    example=ProfileExample(
        tool="technitium_dns_list_zones",
        arguments={},
        text="Returns the zones the server hosts with their types and status; nothing is changed.",
    ),
    purposes=(
        ProfilePurpose(
            purpose="Zones",
            can_do="List, create, clone, enable, disable, convert, import, export, resync and delete zones, and read or change their options.",
            tools=(
                "technitium_dns_list_zones",
                "technitium_dns_list_catalog_zones",
                "technitium_dns_create_zone",
                "technitium_dns_clone_zone",
                "technitium_dns_convert_zone_type",
                "technitium_dns_delete_zone",
                "technitium_dns_enable_zone",
                "technitium_dns_disable_zone",
                "technitium_dns_export_zone",
                "technitium_dns_import_zone",
                "technitium_dns_resync_zone",
                "technitium_dns_get_zone_options",
                "technitium_dns_set_zone_options",
            ),
        ),
        ProfilePurpose(
            purpose="Records",
            can_do="Read, add, update and delete DNS records in a zone.",
            tools=(
                "technitium_dns_get_records",
                "technitium_dns_add_record",
                "technitium_dns_update_record",
                "technitium_dns_delete_record",
            ),
        ),
        ProfilePurpose(
            purpose="DNSSEC",
            can_do="Sign and unsign zones, manage signing keys and rollovers, switch between NSEC and NSEC3, and read DNSSEC properties.",
            tools=(
                "technitium_dns_sign_zone",
                "technitium_dns_unsign_zone",
                "technitium_dns_*_private_key",
                "technitium_dns_publish_all_private_keys",
                "technitium_dns_*_dnskey",
                "technitium_dns_update_dnskey_ttl",
                "technitium_dns_convert_to_nsec",
                "technitium_dns_convert_to_nsec3",
                "technitium_dns_update_nsec3_params",
                "technitium_dns_get_dnssec_properties",
                "technitium_dns_get_ds_info",
                "technitium_dns_get_tsig_key_names",
            ),
        ),
        ProfilePurpose(
            purpose="Allow and block lists",
            can_do="Manage the allowed and blocked domains, refresh the block lists and pause blocking for a while.",
            tools=(
                "technitium_dns_*_allowed",
                "technitium_dns_*_blocked",
                "technitium_dns_force_update_block_lists",
                "technitium_dns_temporary_disable_blocking",
            ),
        ),
        ProfilePurpose(
            purpose="DHCP",
            can_do="Manage DHCP scopes, leases and reserved leases.",
            tools=("technitium_dns_*dhcp*",),
        ),
        ProfilePurpose(
            purpose="Cache",
            can_do="List and flush the resolver cache and delete cached zones.",
            tools=(
                "technitium_dns_list_cache",
                "technitium_dns_flush_cache",
                "technitium_dns_delete_cached_zone",
            ),
        ),
        ProfilePurpose(
            purpose="Logs and statistics",
            can_do="Query and download query logs, read statistics and metrics, and delete logs or statistics.",
            tools=(
                "technitium_dns_list_logs",
                "technitium_dns_query_logs",
                "technitium_dns_download_log",
                "technitium_dns_delete_log",
                "technitium_dns_delete_all_logs",
                "technitium_dns_delete_all_stats",
                "technitium_dns_get_stats",
                "technitium_dns_get_top_stats",
                "technitium_dns_get_metrics_*",
            ),
        ),
        ProfilePurpose(
            purpose="Users and permissions",
            can_do="Manage users, groups and permissions, read and end sessions, and handle sign-in, tokens, passwords and two-factor login.",
            tools=(
                "technitium_dns_login",
                "technitium_dns_logout",
                "technitium_dns_create_token",
                "technitium_dns_create_api_token",
                "technitium_dns_create_single_use_token",
                "technitium_dns_change_password",
                "technitium_dns_*_2fa",
                "technitium_dns_get_session_info",
                "technitium_dns_get_sso_status",
                "technitium_dns_list_admin_sessions",
                "technitium_dns_delete_admin_session",
                "technitium_dns_delete_user_session",
                "technitium_dns_*_user",
                "technitium_dns_list_users",
                "technitium_dns_get_user_profile_details",
                "technitium_dns_set_user_profile_details",
                "technitium_dns_*_group",
                "technitium_dns_list_groups",
                "technitium_dns_get_permissions",
                "technitium_dns_list_permissions",
                "technitium_dns_set_permissions",
                "technitium_dns_*_zone_permissions",
            ),
        ),
        ProfilePurpose(
            purpose="Apps",
            can_do="List, install, update, configure and uninstall DNS apps, including those in the app store.",
            tools=(
                "technitium_dns_list_apps",
                "technitium_dns_list_store_apps",
                "technitium_dns_download_and_install_app",
                "technitium_dns_download_and_update_app",
                "technitium_dns_uninstall_app",
                "technitium_dns_get_app_config",
                "technitium_dns_set_app_config",
            ),
        ),
        ProfilePurpose(
            purpose="Server settings",
            can_do="Read and change the DNS settings, back up and restore them, and check for a new version.",
            tools=(
                "technitium_dns_get_dns_settings",
                "technitium_dns_set_dns_settings",
                "technitium_dns_backup_settings",
                "technitium_dns_restore_settings",
                "technitium_dns_check_for_update",
            ),
        ),
        ProfilePurpose(
            purpose="Knowledge graph",
            can_do="Load the zones and records into the knowledge graph.",
            tools=("technitium_ingest_zones",),
        ),
    ),
    settings=(
        ProfileSetting(
            name="TECHNITIUM_DNS_URL",
            required=True,
            meaning="Address of the Technitium DNS web console.",
            example="https://dns.example.com:5380",
        ),
        ProfileSetting(
            name="TECHNITIUM_DNS_TOKEN",
            required=True,
            meaning="An API token created in the Technitium DNS web console.",
            example="your-api-token",
        ),
    ),
)

DECLARATION = ConnectorDeclaration.provides_nothing(
    profile=PROFILE,
    title="Technitium Dns",
    dashboard=DashboardCard(
        widget_type="technitium",
        name="Technitium DNS",
        category="Infrastructure",
        icon="globe",
        env_prefix="TECHNITIUM_DNS",
    ),
)
