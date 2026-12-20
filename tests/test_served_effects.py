"""Every served tool is named in the explicit effect table and served with the annotation its effect declares (CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R007).

The table is the enumeration record: every tool the server serves, mapped
to the effect the mechanism declares for it.

* ``write`` — the tool is declared destructive (a write verb, a
  value-bearing free-form result, or a write-class name the fleet check
  classifies as a write): served destructive and not read-only, so the
  gateway gates the call;
* ``read`` — the tool is a read of operational data: served read-only
  and not destructive.

The served effect follows the declaration, never the tool name, and no
tool serves both hints (the fleet arbiter refuses a contradictory pair).
A tool the table does not name fails the enumeration test; a served
annotation that drifts from the table fails the alignment test; a
write-verb Api method or an explicit GET declaration the mechanism did
not apply fails its own test. The verbs are cross-checked against the
method source text, independently of the mechanism's own verb table.
"""

from __future__ import annotations

import asyncio
import functools
import inspect
import re
from collections.abc import Callable
from typing import Any

import pytest
from scion_sdk.connector import build_server
from scion_sdk.mcp.destructive import is_declared_destructive
from scion_sdk.mcp.method_tools import operation_verb

from technitium_dns_mcp import tool_effects
from technitium_dns_mcp.api_client import Api

WRITE_VERBS = frozenset({"POST", "PUT", "PATCH", "DELETE"})

#: The verb the method body sends, read from its source text: the
#: independent cross-check of the mechanism's verb table (the request
#: call, or the _safe_user_request wrapper around it).
_SOURCE_VERB = re.compile(
    r"""self\.request(?:_binary)?\(\s*["'](GET|POST|PUT|PATCH|DELETE)["']"""
    r"""|self\.request,\s*["'](GET|POST|PUT|PATCH|DELETE)["']"""
)

#: Every served tool and the effect the mechanism declares for it.
EFFECT_TABLE: dict[str, str] = {    # ---- write (77) ----
    "technitium_dns_add_allowed": "write",
    "technitium_dns_add_blocked": "write",
    "technitium_dns_add_dhcp_reserved_lease": "write",
    "technitium_dns_add_private_key": "write",
    "technitium_dns_add_record": "write",
    "technitium_dns_backup_settings": "write",
    "technitium_dns_change_password": "write",
    "technitium_dns_check_for_update": "write",
    "technitium_dns_clone_zone": "write",
    "technitium_dns_convert_dhcp_lease_to_dynamic": "write",
    "technitium_dns_convert_dhcp_lease_to_reserved": "write",
    "technitium_dns_convert_to_nsec": "write",
    "technitium_dns_convert_to_nsec3": "write",
    "technitium_dns_convert_zone_type": "write",
    "technitium_dns_create_api_token": "write",
    "technitium_dns_create_group": "write",
    "technitium_dns_create_single_use_token": "write",
    "technitium_dns_create_token": "write",
    "technitium_dns_create_user": "write",
    "technitium_dns_create_zone": "write",
    "technitium_dns_delete_admin_session": "write",
    "technitium_dns_delete_all_logs": "write",
    "technitium_dns_delete_all_stats": "write",
    "technitium_dns_delete_allowed": "write",
    "technitium_dns_delete_blocked": "write",
    "technitium_dns_delete_cached_zone": "write",
    "technitium_dns_delete_dhcp_scope": "write",
    "technitium_dns_delete_group": "write",
    "technitium_dns_delete_log": "write",
    "technitium_dns_delete_private_key": "write",
    "technitium_dns_delete_record": "write",
    "technitium_dns_delete_user": "write",
    "technitium_dns_delete_user_session": "write",
    "technitium_dns_delete_zone": "write",
    "technitium_dns_disable_2fa": "write",
    "technitium_dns_disable_dhcp_scope": "write",
    "technitium_dns_disable_zone": "write",
    "technitium_dns_download_and_install_app": "write",
    "technitium_dns_download_and_update_app": "write",
    "technitium_dns_enable_2fa": "write",
    "technitium_dns_enable_dhcp_scope": "write",
    "technitium_dns_enable_zone": "write",
    "technitium_dns_flush_allowed": "write",
    "technitium_dns_flush_blocked": "write",
    "technitium_dns_flush_cache": "write",
    "technitium_dns_force_update_block_lists": "write",
    "technitium_dns_get_app_config": "write",
    "technitium_dns_import_allowed": "write",
    "technitium_dns_import_blocked": "write",
    "technitium_dns_import_zone": "write",
    "technitium_dns_initialize_2fa": "write",
    "technitium_dns_login": "write",
    "technitium_dns_logout": "write",
    "technitium_dns_publish_all_private_keys": "write",
    "technitium_dns_remove_dhcp_lease": "write",
    "technitium_dns_remove_dhcp_reserved_lease": "write",
    "technitium_dns_restore_settings": "write",
    "technitium_dns_resync_zone": "write",
    "technitium_dns_retire_dnskey": "write",
    "technitium_dns_rollover_dnskey": "write",
    "technitium_dns_set_app_config": "write",
    "technitium_dns_set_dhcp_scope": "write",
    "technitium_dns_set_dns_settings": "write",
    "technitium_dns_set_group": "write",
    "technitium_dns_set_permissions": "write",
    "technitium_dns_set_user": "write",
    "technitium_dns_set_user_profile_details": "write",
    "technitium_dns_set_zone_options": "write",
    "technitium_dns_set_zone_permissions": "write",
    "technitium_dns_sign_zone": "write",
    "technitium_dns_temporary_disable_blocking": "write",
    "technitium_dns_uninstall_app": "write",
    "technitium_dns_unsign_zone": "write",
    "technitium_dns_update_dnskey_ttl": "write",
    "technitium_dns_update_nsec3_params": "write",
    "technitium_dns_update_private_key": "write",
    "technitium_dns_update_record": "write",
    # ---- read (38) ----
    "technitium_dns_download_log": "read",
    "technitium_dns_export_allowed": "read",
    "technitium_dns_export_blocked": "read",
    "technitium_dns_export_zone": "read",
    "technitium_dns_get_dhcp_scope": "read",
    "technitium_dns_get_dns_settings": "read",
    "technitium_dns_get_dnssec_properties": "read",
    "technitium_dns_get_ds_info": "read",
    "technitium_dns_get_group": "read",
    "technitium_dns_get_metrics_json": "read",
    "technitium_dns_get_metrics_text": "read",
    "technitium_dns_get_permissions": "read",
    "technitium_dns_get_records": "read",
    "technitium_dns_get_session_info": "read",
    "technitium_dns_get_sso_status": "read",
    "technitium_dns_get_stats": "read",
    "technitium_dns_get_top_stats": "read",
    "technitium_dns_get_tsig_key_names": "read",
    "technitium_dns_get_user": "read",
    "technitium_dns_get_user_profile_details": "read",
    "technitium_dns_get_zone_options": "read",
    "technitium_dns_get_zone_permissions": "read",
    "technitium_dns_list_admin_sessions": "read",
    "technitium_dns_list_allowed": "read",
    "technitium_dns_list_apps": "read",
    "technitium_dns_list_blocked": "read",
    "technitium_dns_list_cache": "read",
    "technitium_dns_list_catalog_zones": "read",
    "technitium_dns_list_dhcp_leases": "read",
    "technitium_dns_list_dhcp_scopes": "read",
    "technitium_dns_list_groups": "read",
    "technitium_dns_list_logs": "read",
    "technitium_dns_list_permissions": "read",
    "technitium_dns_list_store_apps": "read",
    "technitium_dns_list_users": "read",
    "technitium_dns_list_zones": "read",
    "technitium_dns_query_logs": "read",
    "technitium_ingest_zones": "read",}


@functools.cache
def _served_tools() -> dict[str, Any]:
    """The served surface, built once per session."""

    async def listed() -> dict[str, Any]:
        _, mcp = build_server(
            "technitium_dns_mcp",
            command_args=["--transport", "stdio", "--auth-type", "none"],
        )
        return {tool.name: tool for tool in await mcp.list_tools()}

    return asyncio.run(listed())


def _public_api_methods() -> dict[str, Callable[..., Any]]:
    """The public operation methods of ``Api``, in the SDK's scan order."""
    methods: dict[str, Callable[..., Any]] = {}
    for klass in Api.__mro__:
        if klass is object:
            continue
        core = klass.__name__.lstrip("_")
        if core.endswith("Base") or core.startswith("Base"):
            continue
        for name, fn in vars(klass).items():
            if name.startswith("_") or not callable(fn):
                continue
            methods.setdefault(name, fn)
    return methods


def _source_verb(method: str) -> str:
    """The verb the Api method's source text sends, read independently.

    The wrapped method (the closed-model override of the SSO status read)
    is unwrapped first: its source is the override body, not the request.
    """
    fn = getattr(Api, method)
    target = getattr(fn, "__wrapped__", fn)
    match = _SOURCE_VERB.search(inspect.getsource(target))
    assert match is not None, f"{method}: no request verb found in the source text"
    return match.group(1) or match.group(2)


# spec: CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R007
@pytest.mark.spec("CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R007")
def test_every_served_tool_is_named_in_the_explicit_effect_table() -> None:
    served = _served_tools()
    undeclared = sorted(set(served) - set(EFFECT_TABLE))
    stale = sorted(set(EFFECT_TABLE) - set(served))
    assert not undeclared, f"served tools the effect table does not name: {undeclared}"
    assert not stale, f"effect table entries the server no longer serves: {stale}"
    assert len(served) == len(EFFECT_TABLE)


# spec: CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R007
@pytest.mark.spec("CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R007")
def test_the_served_annotations_match_the_explicit_effect_table() -> None:
    served = _served_tools()
    expected: dict[str, tuple[bool, bool]] = {
        "write": (False, True),
        "read": (True, False),
    }
    mismatches = []
    for name, effect in sorted(EFFECT_TABLE.items()):
        tool = served.get(name)
        if tool is None:
            continue  # the enumeration test owns a tool the server stopped serving
        annotations = tool.annotations
        read_only, destructive = expected[effect]
        served_pair = (
            None if annotations is None else annotations.read_only_hint,
            None if annotations is None else annotations.destructive_hint,
        )
        if served_pair != (read_only, destructive):
            mismatches.append(
                f"{name}: served read_only={served_pair[0]} "
                f"destructive={served_pair[1]}, table {effect!r} needs "
                f"read_only={read_only} destructive={destructive}"
            )
    assert not mismatches, (
        "served annotations drifted from the effect table:\n" + "\n".join(mismatches)
    )


# spec: CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R007
@pytest.mark.spec("CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R007")
def test_every_write_verb_api_method_is_declared_destructive() -> None:
    methods = _public_api_methods()
    assert methods, "the Api exposes no operation methods"
    undeclared = []
    for name, fn in sorted(methods.items()):
        source_verb = _source_verb(name)
        declared_verb = operation_verb(fn)
        assert declared_verb == tool_effects._METHOD_VERBS.get(name), (
            f"{name}: the mechanism's verb table disagrees with the served verb"
        )
        if source_verb in WRITE_VERBS or declared_verb in WRITE_VERBS:
            if not is_declared_destructive(fn):
                undeclared.append(name)
    assert not undeclared, (
        f"write-verb Api methods without the declaration: {undeclared}"
    )


# spec: CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R007
@pytest.mark.spec("CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R007")
def test_every_explicit_get_declaration_is_declared_destructive() -> None:
    assert tool_effects._EXPLICIT_GET_DESTRUCTIVE, "the explicit table is empty"
    not_get = [
        method
        for method in sorted(tool_effects._EXPLICIT_GET_DESTRUCTIVE)
        if _source_verb(method) != "GET"
    ]
    assert not not_get, f"explicit declarations that are not GET-verb: {not_get}"
    undeclared = [
        method
        for method in sorted(tool_effects._EXPLICIT_GET_DESTRUCTIVE)
        if not is_declared_destructive(getattr(Api, method))
    ]
    assert not undeclared, f"explicit GET declarations not applied: {undeclared}"
