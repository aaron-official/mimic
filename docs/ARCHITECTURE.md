# MIMIC: Video-to-Code Compiler - Architectural Blueprint

This document serves as the ground truth representation of the MIMIC project for AI "Digital Twins" and autonomous agents. It details the project's architectural style, technology stack preferences, systematic patterns, and directory structures.

## 1. Project Mission & Overview
MIMIC is a fully autonomous, multi-agent AI framework engineered to transform YouTube tutorial videos directly into production-ready software applications. Rather than simply summarizing a video, MIMIC converts visual and auditory instructions into structured engineering events. Through a specialized roster of AI agents, it extracts technical specifications, architects a system blueprint, implements backend and frontend logic, executes validation tests, and outputs a secure, deployment-ready codebase.

## 2. 🚀 The Tech Stack
MIMIC abandons standard generic implementations in favor of a specialized, robust ecosystem:

- **Core AI Framework:** **DeepAgents Library** (Custom library `deepagents>=0.1.0`). Provides the backbone of the project: the Supervisor pattern, specialized middleware for tool execution, strict failure recovery logic, and reasoning protocols.
- **Workflow / Orchestration Engine:** **LangGraph** (`langgraph>=0.2.0`). Handles the underlying graph-based state machine and ensures reliable workflow execution between agent nodes.
- **Primary LLM Provider:** **Google Gemini** (`google-genai>=0.1.0`). Specifically utilizing `gemini-3-pro-preview` for its unparalleled deep reasoning and extensive 2M context window necessary for high-fidelity video forensics.
- **Video Extraction:** **yt-dlp** (`yt-dlp>=2024.1.0`). Used by the forensics agent to perform advanced extractions of YouTube tutorials.
- **Web Search & Verification:** **Tavily API** (`tavily-python>=0.3.0`). Grants agents the capability to verify architectural patterns, lookup framework documentation, and conduct security reviews.
- **Output Database Engine:** **SQLite** (via `aiosqlite`). A zero-configuration, file-based database for sandbox apps.
- **CLI & Output Visualization:** **Rich** (`rich>=13.0.0`). Provides a dynamic, verbose, `CrewAI`-style terminal UI logging agent handoffs and tool execution steps.
- **Logging Management:** **Structlog** (`structlog>=24.1.0`).
- **Language:** Python 3.10+

## 3. 🧠 System Architecture & Data Flow
The architecture is inherently a **Supervisor-Agent Model** structured atop LangGraph nodes, significantly enhanced by DeepAgents middleware.

### Macro-Architecture
A central Supervisor orchestrates a team of 6 highly specialized sub-agents. The Supervisor handles escalations, determines the next routing step based on graph state, and resolves deadlocks. Each sub-agent is equipped with fail-safes: if an agent loops or fails to utilize tools correctly 3 consecutive times, a forced `escalate()` callback returns control to the Supervisor.

### Data Flow Pipeline (The "Event Stream")
MIMIC treats video interpretation not as summarization, but as the reconstruction of a temporal **Stream of Engineering Events** (e.g., `EVENT_DEFINE_AGENT`, `EVENT_SET_PROMPT`, `EVENT_ADD_TOOL`).

1. **Input Generation:** User supplies a `YouTube URL` via the CLI.
2. **Analysis (PHOENIX):** Video is analyzed visually and logically. Unstructured pixels are translated into structured, explicit Layer 1 (Datasource/Ground Truth) and Layer 2 (Knowledge/Inferred Logic) data streams.
3. **Architecture Check (TITAN):** The extracted logic is validated against current documentation via web search to ensure the stack is functional and current.
4. **Implementation Phase (FORGE & PRISM):** 
   - Backend APIs, models, and databases are coded and configured.
   - Frontend UI is implemented, with interactive shell and visual verification commands executing.
5. **Quality Assurance (SENTINEL):** Code undergoes automated unit and integration testing via shell execution.
6. **Final Release (AEGIS):** Rigorous security and vulnerability review is applied.
7. **Output Sandboxing:** Verified codebase is compiled and exported natively onto disk at `./mimic_output/workspace/`.

## 4. 🤖 Agent Roster / Core Components
The core logic resides within a team of 6 specialized autonomous roles:

| Agent | Title | Primary Role & Assigned Tools |
| :--- | :--- | :--- |
| **PHOENIX** | Video Forensics Engineer | Extracts technical specifications, system prompts, schemas, and instructions directly from YouTube content. Primary Tool: `analyze_youtube_video`. |
| **TITAN** | Principal Systems Architect | Designs the blueprint, cross-references documentation, and determines the architectural plan. Primary Tool: `web_search`. |
| **FORGE** | Staff Backend Engineer | Constructs APIs, database schemas, and core backend logic. Tools: `run_shell_command`, `web_search`. |
| **PRISM** | Senior Frontend Engineer | Develops the UI architecture and performs visual component verification. Tools: `run_shell_command`, `capture_screenshot`. |
| **SENTINEL**| QA Automation Lead | Writes and executes integration/unit tests continuously to ensure stability and isolate bugs. Tools: `run_shell_command`. |
| **AEGIS** | Release Engineering Manager | Conducts final code reviews, checking for specific security vulnerabilities and adherence to design patterns. Tools: `web_search`. |

## 5. 📁 Directory Structure & Key Files
The codebase separates framework source logic, documentation, and the generated sandbox environment:

```text
mimic/
├── src/
│   └── mimic/
│       ├── __init__.py
│       ├── main.py              # Central application entry point & interactive Rich CLI
│       ├── prompts/             # MANUS-patterned System prompts dictating agent behavior
│       │   ├── phoenix.py, titan.py, forge.py, prism.py, sentinel.py, aegis.py
│       ├── tools/               # Custom tools initialized for the agents (video, search, shell, vision)
│       ├── agents/              
│       │   └── registry.py      # Factory module handling agent creation and tool binding
│       └── core/                
│           ├── supervisor.py    # Primary DeepAgents Supervisor logic and routing
│           ├── middleware.py    # Custom failure, retry, and fallback interaction protocols
│           ├── backend.py       
│           └── config.py        
├── mimic_output/                
│   └── workspace/               # Generates all final application code output here safely
├── deepagent_library/           # Internal reference documentation on DeepAgents concepts (subagents, middleware)
├── .env.template                # Required template for API Keys config
├── requirements.txt             # Pip dependency list
├── pyproject.toml               # Python project configuration (setuptools)
└── README.md                    # Standard user-facing documentation
```

## 6. ⚙️ Critical Development Patterns
MIMIC heavily relies on strict, explicit engineering protocols. Digital twins operating in this repository must adhere to the following rules:

1. **The MANUS Prompt Engineering Pattern:**
   Every single agent's system prompt strictly conforms to the MANUS format. It must follow this exact sequential layout to be processed correctly:
   - `# SYSTEM IDENTITY` (Who they are, optimization goals, context limits)
   - `# MISSION` (The precise semantic objective)
   - `# CORE PROTOCOL` (The deep dive mechanics, separation of extraction layers)
   - `# OUTPUT FORMAT` (Mandatory exact markdown/schema structure they must yield)
   - `# FAILURE PROTOCOL` (How to handle missing data, errors, or ambiguity)

2. **Mandatory Explicit Reasoning (`think()`):**
   Agents cannot simply act. Before taking a potentially destructive or consequential action (such as executing a shell command or making a file change), the agent *must* utilize the `think()` tool to explicitly outline their logical steps in natural language for the Supervisor/CLI stream.

3. **Strict Failure Escalation Middleware (`MimicMiddleware`):**
   Agents are not permitted infinite autonomous loops. The custom `MimicMiddleware` monitors loop conditions and tool-use failures. If an agent loops unproductively or fails a tool call 3 consecutive times, they are instantly halted and a forced `escalate()` callback assigns control back to the Supervisor for reassignment or terminal exit.

4. **Event Stream Driven Design:**
   Rather than treating the video source as a monolithic text summary, PHOENIX forces data into an "Event Stream" Reconstruction (e.g., `EVENT_START`, `EVENT_ROUTER`, `EVENT_DEFINE_AGENT`). This forces downstream engineering agents to rebuild the workflow chronologically and logically as true deterministic engineers.

5. **Sandbox Enforcement:**
   Generated code must never escape (`mimic_output/workspace/`). Any usage of Google Sheets/No-Code APIs are flagged and actively rewritten to strictly use the isolated, internal `aiosqlite` databases in production, maintaining a zero-footprint testability constraint.

## 7. 🛠️ Workflows & Environment

### Developer Setup Commands
Ensure Python 3.10+ is available.
```bash
# 1. Clone/navigate to project
cd mimic

# 2. Install Dependencies (Editable mode is recommended for dev)
pip install -e .
# OR: pip install -r requirements.txt

# 3. Environment Configuration
cp .env.template .env
```

### Essential Environment Variables
The system requires specific LLM and tool provider keys populated in the `.env` file:
- `GOOGLE_API_KEY`: Mandatory for executing Gemini models (deep reasoning, vision analysis).
- `TAVILY_API_KEY`: Mandatory for web searches and verifications by architectural agents.

### Execution
Launch the interactive orchestrator and provide a target YouTube URL when prompted by the Rich terminal:
```bash
python -m mimic.main
# Alternately, run via the registered script:
mimic
```
