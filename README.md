<div align="center">

# 🎭 MIMIC
**The Autonomous Video-to-Code Compiler**

[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-blue.svg?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/downloads/)
[![Powered by Gemini](https://img.shields.io/badge/Powered%20by-Gemini%203%20Pro-4285F4?style=for-the-badge&logo=google&logoColor=white)](https://deepmind.google/technologies/gemini/)
[![LangGraph Workflow](https://img.shields.io/badge/Workflow-LangGraph-ff69b4.svg?style=for-the-badge)](https://langchain-ai.github.io/langgraph/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](https://opensource.org/licenses/MIT)
[![Terminal UI](https://img.shields.io/badge/CLI-Rich-00cc00.svg?style=for-the-badge)](https://github.com/Textualize/rich)

🎬 *Transform YouTube coding tutorials directly into fully-tested, production-ready software applications using a specialized team of AI agents.*

[Features](#-key-features) • [How it Works](#-system-architecture) • [Installation](#️-quick-start) • [The Agents](#-meet-the-agent-team)

</div>

---

## 🚀 About MIMIC

**MIMIC** is a fully autonomous, multi-agent AI framework designed to automate the entire software development lifecycle. Instead of manually following along with a 2-hour YouTube tutorial, MIMIC consumes the video, extracts the technical specifications, and unleashes a team of specialized AI engineering agents to build the application for you.

From backend API design and frontend UI development to automated QA testing and security reviews—MIMIC handles it all in a secure, zero-footprint local sandbox.

---

## ⚡ Key Features

- **📺 Video Forensics:** Directly downloads and analyzes YouTube videos to extract architecture blueprints, API schemas, and UI layout logic.
- **🤖 Multi-Agent Collaboration:** Utilizes a highly specialized 6-agent roster operating under a Supervisor pattern.
- **🛡️ Failure-Resilient Middleware:** Built-in "LLM-as-Judge" escalation protocols. If an agent loops or fails, it explicitly reasons (`think()`), reports the issue, and escalates to the Supervisor.
- **📦 Zero-Config Execution:** Sandboxed output generation using SQLite backends. No cloud infrastructure required to test the generated apps.
- **🖥️ Cinematic Terminal UI:** Real-time visibility into agent thinking, tool execution, and state handoffs via a vibrant `Rich` terminal interface.

---

## 🛠️ The Tech Stack

MIMIC Abandons standard generic agent implementations in favor of a specialized, robust ecosystem:

| Component | Technology | Description |
| :--- | :--- | :--- |
| **Orchestration** | **DeepAgents** / **LangGraph** | The workflow engine providing the graph-based state machine, Supervisor routing, and fallback middleware. |
| **Intelligence** | **Google Gemini** | Utilizing `gemini-3-pro-preview` for deep reasoning and its massive 2M token context window for video analysis. |
| **Verification** | **Tavily API** | Empowers agents to search the web for the latest framework documentation and CVE security reviews. |
| **CLI Display** | **Rich** | Provides the dynamic, verbose terminal UI to track agent progress. |
| **Data Engine** | **SQLite** (`aiosqlite`) | File-based database automatically provisioned for generated apps. |

---

## 🧠 System Architecture

MIMIC functions as an **Event Stream Pipeline**. It treats video interpretation not as summarization, but as the reconstruction of a chronologically sound sequence of engineering tasks.

```mermaid
graph LR
    A[YouTube URL] --> B{PHOENIX}
    B -- Extracts Blueprint --> C{TITAN}
    C -- Architects System --> D[Supervisor]
    D --> E(FORGE: Backend)
    D --> F(PRISM: Frontend)
    E --> G{SENTINEL: QA Test}
    F --> G
    G -- Passes Tests --> H{AEGIS: Security}
    H -- Approved --> I[(Local Workspace)]
    
    style B fill:#e0b0ff,stroke:#333
    style C fill:#add8e6,stroke:#333
    style E fill:#ffffe0,stroke:#333
    style F fill:#e0ffff,stroke:#333
    style G fill:#90ee90,stroke:#333
    style H fill:#ffcccb,stroke:#333
```

---

## 🤖 Meet the Agent Team

MIMIC employs a highly defined roster of digital engineers:

*   🔥 **PHOENIX (Video Forensics):** Extracts specs, logic, and instructions directly from video assets.
*   ⚡ **TITAN (Principal Architect):** Designs blueprints and verifies tech stack documentation via live web search.
*   🔨 **FORGE (Staff Backend Eng):** Constructs APIs, database schemas, and core heavy-lifting logic.
*   💎 **PRISM (Senior UI Eng):** Develops the frontend UI components and performs visual DOM verification.
*   🛡️ **SENTINEL (QA Automation):** Writes and executes integration pipelines to ensure absolute stability.
*   🦅 **AEGIS (Release Manager):** Conducts final vulnerability reviews before codebase approval.

---

## ⚙️ Quick Start

### 1. Installation

Ensure you have Python 3.10+ installed.

```bash
# Clone the repository
git clone https://github.com/aaron-official/mimic.git
cd mimic

# Install dependencies
pip install -r requirements.txt

# Or install as an editable package
pip install -e .
```

### 2. Environment Configuration

Copy the environment template and populate your API keys:

```bash
cp .env.template .env
```
*   `GOOGLE_API_KEY`: Required for Gemini model access and video ingestion.
*   `TAVILY_API_KEY`: Required for web search verification tools.

### 3. Run the Compiler

Launch the interactive CLI and paste a target YouTube tutorial URL:

```bash
python -m mimic.main
# Or run globally if installed:
# mimic
```

> **Note:** All generated code produced by the team will be safely sandboxed and written directly into the `./mimic_output/workspace/` directory to protect your host machine.

---

## 📁 Repository Structure

```text
mimic/
├── src/                 # Framework Source Code
│   └── mimic/
│       ├── main.py      # CLI Entry Point & Rich Display
│       ├── core/        # Supervisor & Middleware Logic
│       ├── agents/      # Agent Registry & Factory
│       ├── prompts/     # MANUS-Patterned System Prompts
│       └── tools/       # Domain-Specific Build Tools
├── docs/                # Technical Documentation & Reference
│   ├── ARCHITECTURE.md  # System Design
│   ├── AI_GUIDE.md      # LLM-specific instructions
│   └── reference/       # DeepAgents library documentation
├── mimic_output/        # Sandbox Workspace (Gitignored)
├── .env.template        # Environment Config Template
├── requirements.txt     # Dependencies
├── pyproject.toml       # Build Configuration
├── LICENSE              # MIT License
├── CONTRIBUTING.md      # Contribution Guidelines
└── README.md            # Entry point Documentation
```

---

## 🤝 Contributing
Contributions are welcome! Please feel free to submit a Pull Request. Currently looking for enhancements in testing coverage, support for alternative LLMs, and new sub-agent specializations.

---

## 📄 License
This project is licensed under the [MIT License](LICENSE).
