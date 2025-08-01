"""Rich-based Terminal Display Module

Professional, CrewAI-style terminal output for MIMIC.
Provides interactive, real-time visualization of agent execution.
"""

from datetime import datetime
from typing import Any, Dict, Optional

from rich.console import Console, Group
from rich.layout import Layout
from rich.live import Live
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.rule import Rule
from rich.style import Style
from rich.table import Table
from rich.text import Text
from rich.tree import Tree


# Agent styling configuration
AGENT_STYLES = {
    "phoenix": {"color": "magenta", "emoji": "🔥", "role": "Video Forensics Engineer"},
    "titan": {"color": "blue", "emoji": "⚡", "role": "Principal Systems Architect"},
    "forge": {"color": "yellow", "emoji": "🔨", "role": "Staff Backend Engineer"},
    "prism": {"color": "cyan", "emoji": "💎", "role": "Senior Frontend Engineer"},
    "sentinel": {"color": "green", "emoji": "🛡️", "role": "QA Automation Lead"},
    "aegis": {"color": "red", "emoji": "🦅", "role": "Release Engineering Manager"},
    "mimic": {"color": "white", "emoji": "🎭", "role": "Supervisor"},
}

# Phase definitions
PHASES = {
    1: "Analysis",
    2: "Build",
    3: "Test & Review",
}


class MimicDisplay:
    """Main display controller for MIMIC terminal output.
    
    Provides professional, CrewAI-style terminal visualization
    with Rich-based panels, tables, and live updates.
    """
    
    def __init__(self) -> None:
        """Initialize the display with Rich console."""
        self.console = Console()
        self.start_time = datetime.now()
        self.current_agent: Optional[str] = None
        self.current_phase: int = 0
        self.stats = {
            "agents_invoked": 0,
            "tool_calls": 0,
            "build_cycles": 0,
        }
    
    def _get_agent_style(self, agent: str) -> Dict[str, str]:
        """Get styling configuration for an agent."""
        return AGENT_STYLES.get(agent.lower(), AGENT_STYLES["mimic"])
    
    def _format_timestamp(self) -> str:
        """Get formatted current timestamp."""
        return datetime.now().strftime("%H:%M:%S")
    
    def _truncate(self, text: str, max_length: int = 500) -> str:
        """Truncate text with ellipsis if too long."""
        if len(text) > max_length:
            return text[:max_length] + f"... ({len(text) - max_length} more chars)"
        return text

    # ─────────────────────────────────────────────────────────────────────────
    # Banner & Headers
    # ─────────────────────────────────────────────────────────────────────────
    
    def print_banner(self, video_url: str = "") -> None:
        """Print the MIMIC startup banner."""
        banner_text = Text()
        banner_text.append("🎭 ", style="bold")
        banner_text.append("MIMIC", style="bold white")
        banner_text.append(" v2.0", style="dim")
        banner_text.append(" — Video-to-Code Compiler", style="italic")
        
        content = Text()
        content.append("\n")
        if video_url:
            content.append("  📺 Processing: ", style="dim")
            content.append(video_url[:70], style="cyan")
            if len(video_url) > 70:
                content.append("...", style="dim cyan")
        content.append("\n")
        
        panel = Panel(
            Group(banner_text, content),
            border_style="bold cyan",
            padding=(0, 2),
        )
        self.console.print(panel)
        self.console.print()
    
    def print_phase_header(self, phase: int) -> None:
        """Print a phase transition header."""
        self.current_phase = phase
        phase_name = PHASES.get(phase, f"Phase {phase}")
        
        self.console.print()
        self.console.print(
            Rule(f"✨ PHASE {phase}: {phase_name}", style="bold cyan", align="center")
        )
        self.console.print()
    
    def print_completion_header(self, success: bool = True) -> None:
        """Print the completion header."""
        self.console.print()
        if success:
            self.console.print(
                Rule("✅ MIMIC EXECUTION COMPLETE", style="bold green", align="center")
            )
        else:
            self.console.print(
                Rule("❌ MIMIC EXECUTION FAILED", style="bold red", align="center")
            )
        self.console.print()

    # ─────────────────────────────────────────────────────────────────────────
    # Agent Display
    # ─────────────────────────────────────────────────────────────────────────
    
    def print_agent_header(
        self,
        agent: str,
        task: str = "",
        status: str = "Active"
    ) -> None:
        """Print an agent activation header panel."""
        style = self._get_agent_style(agent)
        
        # Track agent invocation
        if agent.lower() != self.current_agent:
            self.stats["agents_invoked"] += 1
            self.current_agent = agent.lower()
        
        # Build agent info
        title = f"{style['emoji']} {agent.upper()} — {style['role']}"
        
        content = Text()
        content.append("Status: ", style="dim")
        content.append(status, style=f"bold {style['color']}")
        if task:
            content.append("\n")
            content.append("Task: ", style="dim")
            content.append(task, style="white")
        
        panel = Panel(
            content,
            title=f"[bold {style['color']}]{title}[/]",
            title_align="left",
            border_style=style["color"],
            padding=(0, 1),
        )
        self.console.print(panel)
    
    def print_handoff(self, from_agent: str, to_agent: str) -> None:
        """Print an agent-to-agent handoff visualization."""
        from_style = self._get_agent_style(from_agent)
        to_style = self._get_agent_style(to_agent)
        
        self.console.print()
        text = Text()
        text.append("  🔀 Handoff: ", style="dim")
        text.append(from_agent.upper(), style=f"bold {from_style['color']}")
        text.append(" ➜ ", style="bold")
        text.append(to_agent.upper(), style=f"bold {to_style['color']}")
        
        self.console.print(text)
        self.console.print(Rule(style="dim"))
        self.console.print()

    # ─────────────────────────────────────────────────────────────────────────
    # Tool Calls & Results
    # ─────────────────────────────────────────────────────────────────────────
    
    def print_tool_call(
        self,
        agent: str,
        tool_name: str,
        args: Optional[Dict[str, Any]] = None
    ) -> None:
        """Print a tool invocation with arguments table."""
        self.stats["tool_calls"] += 1
        style = self._get_agent_style(agent)
        timestamp = self._format_timestamp()
        
        # Header line
        header = Text()
        header.append(f"  [{timestamp}] ", style="dim")
        header.append("🔧 Tool Call: ", style="dim")
        header.append(tool_name, style="bold white")
        self.console.print(header)
        
        # Arguments table
        if args:
            table = Table(
                show_header=False,
                box=None,
                padding=(0, 2),
                expand=False,
            )
            table.add_column("Key", style="cyan", width=20)
            table.add_column("Value", style="white")
            
            for key, value in args.items():
                val_str = str(value)
                if len(val_str) > 60:
                    val_str = val_str[:60] + "..."
                table.add_row(key, val_str)
            
            arg_panel = Panel(
                table,
                border_style="dim",
                padding=(0, 1),
            )
            self.console.print("  ", end="")
            self.console.print(arg_panel)
    
    def print_tool_progress(self, message: str) -> None:
        """Print a progress/status message for tool execution."""
        text = Text()
        text.append("  ⏳ ", style="yellow")
        text.append(message, style="dim italic")
        self.console.print(text)
    
    def print_tool_result(
        self,
        tool_name: str,
        result: str,
        success: bool = True,
        duration: Optional[float] = None
    ) -> None:
        """Print a tool result with success/failure indicator."""
        timestamp = self._format_timestamp()
        
        # Status line
        status_line = Text()
        status_line.append(f"  [{timestamp}] ", style="dim")
        
        if success:
            status_line.append("✅ ", style="green")
            status_line.append("Tool Result: ", style="dim")
        else:
            status_line.append("❌ ", style="red")
            status_line.append("Tool Failed: ", style="dim")
        
        status_line.append(tool_name, style="bold white")
        
        if duration:
            status_line.append(f" ({duration:.1f}s)", style="dim")
        
        self.console.print(status_line)
        
        # Result content (truncated)
        if result:
            truncated = self._truncate(result, 300)
            result_panel = Panel(
                Text(truncated, style="dim" if success else "red"),
                border_style="dim green" if success else "dim red",
                padding=(0, 1),
            )
            self.console.print("  ", end="")
            self.console.print(result_panel)
        
        self.console.print()

    # ─────────────────────────────────────────────────────────────────────────
    # Thinking & Reasoning Display
    # ─────────────────────────────────────────────────────────────────────────
    
    def print_thinking(self, agent: str, content: str) -> None:
        """Print agent thinking/reasoning content."""
        style = self._get_agent_style(agent)
        timestamp = self._format_timestamp()
        
        # Header
        header = Text()
        header.append(f"  [{timestamp}] ", style="dim")
        header.append("💭 ", style=style["color"])
        header.append(f"{agent.upper()} ", style=f"bold {style['color']}")
        header.append("Thinking:", style="dim")
        self.console.print(header)
        
        # Content (truncated with line limit)
        lines = content.strip().split('\n')
        display_lines = lines[:8]  # Max 8 lines
        truncated_content = '\n'.join(display_lines)
        
        if len(lines) > 8:
            truncated_content += f"\n... ({len(lines) - 8} more lines)"
        
        if len(truncated_content) > 400:
            truncated_content = truncated_content[:400] + "..."
        
        content_panel = Panel(
            Text(truncated_content, style="italic"),
            border_style=f"dim {style['color']}",
            padding=(0, 1),
        )
        self.console.print("  ", end="")
        self.console.print(content_panel)
        self.console.print()
    
    def print_output_file(self, filepath: str) -> None:
        """Print notification of file output."""
        text = Text()
        text.append("  📄 ", style="")
        text.append("Output: ", style="dim")
        text.append(filepath, style="bold cyan underline")
        self.console.print(text)
        self.console.print()

    # ─────────────────────────────────────────────────────────────────────────
    # Summary & Stats
    # ─────────────────────────────────────────────────────────────────────────
    
    def print_summary(
        self,
        success: bool = True,
        output_dir: str = "./mimic_output/workspace",
        final_status: str = "APPROVED"
    ) -> None:
        """Print final execution summary with stats."""
        # Calculate duration
        duration = datetime.now() - self.start_time
        minutes = int(duration.total_seconds() // 60)
        seconds = int(duration.total_seconds() % 60)
        time_str = f"{minutes}m {seconds}s" if minutes > 0 else f"{seconds}s"
        
        # Build summary table
        table = Table(
            show_header=False,
            box=None,
            padding=(0, 2),
            expand=False,
        )
        table.add_column("Metric", style="dim", width=20)
        table.add_column("Value", style="white")
        
        table.add_row("Total Time", time_str)
        table.add_row("Agents Invoked", str(self.stats["agents_invoked"]))
        table.add_row("Tool Calls", str(self.stats["tool_calls"]))
        table.add_row("Build Cycles", str(self.stats.get("build_cycles", 1)))
        
        status_style = "bold green" if success else "bold red"
        status_text = Text(final_status, style=status_style)
        table.add_row("Final Status", status_text)
        table.add_row("Output Directory", output_dir)
        
        summary_panel = Panel(
            table,
            title="[bold]📊 Execution Summary[/]",
            title_align="left",
            border_style="cyan",
            padding=(0, 1),
        )
        self.console.print(summary_panel)
        self.console.print()
        
        # Trace link
        trace_text = Text()
        trace_text.append("  🔍 ", style="")
        trace_text.append("View traces: ", style="dim")
        trace_text.append("https://smith.langchain.com", style="cyan underline")
        trace_text.append(" (project: mimic)", style="dim")
        self.console.print(trace_text)
        self.console.print()

    # ─────────────────────────────────────────────────────────────────────────
    # Error & Status Messages
    # ─────────────────────────────────────────────────────────────────────────
    
    def print_error(self, message: str, details: str = "") -> None:
        """Print an error message."""
        error_text = Text()
        error_text.append("❌ ", style="bold red")
        error_text.append("Error: ", style="bold red")
        error_text.append(message, style="red")
        
        if details:
            error_text.append(f"\n   {details}", style="dim red")
        
        error_panel = Panel(
            error_text,
            border_style="red",
            padding=(0, 1),
        )
        self.console.print(error_panel)
    
    def print_warning(self, message: str) -> None:
        """Print a warning message."""
        text = Text()
        text.append("⚠️  ", style="yellow")
        text.append(message, style="yellow")
        self.console.print(text)
    
    def print_success(self, message: str) -> None:
        """Print a success message."""
        text = Text()
        text.append("✅ ", style="green")
        text.append(message, style="green")
        self.console.print(text)
    
    def print_info(self, message: str) -> None:
        """Print an info message."""
        text = Text()
        text.append("ℹ️  ", style="blue")
        text.append(message, style="dim")
        self.console.print(text)
    
    def print_config_status(self, config: Any) -> None:
        """Print configuration status in a styled format."""
        table = Table(
            show_header=False,
            box=None,
            padding=(0, 1),
        )
        table.add_column("Setting", style="dim", width=20)
        table.add_column("Value", style="white")
        
        table.add_row("Output Directory", str(config.output_dir))
        table.add_row("Model", config.model_name)
        table.add_row("Shell Timeout", f"{config.shell_timeout}s")
        table.add_row("Max Iterations", str(config.max_iterations))
        
        # API key status
        google_status = Text("✅ Set", style="green") if config.google_api_key else Text("❌ Missing", style="red")
        tavily_status = Text("✅ Set", style="green") if config.tavily_api_key else Text("❌ Missing", style="red")
        table.add_row("GOOGLE_API_KEY", google_status)
        table.add_row("TAVILY_API_KEY", tavily_status)
        
        config_panel = Panel(
            table,
            title="[bold]🔧 Configuration[/]",
            title_align="left",
            border_style="dim",
            padding=(0, 1),
        )
        self.console.print(config_panel)

    # ─────────────────────────────────────────────────────────────────────────
    # Progress Spinners
    # ─────────────────────────────────────────────────────────────────────────
    
    def create_progress_context(self, message: str = "Working..."):
        """Create a progress context manager for long operations.
        
        Usage:
            with display.create_progress_context("Downloading...") as progress:
                # do work
                progress.update("Processing...")
        """
        return self.console.status(f"[bold cyan]{message}", spinner="dots")
    
    def print_progress_step(self, step: int, total: int, message: str = "") -> None:
        """Print a progress step indicator."""
        text = Text()
        text.append(f"  [{step}/{total}] ", style="dim cyan")
        text.append(message, style="white")
        self.console.print(text)


# Convenience singleton for simple usage
_display_instance: Optional[MimicDisplay] = None


def get_display() -> MimicDisplay:
    """Get or create the global MimicDisplay instance."""
    global _display_instance
    if _display_instance is None:
        _display_instance = MimicDisplay()
    return _display_instance
