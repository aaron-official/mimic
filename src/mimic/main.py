"""MIMIC - Video-to-Code Compiler

Main entry point for the MIMIC application.
Provides CrewAI-style verbose terminal output using Rich.
"""

import sys
import warnings
from typing import Optional, Dict, Any

# Suppress Pydantic V2 warnings caused by LangChain internals
warnings.filterwarnings("ignore", message='Field name ".*" shadows an attribute in parent "Operation"')
warnings.filterwarnings("ignore", category=UserWarning, module="pydantic")

from mimic.core.config import load_config
from mimic.core.supervisor import create_supervisor
from mimic.core.display import MimicDisplay

# Import GraphRecursionError for graceful handling
try:
    from langgraph.errors import GraphRecursionError
except ImportError:
    GraphRecursionError = RecursionError  # Fallback


def run(video_url: Optional[str] = None) -> None:
    """Run MIMIC on a YouTube video URL.
    
    Args:
        video_url: Optional YouTube URL. If not provided, prompts for input.
    """
    # Initialize display
    display = MimicDisplay()
    
    # Get video URL early for banner
    if not video_url:
        display.print_banner()
        try:
            video_url = input("🎥 Enter YouTube URL: ").strip()
        except EOFError:
            video_url = ""
    else:
        display.print_banner(video_url)
    
    if not video_url:
        display.print_error("No URL provided", "Please provide a YouTube video URL")
        sys.exit(1)
    
    # Load configuration
    config = load_config()
    display.print_config_status(config)
    
    # Validate configuration
    errors = config.validate()
    if errors:
        display.print_error("Configuration Errors", "\\n".join(f"• {e}" for e in errors))
        display.print_warning("Please set the required environment variables or create a .env file.")
        sys.exit(1)
    
    # Update banner with URL if entered interactively
    display.console.print()
    display.print_info(f"Processing: {video_url}")
    display.console.print()
    
    # Create supervisor
    display.print_phase_header(1)
    
    with display.create_progress_context("Creating MIMIC Supervisor..."):
        supervisor = create_supervisor(config)
    
    display.print_success("Supervisor initialized")
    display.console.print()
    
    # Run the pipeline with comprehensive event tracking
    thread_config = {
        "configurable": {"thread_id": "mimic-v2"},
        "recursion_limit": 1000,  # High limit for complex multi-agent workflows
    }
    
    try:
        event_count = 0
        current_agent = "mimic"
        pending_tool_calls: Dict[str, Dict[str, Any]] = {}
        seen_messages = set()  # Track message IDs to avoid duplicates
        
        display.print_info("🚀 Starting agent execution...")
        display.console.print()
        
        # Stream with debug mode to get ALL events including subagents
        for event in supervisor.stream(
            {"messages": [{"role": "user", "content": f"Build app from: {video_url}"}]},
            config=thread_config,
            stream_mode="debug"  # Get detailed events including subagents!
        ):
            event_count += 1
            
            # Debug events have structure: (node_name, event_type, payload)
            if isinstance(event, tuple) and len(event) >= 3:
                node_name, event_type, payload = event[0], event[1], event[2]
                
                # TASK NODE EVENTS - Subagent delegation
                if "task_" in node_name or event_type == "on_chain_start":
                    if "name" in payload:
                        agent_name = payload.get("name", "").replace("task_", "")
                        if agent_name and agent_name != current_agent:
                            task_desc = _get_agent_task(agent_name, "")
                            if current_agent != "mimic":
                                display.print_handoff(current_agent, agent_name)
                            display.print_agent_header(agent_name, task=task_desc)
                            current_agent = agent_name
                
                # CHAT MODEL EVENTS - Agent thinking and tool calls
                elif event_type == "on_chat_model_start":
                    messages = payload.get("messages", [])
                    if messages:
                        last_msg = messages[-1]
                        if hasattr(last_msg, 'content') and last_msg.content:
                            # Extract agent from message
                            agent = getattr(last_msg, 'name', current_agent)
                            if len(last_msg.content) > 50:
                                display.print_thinking(agent, last_msg.content[:500])
                
                elif event_type == "on_chat_model_end":
                    output = payload.get("output", {})
                    if hasattr(output, 'tool_calls') and output.tool_calls:
                        agent = getattr(output, 'name', current_agent)
                        for tc in output.tool_calls:
                            tool_id = tc.get('id', '')
                            tool_name = tc.get('name', 'unknown')
                            tool_args = tc.get('args', {})
                            
                            # Store for matching with result
                            pending_tool_calls[tool_id] = {
                                'name': tool_name,
                                'agent': agent
                            }
                            
                            display.print_tool_call(agent, tool_name, tool_args)
                
                # TOOL EVENTS - Tool execution
                elif event_type == "on_tool_start":
                    tool_name = payload.get("name", "unknown")
                    inputs = payload.get("input", {})
                    display.print_tool_call(current_agent, tool_name, inputs)
                
                elif event_type == "on_tool_end":
                    tool_name = payload.get("name", "unknown")
                    output = payload.get("output", "")
                    success = not any(fail in str(output).upper() for fail in ['ERROR', 'FAILED', 'EXCEPTION'])
                    display.print_tool_result(tool_name, str(output), success)
            
            # Fallback: Process as dict events (old style)
            elif isinstance(event, dict):
                for key, value in event.items():
                    if key == "messages":
                        for msg in value:
                            msg_id = id(msg)
                            if msg_id in seen_messages:
                                continue
                            seen_messages.add(msg_id)
                            
                            sender = getattr(msg, 'name', None) or current_agent
                            content = getattr(msg, 'content', '') or ''
                            
                            # Agent change
                            if sender.lower() != current_agent and sender.lower() != 'mimic':
                                if current_agent != 'mimic':
                                    display.print_handoff(current_agent, sender)
                                task = _get_agent_task(sender, content)
                                display.print_agent_header(sender, task=task)
                                current_agent = sender.lower()
                            
                            # Tool calls
                            tool_calls = getattr(msg, 'tool_calls', [])
                            if tool_calls:
                                for tc in tool_calls:
                                    tool_name = tc.get('name', 'unknown')
                                    tool_args = tc.get('args', {})
                                    display.print_tool_call(sender, tool_name, tool_args)
                            
                            # Thinking
                            elif content and len(content) > 50:
                                display.print_thinking(sender, content)
            
            # Progress every 15 events
            if event_count % 15 == 0:
                display.console.print(f"  [dim cyan]• Event {event_count}[/dim cyan]")
        
        # Success!
        display.console.print()
        display.print_completion_header(success=True)
        display.print_summary(
            success=True,
            output_dir=str(config.output_dir / "workspace"),
            final_status="✅ EXECUTION COMPLETE"
        )
        
    except KeyboardInterrupt:
        display.console.print()
        display.print_warning("Interrupted by user.")
        sys.exit(0)
    
    except GraphRecursionError as e:
        # Graceful handling for recursion limit
        display.console.print()
        display.print_completion_header(success=False)
        display.print_warning(
            "Agent reached maximum step limit (recursion_limit).\n"
            "This usually means:\n"
            "  • The task is very complex and needs more steps\n"
            "  • An agent may be stuck in a reasoning loop\n"
            "  • Check mimic_output/workspace/ for partial results"
        )
        display.print_error(str(e))
        sys.exit(1)
        
    except Exception as e:
        display.console.print()
        display.print_completion_header(success=False)
        display.print_error(str(e))
        
        # Show traceback in debug mode
        import traceback
        display.console.print()
        display.console.print("[dim]Traceback:[/]")
        display.console.print(f"[dim red]{traceback.format_exc()}[/]")
        sys.exit(1)


def _get_agent_task(agent: str, content: str) -> str:
    """Determine agent task from agent name and content context."""
    agent_tasks = {
        "phoenix": "Analyzing video content for technical specifications",
        "titan": "Designing production-ready architecture",
        "forge": "Implementing backend code and tests",
        "prism": "Building frontend UI with visual verification",
        "sentinel": "Executing tests and generating reports",
        "aegis": "Reviewing code quality and security compliance",
    }
    return agent_tasks.get(agent.lower(), "Processing...")


def main():
    """CLI entry point."""
    video_url = sys.argv[1] if len(sys.argv) > 1 else None
    run(video_url)


if __name__ == "__main__":
    main()
