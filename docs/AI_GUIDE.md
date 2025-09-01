# MIMIC - AI Coding Assistant Instructions

> Video-to-Code Compiler: Transform YouTube tutorial videos into production-ready AI agent applications.

## Architecture Overview

MIMIC uses the **DeepAgents supervisor pattern** built on LangGraph:

```
MIMIC Supervisor (Orchestrator)
    └─ task() delegation to 6 specialized agents:
        1. PHOENIX → Video Forensics (analyze_youtube_video)
        2. TITAN   → Architecture Design (web_search)  
        3. FORGE   → Backend Implementation (run_shell_command, web_search)
        4. PRISM   → Frontend UI (run_shell_command, capture_screenshot)
        5. SENTINEL → QA Testing (run_shell_command)
        6. AEGIS   → Final Quality Gate (web_search)
```

**Data Flow:** Video URL → PHOENIX analysis → TITAN blueprint → FORGE+PRISM build → SENTINEL test → AEGIS approve

**Database:** SQLite (zero-config, file-based) - All generated apps use `./data/agent.db` by default. No cloud dependencies.

## Key Directories

| Path | Purpose |
|------|---------|
| `src/mimic/` | Main package |
| `src/mimic/agents/registry.py` | Agent factory with tool assignments |
| `src/mimic/prompts/` | Per-agent system prompts (phoenix.py, titan.py, etc.) |
| `src/mimic/tools/` | Tool implementations (video, search, shell, screenshot, filesystem) |
| `src/mimic/core/supervisor.py` | Supervisor prompt + `create_supervisor()` |
| `src/mimic/core/middleware.py` | Custom `MimicMiddleware` with `think()`, `report_issue()`, `escalate()` |
| `mimic_output/workspace/` | All generated code goes here (maps to `/workspace/` in prompts) |
| `deepagent_library/` | Reference docs for DeepAgents patterns |

## Critical Patterns

### 1. Agent Creation Pattern
New agents must follow the registry pattern in `agents/registry.py`:
```python
def create_new_agent() -> Dict[str, Any]:
    return {
        "name": "agent_name",
        "description": "Brief description",
        "system_prompt": AGENT_PROMPT,  # From prompts/
        "tools": [tool1, tool2] + _standard_tools,
        "middleware": [_mimic_middleware],
    }
```

### 2. Middleware Integration
All agents use `MimicMiddleware` providing three critical tools:
- `think(reasoning)` - Structured reasoning before decisions
- `report_issue(type, description, attempted, blocking)` - Honest failure reporting
- `escalate(reason, attempts, tried, blocking)` - Supervisor escalation after 3+ failures

### 3. Output Path Convention
**All generated files MUST go to `/workspace/`** which maps to `mimic_output/workspace/`. Never write directly to `src/`.

### 4. Model Configuration
Gemini models use `include_thoughts=True` for thought signatures. Model inheritance is automatic - don't inject models into subagents (see supervisor.py:184-189).

## Developer Workflow

```bash
# Setup
pip install -r requirements.txt
cp .env.template .env  # Add GOOGLE_API_KEY, TAVILY_API_KEY

# Run
python -m mimic.main  # Interactive prompt for YouTube URL
# or
mimic  # CLI entry point after pip install -e .
```

## Environment Variables

| Variable | Required | Default |
|----------|----------|---------|
| `GOOGLE_API_KEY` | Yes | - |
| `TAVILY_API_KEY` | Yes | - |
| `LANGSMITH_API_KEY` | No | - (enables tracing) |
| `MIMIC_MODEL` | No | `google_genai:gemini-3-pro-preview` |
| `MIMIC_OUTPUT_DIR` | No | `./mimic_output` |
| `MIMIC_SHELL_TIMEOUT` | No | 60 |
| `MIMIC_MAX_ITERATIONS` | No | 3 |

## Prompt Engineering Guidelines

Agent prompts in `src/mimic/prompts/` follow the **MANUS pattern**:
1. **SYSTEM IDENTITY** - Role, model, capabilities
2. **MISSION** - Clear objective
3. **Core Protocol** - Specific extraction/build rules
4. **OUTPUT FORMAT** - Expected deliverables (always to `/workspace/`)
5. **FAILURE PROTOCOL** - How to handle edge cases

See `prompts/phoenix.py` for the canonical example with DATASOURCE vs KNOWLEDGE separation.

## Testing & Verification

No automated test suite exists. Manual verification:
1. Run `python -m mimic.main` with a test YouTube URL
2. Check `mimic_output/workspace/` for generated artifacts
3. Monitor Rich terminal output for agent activity

## Common Gotchas

- **AgentMiddleware Import:** The middleware inheritance chain uses fallback imports (see middleware.py:16-22)
- **No Chat Mode:** Agents are designed for action, not conversation - see supervisor prompt rule "No Chat"
- **3-Attempt Limit:** Agents must escalate after 3 failures, not loop indefinitely
- **write_todos():** Built-in DeepAgents tool for task tracking - don't create task.md files
