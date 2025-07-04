"""MIMIC Agent Prompts Package

Enterprise-grade system prompts for all MIMIC agents.
"""

from mimic.prompts.phoenix import PHOENIX_PROMPT
from mimic.prompts.titan import TITAN_PROMPT
from mimic.prompts.forge import FORGE_PROMPT
from mimic.prompts.prism import PRISM_PROMPT
from mimic.prompts.sentinel import SENTINEL_PROMPT
from mimic.prompts.aegis import AEGIS_PROMPT

__all__ = [
    "PHOENIX_PROMPT",
    "TITAN_PROMPT", 
    "FORGE_PROMPT",
    "PRISM_PROMPT",
    "SENTINEL_PROMPT",
    "AEGIS_PROMPT",
]
