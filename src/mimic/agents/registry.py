"""Agent Registry

Factory functions for creating MIMIC agents.

NOTE: DeepAgents provides built-in filesystem tools (ls, read_file, write_file, 
edit_file, glob, grep) via FilesystemMiddleware. We don't need custom filesystem tools.
"""

from typing import Any, Dict, List

from mimic.prompts import (
    PHOENIX_PROMPT,
    TITAN_PROMPT,
    FORGE_PROMPT,
    PRISM_PROMPT,
    SENTINEL_PROMPT,
    AEGIS_PROMPT,
)
from mimic.tools import (
    analyze_youtube_video,
    web_search,
    run_shell_command,
    capture_screenshot,
)
from mimic.core.middleware import MimicMiddleware


# Shared middleware instance for all agents
_mimic_middleware = MimicMiddleware()

# NOTE: Filesystem tools (write_file, read_file, ls, edit_file, glob, grep) are 
# provided automatically by DeepAgents' FilesystemMiddleware via the backend.
# write_todos is provided by TodoListMiddleware.
# We only add domain-specific tools here.


def create_phoenix_agent() -> Dict[str, Any]:
    """Create the PHOENIX agent (Video Forensics Engineer)."""
    return {
        "name": "phoenix",
        "description": "Video Forensics Engineer - Extracts agent patterns from tutorial videos",
        "system_prompt": PHOENIX_PROMPT,
        "tools": [analyze_youtube_video],  # Filesystem tools provided by backend
        "middleware": [_mimic_middleware],
    }


def create_titan_agent() -> Dict[str, Any]:
    """Create the TITAN agent (Principal Agent Architect)."""
    return {
        "name": "titan",
        "description": "Principal Agent Architect - Designs production agent architectures",
        "system_prompt": TITAN_PROMPT,
        "tools": [web_search],  # Filesystem tools provided by backend
        "middleware": [_mimic_middleware],
    }


def create_forge_agent() -> Dict[str, Any]:
    """Create the FORGE agent (Staff Agent Engineer)."""
    return {
        "name": "forge",
        "description": "Staff Agent Engineer - Builds production AI agent systems",
        "system_prompt": FORGE_PROMPT,
        "tools": [web_search, run_shell_command],  # Filesystem tools provided by backend
        "middleware": [_mimic_middleware],
    }


def create_prism_agent() -> Dict[str, Any]:
    """Create the PRISM agent (Senior Agent UI Engineer)."""
    return {
        "name": "prism",
        "description": "Senior Agent UI Engineer - Builds UIs for interacting with agents",
        "system_prompt": PRISM_PROMPT,
        "tools": [run_shell_command, capture_screenshot],  # Filesystem tools provided by backend
        "middleware": [_mimic_middleware],
    }


def create_sentinel_agent() -> Dict[str, Any]:
    """Create the SENTINEL agent (Agent Tester)."""
    return {
        "name": "sentinel",
        "description": "Agent Tester - Tests agent functionality and produces reports",
        "system_prompt": SENTINEL_PROMPT,
        "tools": [run_shell_command],  # Filesystem tools provided by backend
        "middleware": [_mimic_middleware],
    }


def create_aegis_agent() -> Dict[str, Any]:
    """Create the AEGIS agent (Quality Gate)."""
    return {
        "name": "aegis",
        "description": "Quality Gate - Final review with APPROVED/REJECTED decisions",
        "system_prompt": AEGIS_PROMPT,
        "tools": [web_search],  # Filesystem tools provided by backend
        "middleware": [_mimic_middleware],
    }


def get_all_agents() -> List[Dict[str, Any]]:
    """Get all MIMIC agents in the correct workflow order.
    
    Each subagent is configured with a recursion_limit of 500 to allow
    complex operations without hitting step limits.
    """
    agents = [
        create_phoenix_agent(),
        create_titan_agent(),
        create_forge_agent(),
        create_prism_agent(),
        create_sentinel_agent(),
        create_aegis_agent(),
    ]
    
    # Add recursion limit to each subagent
    for agent in agents:
        agent["recursion_limit"] = 500
    
    return agents

