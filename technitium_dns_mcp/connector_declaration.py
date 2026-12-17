"""What Technitium DNS provides to the core (SCION-CONNECTOR-CONTROL-R075.9).

Declared in typed code; the served ``connector://resources`` is derived from it.
"""

from __future__ import annotations

from scion_sdk.manifest.connector_declaration import (
    ConnectorDeclaration,
    DashboardCard,
)

DECLARATION = ConnectorDeclaration.provides_nothing(
    title="Technitium DNS",
    dashboard=DashboardCard(
        widget_type="technitium",
        name="Technitium DNS",
        category="Infrastructure",
        icon="globe",
        env_prefix="TECHNITIUM_DNS",
    ),
)
