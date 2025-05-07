"""Configuration Management

Handles environment variables and application configuration.
"""

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv


@dataclass
class Config:
    """MIMIC configuration settings."""
    
    # API Keys
    google_api_key: str
    tavily_api_key: str
    
    # Paths
    output_dir: Path
    
    # Model Settings - use google_genai: prefix to use API key (not Vertex AI)
    model_name: str = "google_genai:gemini-3-pro-preview"
    
    # Execution Settings
    shell_timeout: int = 60
    max_iterations: int = 3
    
    def validate(self) -> list[str]:
        """Validate configuration and return list of errors."""
        errors = []
        
        if not self.google_api_key:
            errors.append("GOOGLE_API_KEY is required")
        
        if not self.tavily_api_key:
            errors.append("TAVILY_API_KEY is required")
        
        return errors
    
    def is_valid(self) -> bool:
        """Check if configuration is valid."""
        return len(self.validate()) == 0


def load_config(env_path: Optional[str] = None) -> Config:
    """Load configuration from environment variables.
    
    Args:
        env_path: Optional path to .env file. If not provided,
                 looks in current directory and parent directories.
    
    Returns:
        Config object with loaded settings
    """
    # Load .env file if it exists
    if env_path:
        load_dotenv(env_path)
    else:
        load_dotenv()
    
    # Get output directory
    output_dir = os.environ.get("MIMIC_OUTPUT_DIR", "./mimic_output")
    output_path = Path(output_dir).resolve()
    output_path.mkdir(parents=True, exist_ok=True)
    
    return Config(
        google_api_key=os.environ.get("GOOGLE_API_KEY", ""),
        tavily_api_key=os.environ.get("TAVILY_API_KEY", ""),
        output_dir=output_path,
        model_name=os.environ.get("MIMIC_MODEL", "google_genai:gemini-3-pro-preview"),
        shell_timeout=int(os.environ.get("MIMIC_SHELL_TIMEOUT", "60")),
        max_iterations=int(os.environ.get("MIMIC_MAX_ITERATIONS", "3")),
    )


def print_config_status(config: Config) -> None:
    """Print configuration status to console."""
    print("🔧 MIMIC Configuration:")
    print(f"   Output Directory: {config.output_dir}")
    print(f"   Model: {config.model_name}")
    print(f"   Shell Timeout: {config.shell_timeout}s")
    print(f"   Max Iterations: {config.max_iterations}")
    print()
    
    # Check API keys
    if config.google_api_key:
        print("   ✅ GOOGLE_API_KEY: Set")
    else:
        print("   ❌ GOOGLE_API_KEY: Missing")
    
    if config.tavily_api_key:
        print("   ✅ TAVILY_API_KEY: Set")
    else:
        print("   ❌ TAVILY_API_KEY: Missing")
