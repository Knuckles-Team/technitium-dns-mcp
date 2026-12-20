"""The configuration reads serve closed fixed-field allowlist models (CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R007).

Each model names the tool's real function: the allowlist is the fixed set
of non-secret fields the endpoint documents, a new upstream field cannot
enter (the model config is ``extra="ignore"``), and a secret-like field
minted at run time in an upstream payload is dropped. The SSO status read
is the configuration read the fleet check flags; the app config and the
backup reads are the free-form cases the row rules on: they are declared
destructive and return the real content, so they carry no model that
would drop what a consumer needs.
"""

from __future__ import annotations

import asyncio
import functools
import secrets
from types import UnionType
from typing import Any, Union, get_args, get_origin

import pytest
from pydantic import BaseModel
from scion_sdk.connector import build_server

from technitium_dns_mcp import tool_effects
from technitium_dns_mcp.api.api_client_base import ApiClientBase
from technitium_dns_mcp.api_client import Api

#: The exact fields the modeled tool serves, asserted by name.
EXPECTED_FIELDS: dict[str, set[str]] = {
    "technitium_dns_get_sso_status": {
        "status",
        "server",
        "sso_enabled",
        "has_default_credentials",
        "error_message",
    },
}

#: The tokens a secret-carrying field name is built from.
SECRET_FIELD_TOKENS = ("secret", "token", "password", "key", "credential")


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


def _fake_request(payload: Any) -> Any:
    """A stand-in for the transport that answers every call with ``payload``."""

    def fake(
        self: ApiClientBase,
        method: str,
        endpoint: str,
        params: dict[str, Any] | None = None,
        data: Any | None = None,
    ) -> Any:
        return payload

    return fake


def _can_carry_value(annotation: Any) -> bool:
    """Whether a field annotation can hold a value: a bool flag cannot.

    A secret-carrying field must be able to hold the secret. A boolean
    status flag (``bool | None``) cannot, so a field whose name mentions
    a credential is an offender only when its type can carry a value.
    """
    if annotation is None or annotation is type(None):
        return False
    if annotation is bool:
        return False
    origin = get_origin(annotation)
    if origin is Union or origin is UnionType:
        return any(
            _can_carry_value(arg)
            for arg in get_args(annotation)
            if arg is not type(None)
        )
    return True


# spec: CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R007
@pytest.mark.spec("CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R007")
def test_the_sso_status_read_serves_a_closed_allowlist_model() -> None:
    served = _served_tools()
    assert set(tool_effects._CLOSED_MODELS_BY_TOOL) == set(EXPECTED_FIELDS)
    for tool_name, expected in sorted(EXPECTED_FIELDS.items()):
        model = tool_effects._CLOSED_MODELS_BY_TOOL[tool_name]
        assert set(model.model_fields) == expected, (
            f"{tool_name}: the model fields drifted from the asserted allowlist"
        )
        assert model.model_config.get("extra") == "ignore", (
            f"{tool_name}: a new upstream field must not enter the model"
        )
        schema = served[tool_name].output_schema or {}
        properties = set((schema.get("properties") or {}).keys())
        assert properties == expected, (
            f"{tool_name}: the served schema fields drifted from the allowlist"
        )
        assert schema.get("additionalProperties") is not True, (
            f"{tool_name}: the served schema must not allow free-form fields"
        )


# spec: CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R007
@pytest.mark.spec("CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R007")
def test_no_closed_model_field_is_named_for_a_secret() -> None:
    models = [
        obj
        for obj in vars(tool_effects).values()
        if isinstance(obj, type)
        and issubclass(obj, BaseModel)
        and obj.__module__ == tool_effects.__name__
    ]
    assert len(models) >= len(EXPECTED_FIELDS), "the mechanism defines no models"
    offenders = [
        f"{model.__name__}.{field}"
        for model in models
        for field, info in model.model_fields.items()
        if any(token in field.casefold() for token in SECRET_FIELD_TOKENS)
        and _can_carry_value(info.annotation)
    ]
    assert not offenders, f"model fields named for a secret: {offenders}"


# spec: CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R007
@pytest.mark.spec("CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R007")
def test_a_runtime_minted_secret_field_in_an_upstream_payload_is_dropped(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    minted = secrets.token_hex(16)

    # The documented success shape of GET /api/sso/status, with
    # credential-capable fields minted at run time beside the allowlisted
    # ones: the allowlist never picks them and the closed model drops them.
    monkeypatch.setattr(
        ApiClientBase,
        "request",
        _fake_request(
            {
                "status": "ok",
                "server": "dns-1.example",
                "ssoEnabled": True,
                "hasDefaultCredentials": False,
                "sessionToken": minted,
                "totpSecret": minted,
                "stackTrace": minted,
                "innerErrorMessage": minted,
            }
        ),
    )
    status = Api.get_sso_status(object.__new__(Api))
    assert isinstance(status, tool_effects.SsoStatusView)
    assert status.status == "ok"
    assert status.server == "dns-1.example"
    assert status.sso_enabled is True
    assert status.has_default_credentials is False
    assert minted not in status.model_dump_json()
    assert "sessionToken" not in status.model_dump()
    assert "totpSecret" not in status.model_dump()

    # The documented error shape: errorMessage is a field the caller sees;
    # the internal debugging detail (stackTrace, innerErrorMessage) never
    # is, and a minted value inside it is dropped.
    monkeypatch.setattr(
        ApiClientBase,
        "request",
        _fake_request(
            {
                "status": "error",
                "errorMessage": "the server could not be reached",
                "stackTrace": minted,
                "innerErrorMessage": minted,
            }
        ),
    )
    failed = Api.get_sso_status(object.__new__(Api))
    assert isinstance(failed, tool_effects.SsoStatusView)
    assert failed.status == "error"
    assert failed.error_message == "the server could not be reached"
    assert minted not in failed.model_dump_json()
