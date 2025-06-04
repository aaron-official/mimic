"""MIMIC Custom Middleware

Implements CL4R1T4S-inspired enhancements via deepagents middleware:
- ReflectionMiddleware: Think tool for structured reasoning
- TruthfulnessMiddleware: Report issues honestly
- EscalationMiddleware: Escalate to supervisor after repeated failures

Note: MIMIC uses LLM-as-judge pattern - escalations go to the SUPERVISOR 
agent, not to humans.
"""

from typing import Optional
from langchain_core.tools import tool

# AgentMiddleware is required for custom middleware
from langchain.agents.middleware import AgentMiddleware


# =============================================================================
# REFLECTION MIDDLEWARE
# =============================================================================

@tool
def think(reasoning: str) -> str:
    """Use this tool to reason through complex decisions before taking action.
    
    Call this tool BEFORE:
    - Finalizing architecture or design decisions
    - Completing tasks and reporting done
    - When uncertain about the next step
    - Before escalating issues to supervisor
    
    Args:
        reasoning: Your structured thinking. Include:
            1. What do I know?
            2. What am I uncertain about?
            3. What could go wrong?
            4. My decision and rationale
    
    Returns:
        Confirmation that reasoning was recorded
    """
    # The reasoning is captured in the tool call history
    # This allows for reflection and debugging later
    return "✓ Reasoning recorded. You may now proceed with your decision."


class ReflectionMiddleware(AgentMiddleware):
    """Middleware that provides a think tool for structured reasoning.
    
    Inspired by DEVIN's <think> command which requires agents to
    reason through complex decisions before acting.
    """
    
    tools = [think]
    
    system_prompt = """
## THINK BEFORE CRITICAL DECISIONS

You have access to a `think` tool. Use it to reason through complex situations
before taking action. This is NOT optional for critical decisions.

### When to use `think`:
- Before finalizing any architecture or design decisions
- Before declaring a task complete
- When you've failed at something and need to try a different approach
- When the path forward is unclear
- Before escalating issues to the supervisor

### How to structure your thinking:
1. **What do I know?** - Facts and confirmed information
2. **What am I uncertain about?** - Gaps in knowledge
3. **What could go wrong?** - Potential failure modes
4. **Decision** - Your choice and the rationale behind it
"""


# =============================================================================
# TRUTHFULNESS MIDDLEWARE
# =============================================================================

@tool
def report_issue(
    issue_type: str,
    description: str,
    attempted_solutions: str,
    blocking: bool = False
) -> str:
    """Report an issue honestly instead of working around it with fake data.
    
    Use this tool when you encounter problems that you cannot solve. 
    NEVER create fake data, mock responses, or pretend broken code works.
    This report goes to the SUPERVISOR agent for evaluation.
    
    Args:
        issue_type: Category of issue (e.g., "test_failure", "api_error", 
                    "missing_dependency", "environment_issue", "unclear_requirements")
        description: Clear description of what's wrong
        attempted_solutions: What you've already tried (be specific)
        blocking: Set to True if work cannot continue until resolved
    
    Returns:
        Acknowledgment - supervisor will evaluate and decide next steps
    """
    status = "BLOCKING" if blocking else "NON-BLOCKING"
    return f"""
� Issue Reported to Supervisor ({status})

Type: {issue_type}
Description: {description}
Attempted: {attempted_solutions}

Supervisor will evaluate and provide guidance.
"""


class TruthfulnessMiddleware(AgentMiddleware):
    """Middleware that enforces honest reporting of issues.
    
    Inspired by DEVIN's truthfulness rules:
    - Never create fake sample data
    - Never mock/override with fake data when tests fail
    - Never pretend broken code is working
    
    Issues are reported to the SUPERVISOR (LLM-as-judge), not humans.
    """
    
    tools = [report_issue]
    
    system_prompt = """
## TRUTHFULNESS PROTOCOL (CRITICAL)

You MUST operate with complete honesty. Violations of these rules are unacceptable:

### NEVER DO:
- ❌ Create fake sample data or placeholder content when real data is needed
- ❌ Mock or override with fake data just to make tests pass
- ❌ Pretend broken code is working when you test it
- ❌ Modify tests to make them pass instead of fixing the code
- ❌ Hide errors or failures from the supervisor

### ALWAYS DO:
- ✅ Report issues honestly using `report_issue` tool
- ✅ Acknowledge when something isn't working
- ✅ Document what you've tried before escalating
- ✅ Be transparent about uncertainty

If you cannot solve a problem honestly, report it to the supervisor.
"""


# =============================================================================
# ESCALATION MIDDLEWARE
# =============================================================================

@tool
def escalate(
    reason: str,
    attempts_made: int,
    what_was_tried: str,
    blocking: bool = True
) -> str:
    """Escalate an issue to the SUPERVISOR after repeated failures.
    
    Use this tool when:
    - You've failed 3+ times at the same task
    - You're blocked on missing credentials or access
    - The environment is broken and you can't work around it
    - You need a decision from the supervisor
    
    The supervisor (LLM) will evaluate and decide next steps.
    
    Args:
        reason: Why you're escalating (be specific)
        attempts_made: How many times you've tried to solve this
        what_was_tried: Detailed list of approaches attempted
        blocking: True if work cannot continue, False if can work around
    
    Returns:
        Escalation notice for supervisor evaluation
    """
    status = "BLOCKED" if blocking else "NEEDS_ATTENTION"
    return f"""
🆘 ESCALATION TO SUPERVISOR ({status})

Reason: {reason}
Attempts Made: {attempts_made}
What Was Tried: {what_was_tried}

{"Agent is BLOCKED - cannot proceed without supervisor decision." if blocking else "Agent can continue with other work while awaiting guidance."}

Supervisor: Please evaluate and provide next steps.
"""


class EscalationMiddleware(AgentMiddleware):
    """Middleware that provides structured escalation for failures.
    
    Inspired by REPLIT's rule: "If you fail after multiple attempts (>3), 
    ask for help." In MIMIC, help comes from the SUPERVISOR agent (LLM-as-judge).
    """
    
    tools = [escalate]
    
    system_prompt = """
## ESCALATION PROTOCOL

You have an `escalate` tool for reporting blocking issues to the SUPERVISOR.

### ESCALATE WHEN:
- You've failed 3+ times at the same task
- You're blocked on missing API keys or credentials
- The environment is broken (wrong versions, missing deps)
- You need supervisor approval for a critical decision
- The requirements are ambiguous and you need clarification

### DO NOT ESCALATE FOR:
- Normal debugging (try at least 3 times first)
- Things you can figure out from documentation
- Temporary errors (retry first)

### ESCALATION RULES:
1. **Think first** - Use `think` tool before escalating
2. **Document attempts** - List what you've tried
3. **Be specific** - Vague escalations waste cycles
4. **Don't loop** - If you've escalated, STOP trying the same thing
"""


# =============================================================================
# COMBINED MIMIC MIDDLEWARE
# =============================================================================

class MimicMiddleware(AgentMiddleware):
    """Combined middleware with all MIMIC enhancements.
    
    Provides:
    - think: Structured reasoning before decisions
    - report_issue: Honest issue reporting to supervisor
    - escalate: Structured failure escalation to supervisor
    
    All escalations go to the SUPERVISOR agent (LLM-as-judge pattern).
    """
    
    tools = [think, report_issue, escalate]
    
    system_prompt = """
## MIMIC AGENT PROTOCOLS

You are equipped with special tools for professional agent behavior.
All escalations go to the SUPERVISOR agent (not humans).

### 1. THINK BEFORE ACTING
Use `think` tool before critical decisions. Structure your reasoning:
- What do I know?
- What am I uncertain about?
- What could go wrong?
- My decision and rationale

### 2. TRUTHFULNESS (CRITICAL)
NEVER fake data. NEVER pretend broken code works. Use `report_issue` to:
- Document problems honestly
- Track what you've tried
- Report to supervisor for evaluation

### 3. ESCALATION RULES
Use `escalate` tool when:
- Failed 3+ times at same task
- Blocked on credentials/access
- Need supervisor decision

The SUPERVISOR will evaluate and provide guidance.

### FAILURE LOOP PREVENTION
If you've tried something 3 times and it's not working:
1. Call `think` to analyze why
2. Call `escalate` with details
3. STOP attempting the same approach
4. Wait for supervisor guidance
"""


# Export all middleware
__all__ = [
    "ReflectionMiddleware",
    "TruthfulnessMiddleware", 
    "EscalationMiddleware",
    "MimicMiddleware",
    "think",
    "report_issue",
    "escalate",
]

