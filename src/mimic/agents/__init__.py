"""MIMIC Agents Package

Agent configurations and registry.
"""

from mimic.agents.registry import (
    create_phoenix_agent,
    create_titan_agent,
    create_forge_agent,
    create_prism_agent,
    create_sentinel_agent,
    create_aegis_agent,
    get_all_agents,
)

__all__ = [
    "create_phoenix_agent",
    "create_titan_agent",
    "create_forge_agent",
    "create_prism_agent",
    "create_sentinel_agent",
    "create_aegis_agent",
    "get_all_agents",
]
