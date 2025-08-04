"""Shell Command Tool

Executes shell commands in the mimic_output workspace directory.
"""

import os
import subprocess
from pathlib import Path
from typing import Optional

from langchain_core.tools import tool


def get_workspace_dir() -> Path:
    """Get the workspace directory for agent operations.
    
    Returns the mimic_output directory, creating it if needed.
    """
    # Find mimic_output relative to current working directory
    cwd = Path.cwd()
    workspace = cwd / "mimic_output" / "workspace"
    workspace.mkdir(parents=True, exist_ok=True)
    return workspace


@tool
def run_shell_command(command: str, timeout: int = 60) -> str:
    """Executes shell commands in the workspace sandbox directory.
    
    IMPORTANT: All commands run in the mimic_output/workspace directory,
    NOT in the project root. This ensures generated files go to the 
    correct location.
    
    Args:
        command: The shell command to execute (e.g., "pip install requests",
                "python src/main.py", "npm run dev")
        timeout: Maximum execution time in seconds (default: 60)
    
    Returns:
        Command output (STDOUT/STDERR) with success/failure indicator
        
    Examples:
        - run_shell_command("pip install -r requirements.txt")
        - run_shell_command("python -m py_compile src/main.py")
        - run_shell_command("python src/main.py", timeout=30)
        - run_shell_command("npm run dev", timeout=10)
    """
    workspace = get_workspace_dir()
    
    try:
        # Use encoding='utf-8' to fix Windows cp1252 encoding errors
        # errors='replace' prevents crashes on invalid characters
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace',  # Replace invalid chars instead of crashing
            timeout=timeout,
            cwd=str(workspace)  # CRITICAL: Run in workspace directory
        )
        
        output = f"STDOUT:\n{result.stdout}\n\nSTDERR:\n{result.stderr}"
        
        if result.returncode != 0:
            return f"❌ FAILED (Exit Code {result.returncode}):\nWorkdir: {workspace}\n{output}"
        
        return f"✅ SUCCESS (in {workspace}):\n{output}"
        
    except subprocess.TimeoutExpired:
        return f"❌ TIMEOUT: Command exceeded {timeout}s limit."
    except Exception as e:
        return f"❌ EXECUTION ERROR: {str(e)}"
