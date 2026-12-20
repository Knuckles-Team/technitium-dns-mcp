"""CONCEPT:AU-ECO.messaging.native-backend-abstraction Unified ecosystem initialization dynamic check."""

from scion_sdk.connector import Connector

from technitium_dns_mcp import tool_effects
from technitium_dns_mcp.api_client import Api
from technitium_dns_mcp.auth import get_client

connector = Connector(
    api=Api,
    get_client=get_client,
    tools="technitium_dns_mcp.mcp_server",
    instructions="Technitium DNS Server MCP Server - Managed dynamic operations.",
    transports=(
        "stdio",
        "streamable-http",
    ),
    # R007: the served effect declarations are applied at import (the import
    # of tool_effects above) and the served annotations and output schemas
    # are aligned to them right after the tool surface registers.
    extra_registrations=(tool_effects.register_effect_declarations,),
)
