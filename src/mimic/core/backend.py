"""Backend Configuration

File system backends for agent workspace and persistent storage.
"""

from pathlib import Path
from typing import Callable

from deepagents.backends import (
    CompositeBackend,
    FilesystemBackend,
    StoreBackend,
)


def create_mimic_backend(output_dir: Path) -> Callable:
    """Create the MIMIC backend factory.
    
    The backend routes:
    - /workspace/ → Real filesystem (output_dir)
    - /standards/ → InMemoryStore (persistent knowledge)
    
    Args:
        output_dir: Path to the output directory for generated code
    
    Returns:
        Backend factory function for create_deep_agent
    """
    # Ensure output directory exists
    output_dir.mkdir(parents=True, exist_ok=True)
    
    def backend_factory(runtime):
        return CompositeBackend(
            # Files written to /workspace/ go to output_dir on disk
            default=FilesystemBackend(
                root_dir=str(output_dir),
                virtual_mode=True
            ),
            routes={
                # Files written to /standards/ go to the InMemoryStore
                "/standards/": StoreBackend(runtime)
            }
        )
    
    return backend_factory


def seed_engineering_standards(store) -> None:
    """Pre-seed the store with enterprise engineering standards.
    
    Args:
        store: InMemoryStore instance to populate
    """
    store.put(("documents", "standards"), "engineering_rules.md", {
        "content": """
# ENTERPRISE ENGINEERING STANDARDS

## 1. Database
- Use PostgreSQL (via `psycopg2` or `asyncpg`) for all persistent data
- SQLite is only acceptable for local testing
- All schemas must have proper indexes and constraints

## 2. Logging
- Use `structlog` with JSON output format
- No `print()` statements in production code
- Log levels: DEBUG, INFO, WARNING, ERROR, CRITICAL

## 3. Configuration
- All API keys must use `os.environ`
- Use `python-dotenv` for local development
- Provide `.env.template` with all required variables

## 4. Code Style
- Follow Black formatter (88 character line limit)
- Type annotations on all public functions
- Google-style docstrings

## 5. Error Handling
- Use custom exception classes
- Never catch bare `Exception` without re-raising
- Log all errors with full context

## 6. Testing
- All code must have simulation tests
- Mock external APIs in tests
- Test files in `/workspace/tests/`

## 7. Security
- No hardcoded secrets
- Input validation on all endpoints
- Use parameterized queries (no SQL injection)
"""
    })
