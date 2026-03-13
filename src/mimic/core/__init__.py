"""MIMIC Core Package

Infrastructure, configuration, and supervisor setup.
"""

from mimic.core.config import Config, load_config
from mimic.core.backend import create_mimic_backend
from mimic.core.supervisor import create_supervisor, SUPERVISOR_PROMPT
from mimic.core.display import MimicDisplay, get_display
from mimic.core.middleware import (
    MimicMiddleware,
    ReflectionMiddleware,
    TruthfulnessMiddleware,
    EscalationMiddleware,
    think,
    report_issue,
    escalate,
)

__all__ = [
    "Config",
    "load_config",
    "create_mimic_backend",
    "create_supervisor",
    "SUPERVISOR_PROMPT",
    "MimicDisplay",
    "get_display",
    "MimicMiddleware",
    "ReflectionMiddleware",
    "TruthfulnessMiddleware",
    "EscalationMiddleware",
    "think",
    "report_issue",
    "escalate",
]

