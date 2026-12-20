"""The one declared mechanism for every served tool's effect (R007).

CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R007: every read tool returning
configuration or credential-capable data has a closed named output model;
value-bearing tools are destructive; every write tool is explicitly declared
destructive.

The served effect follows the declared HTTP verb, never the tool name. The
declarations live in this module and are re-applied at import time, so a
regeneration of the api client modules cannot drop them:

* every public Api method declares its own HTTP verb as ``__http_method__``,
  resolved once from the method the SDK serves (the attribute, the docstring
  or the verb the method body sends); a method that resolves to no verb
  refuses the import instead of being served with an unknown effect;
* every Api method whose own verb is POST/PUT/PATCH/DELETE is declared
  destructive (the verb loop below), keyed on that verb, never on a name
  token;
* the GET-verb write-class method is declared destructive in the explicit
  table below, each entry carrying its ``# Row:`` comment and the reason;
* the SSO status read returns a fixed-field pydantic allowlist model built
  from the upstream response, so a new upstream field cannot leak; the app
  config read is free-form plugin-defined content that can hold a
  credential, so it is declared destructive and returns the real content;
* :func:`align_served_effects` runs after registration (the single choke
  point of the serve path, wired as a connector extra registration) and
  aligns the served annotations and output schemas to those declarations,
  failing closed on a tool no declaration names.
"""

from __future__ import annotations

import functools
from collections.abc import Callable
from typing import Any

from mcp.types import ToolAnnotations
from pydantic import BaseModel, ConfigDict
from scion_sdk.mcp.destructive import destructive_operation, is_declared_destructive
from scion_sdk.mcp.method_tools import operation_verb
from scion_sdk.mcp.tool_surface import registered_tools

from technitium_dns_mcp.api.api_client_user import ApiClientUser
from technitium_dns_mcp.api_client import Api

_WRITE_VERBS = frozenset({"POST", "PUT", "PATCH", "DELETE"})

# The fleet effect check's name vocabulary (rca4/effect-check.py): a tool
# whose name carries a write token and no read hint is a write whatever its
# verb says. The served effect follows the declaration, never the name: a
# declared or write-class tool is served destructive and not read-only (the
# arbiter refuses a tool serving both hints); every other tool is served
# read-only and not destructive.
_WRITE_TOKENS = frozenset(
    {
        "reconcile",
        "link",
        "unlink",
        "login",
        "init",
        "seal",
        "unseal",
        "join",
        "sign",
        "create",
        "update",
        "delete",
        "remove",
        "set",
        "add",
        "ensure",
        "grant",
        "revoke",
        "send",
        "map",
        "unmap",
        "request",
        "enable",
        "disable",
        "logout",
        "reset",
        "write",
        "put",
        "post",
        "patch",
        "invite",
        "assign",
        "unassign",
        "rotate",
        "reveal",
        "approve",
        "merge",
        "block",
        "unblock",
        "activate",
        "deactivate",
        "sync",
        "import",
        "run",
        "trigger",
        "start",
        "stop",
        "restart",
        "kill",
        "cancel",
        "upload",
        "move",
        "rename",
        "archive",
        "unarchive",
    }
)
_READ_HINT_TOKENS = frozenset({"status", "lookup", "list", "health", "metadata"})

#: Tool prefix of every operation tool of this connector.
_TOOL_PREFIX = "technitium_dns_"

#: The knowledge-graph ingest tool registered without annotations; it reads
#: the vendor API and never mutates it (its writes go to the knowledge
#: graph, not upstream), so it is served read-only.
_INGEST_READ_TOOLS = frozenset({"technitium_ingest_zones"})


def _is_base_infrastructure(klass: type) -> bool:
    """Whether a class is the fleet's base-infra class (never an operation).

    The same rule the SDK tool surface applies: a class named ``*Base`` or
    ``Base*`` holds auth/transport machinery, not served operations.
    """
    core = klass.__name__.lstrip("_")
    return core.endswith("Base") or core.startswith("Base")


def _public_api_methods() -> dict[str, Callable[..., Any]]:
    """The public operation methods of ``Api``, in the SDK's scan order."""
    methods: dict[str, Callable[..., Any]] = {}
    for klass in Api.__mro__:
        if klass is object or _is_base_infrastructure(klass):
            continue
        for name, fn in vars(klass).items():
            if name.startswith("_") or not callable(fn):
                continue
            methods.setdefault(name, fn)
    return methods


# --------------------------------------------------------------------------
# The verbs (Rule: the served effect follows the declared verb). Every
# public method's own verb is resolved once here, before the declarations
# and the model overrides below touch the classes.
# --------------------------------------------------------------------------

_METHOD_VERBS: dict[str, str] = {}
for _name, _fn in _public_api_methods().items():
    _verb = operation_verb(_fn)
    if _verb is None:
        raise ValueError(
            f"Api method {_name!r} declares no HTTP verb; the effect "
            "mechanism cannot classify it (R007)"
        )
    _METHOD_VERBS[_name] = _verb


# --------------------------------------------------------------------------
# The closed output model (Rule 1): fixed fields, allowlist picks from the
# upstream response, extra="ignore" so a new upstream field never leaks.
# Field names are asserted in tests/test_closed_output_models.py.
# --------------------------------------------------------------------------


class _ClosedModel(BaseModel):
    """Base of the closed models: unknown upstream fields never enter."""

    model_config = ConfigDict(extra="ignore")


def _text(value: Any) -> str | None:
    return value if isinstance(value, str) else None


def _flag(value: Any) -> bool | None:
    return value if isinstance(value, bool) else None


class SsoStatusView(_ClosedModel):
    """GET /api/sso/status: the server's SSO and credential-readiness status.

    The documented response is fixed: ``status``, ``server``, ``ssoEnabled``
    and ``hasDefaultCredentials``, plus the error shape's ``errorMessage``.
    These four booleans and names are the tool's real function: whether the
    server answers SSO, whether it still carries default credentials, which
    server node answered and the call status. The error shape's
    ``stackTrace`` and ``innerErrorMessage`` are internal detail and are not
    fields; the allowlist never picks them, and a new upstream field cannot
    enter.
    """

    status: str | None = None
    server: str | None = None
    sso_enabled: bool | None = None
    has_default_credentials: bool | None = None
    error_message: str | None = None


def _build_sso_status(raw: Any) -> SsoStatusView:
    payload = raw if isinstance(raw, dict) else {}
    return SsoStatusView(
        status=_text(payload.get("status")),
        server=_text(payload.get("server")),
        sso_enabled=_flag(payload.get("ssoEnabled")),
        has_default_credentials=_flag(payload.get("hasDefaultCredentials")),
        error_message=_text(payload.get("errorMessage")),
    )


def _allowlist_override(
    method_name: str,
    original: Callable[..., Any],
    build: Callable[[Any], BaseModel],
) -> Callable[..., Any]:
    """Wrap a client method so it returns its closed allowlist model.

    ``functools.wraps`` keeps the original signature, so the served tool
    keeps its typed parameters and the original verb stays resolvable.
    """

    @functools.wraps(original)
    def _override(self: Any, *args: Any, **kwargs: Any) -> BaseModel:
        return build(original(self, *args, **kwargs))

    _override.__doc__ = (
        f"{(original.__doc__ or '').strip()}\n\n"
        "Returns the closed allowlist model of this operation "
        "(CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R007)."
    )
    return _override


# Row: CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R007
# The SSO status read is a configuration read the fleet check flags (its
# name mentions sso): it serves the closed fixed-field allowlist model, so
# the served output schema has properties and no free-form fields.
ApiClientUser.get_sso_status = _allowlist_override(
    "get_sso_status", ApiClientUser.get_sso_status, _build_sso_status
)

_CLOSED_MODELS_BY_TOOL: dict[str, type[BaseModel]] = {
    "technitium_dns_get_sso_status": SsoStatusView,
}


# --------------------------------------------------------------------------
# The declarations (Rules 2-4). The verb loop below is the one mechanism for
# the writes; the explicit table declares the GET-verb exceptions. Name-token
# guessing is never a declaration: every declaration here is keyed on the
# method's own verb or on the explicit table.
# --------------------------------------------------------------------------

for _klass in Api.__mro__:
    if _klass is object or _is_base_infrastructure(_klass):
        continue
    for _name, _fn in list(vars(_klass).items()):
        if _name.startswith("_") or not callable(_fn):
            continue
        if _name not in _METHOD_VERBS:
            continue
        # Row: CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R007
        # Every method carries its own declared verb; the served effect and
        # the fleet check read it back from here, never from the tool name.
        _fn.__http_method__ = _METHOD_VERBS[_name]
        # Row: CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R007
        # Every Api method whose own verb is POST/PUT/PATCH/DELETE is
        # declared destructive here (Rule 3: every write tool explicitly
        # declared; Rule 4: one mechanism, keyed on the method's own verb,
        # regeneration-safe).
        if _METHOD_VERBS[_name] in _WRITE_VERBS:
            destructive_operation(_fn)

# Row: CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R007
# The GET-verb methods declared destructive on purpose. Each entry names the
# method and the reason it is value-bearing or a write the fleet check
# classifies as a write. Over-declaration is the safe direction.
_EXPLICIT_GET_DESTRUCTIVE: dict[str, str] = {
    # Row: CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R007
    # Value-bearing (Rule 2): the app configuration file is free-form
    # plugin-defined content that can hold a credential, so the read is
    # declared destructive and returns the real content instead of a model
    # that would drop what a consumer needs.
    "get_app_config": (
        "the app configuration is free-form plugin-defined content that can "
        "hold a credential; declared destructive, real content returned"
    ),
    # Row: CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R007
    # Write-class name (update token, no read-hint token): the fleet check
    # classifies the served tool a write whatever its verb says, so it is
    # declared destructive and served destructive (safe direction).
    "check_for_update": (
        "write-class name (update token, no read-hint token); the fleet "
        "check serves it destructive"
    ),
    # Row: CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R007
    # Value-bearing (Rule 2): the backup is a base64-encoded zip of the
    # server configuration that can carry the auth config (users, groups,
    # permissions), the DNS settings and the TSIG keys. It is free-form
    # binary content, so no closed model can serve it without dropping what
    # a consumer needs: declared destructive, real content returned.
    "backup_settings": (
        "the backup zip is free-form credential-capable server configuration "
        "(auth config, DNS settings, TSIG keys); declared destructive, real "
        "content returned"
    ),
}

for _method in _EXPLICIT_GET_DESTRUCTIVE:
    if _METHOD_VERBS[_method] != "GET":
        raise ValueError(
            f"explicit declaration {_method!r} is not a GET-verb method; "
            "the verb loop owns write-verb methods (R007)"
        )
    destructive_operation(getattr(Api, _method))


# --------------------------------------------------------------------------
# The post-registration alignment pass (the single choke point of the serve
# path runs it as a connector extra registration).
# --------------------------------------------------------------------------


def align_served_effects(mcp: Any) -> None:
    """Serve every tool the annotation and output schema its declaration names.

    Fails closed: a served tool no declaration names raises instead of being
    served undeclared. The served effect follows the declaration, never the
    tool name (the fleet arbiter's rule): a declared tool is served
    destructive and not read-only; every other tool is served read-only and
    not destructive. A write-class tool the declarations do not name also
    raises, so the served surface can never drift from the declarations.
    """
    for name, tool in registered_tools(mcp).items():
        if name in _INGEST_READ_TOOLS:
            method = None
        else:
            method = name.removeprefix(_TOOL_PREFIX)
            if method not in _METHOD_VERBS:
                raise ValueError(
                    f"tool {name!r} has no declared effect; add it to the "
                    "effect declarations in technitium_dns_mcp/tool_effects.py "
                    "(R007)"
                )
        annotations = tool.annotations
        if annotations is None:
            annotations = ToolAnnotations()
            tool.annotations = annotations
        declared = method is not None and is_declared_destructive(getattr(Api, method))
        words = set(name.casefold().split("_"))
        write_class = bool(words & _WRITE_TOKENS) and not (words & _READ_HINT_TOKENS)
        if write_class and not declared:
            raise ValueError(
                f"tool {name!r} is write-class by the fleet check's name "
                "vocabulary but carries no declaration; add it to the "
                "explicit table in technitium_dns_mcp/tool_effects.py (R007)"
            )
        annotations.destructive_hint = declared
        annotations.read_only_hint = not declared
        model = _CLOSED_MODELS_BY_TOOL.get(name)
        if model is not None:
            tool.output_schema = model.model_json_schema()


def register_effect_declarations(context: Any) -> None:
    """The connector extra registration: align the served effects (R007)."""
    align_served_effects(context.server)
