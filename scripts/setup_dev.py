#!/usr/bin/env python3
"""Cross-platform development environment setup for MCP Blockchain Scanner.

Works on Windows, macOS, and Linux.
- Creates virtual environment
- Installs dependencies
- Generates .env from template
- Auto-configures Claude Desktop (optional)
"""

import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path


def get_project_root() -> Path:
    """Get the project root directory."""
    return Path(__file__).parent.parent.resolve()


def get_python_executable() -> str:
    """Find suitable Python 3.10+ executable."""
    # Try common Python commands
    candidates = ["python3", "python", "python3.12", "python3.11", "python3.10"]

    if platform.system() == "Windows":
        candidates = ["python", "py -3"] + candidates

    for cmd in candidates:
        try:
            result = subprocess.run(
                cmd.split() + ["--version"],
                capture_output=True,
                text=True,
                shell=(platform.system() == "Windows" and " " in cmd),
            )
            if result.returncode == 0:
                version = result.stdout.strip()
                # Parse version (e.g., "Python 3.11.5")
                parts = version.split()[1].split(".")
                major, minor = int(parts[0]), int(parts[1])
                if major >= 3 and minor >= 10:
                    print(f"Found {version}")
                    return cmd.split()[0] if " " not in cmd else cmd
        except (subprocess.SubprocessError, FileNotFoundError, IndexError, ValueError):
            continue

    print("ERROR: Python 3.10+ required but not found")
    sys.exit(1)


def create_venv(project_root: Path, python_cmd: str) -> Path:
    """Create virtual environment."""
    venv_path = project_root / ".venv"

    if venv_path.exists():
        print(f"Virtual environment already exists at {venv_path}")
        return venv_path

    print(f"Creating virtual environment at {venv_path}...")

    cmd = python_cmd.split() if " " in python_cmd else [python_cmd]
    subprocess.run(cmd + ["-m", "venv", str(venv_path)], check=True)

    print("Virtual environment created")
    return venv_path


def get_venv_python(venv_path: Path) -> Path:
    """Get path to Python in virtual environment."""
    if platform.system() == "Windows":
        return venv_path / "Scripts" / "python.exe"
    return venv_path / "bin" / "python"


def install_dependencies(venv_python: Path, project_root: Path) -> None:
    """Install project dependencies."""
    requirements = project_root / "requirements.txt"

    if not requirements.exists():
        print("WARNING: requirements.txt not found, skipping dependency install")
        return

    print("Installing dependencies...")
    subprocess.run(
        [str(venv_python), "-m", "pip", "install", "--upgrade", "pip"],
        check=True,
        capture_output=True,
    )
    subprocess.run(
        [str(venv_python), "-m", "pip", "install", "-r", str(requirements)],
        check=True,
    )
    print("Dependencies installed")


def setup_env_file(project_root: Path) -> None:
    """Create .env from .env.example if it doesn't exist."""
    env_file = project_root / ".env"
    env_example = project_root / ".env.example"

    if env_file.exists():
        print(".env already exists, skipping")
        return

    if env_example.exists():
        shutil.copy(env_example, env_file)
        print("Created .env from .env.example")
        print("  -> Edit .env to add your API keys")
    else:
        # Create minimal .env
        env_content = """# MCP Blockchain Scanner Configuration
# Get API keys from:
#   Ethereum: https://etherscan.io/apis
#   BSC: https://bscscan.com/apis

ETHERSCAN_API_KEY=your_etherscan_api_key_here
BSCSCAN_API_KEY=your_bscscan_api_key_here
RATE_LIMIT=5
"""
        env_file.write_text(env_content)
        print("Created .env template")
        print("  -> Edit .env to add your API keys")


def get_claude_config_path() -> Path:
    """Get Claude Desktop configuration file path."""
    system = platform.system()

    if system == "Darwin":  # macOS
        return Path.home() / "Library" / "Application Support" / "Claude" / "claude_desktop_config.json"
    elif system == "Windows":
        appdata = os.environ.get("APPDATA", "")
        if appdata:
            return Path(appdata) / "Claude" / "claude_desktop_config.json"
        return Path.home() / "AppData" / "Roaming" / "Claude" / "claude_desktop_config.json"
    else:  # Linux
        return Path.home() / ".config" / "Claude" / "claude_desktop_config.json"


def configure_claude_desktop(project_root: Path, venv_python: Path) -> None:
    """Add MCP server to Claude Desktop configuration."""
    config_path = get_claude_config_path()

    print(f"\nClaude Desktop config: {config_path}")

    # Load existing config or create new
    config = {"mcpServers": {}}
    if config_path.exists():
        try:
            config = json.loads(config_path.read_text())
            if "mcpServers" not in config:
                config["mcpServers"] = {}
        except json.JSONDecodeError:
            print("WARNING: Existing config is invalid, backing up...")
            backup_path = config_path.with_suffix(".json.backup")
            shutil.copy(config_path, backup_path)
            config = {"mcpServers": {}}

    # Server entry
    server_name = "blockchain-scanner"
    server_config = {
        "command": str(venv_python),
        "args": ["-m", "core.server"],
        "cwd": str(project_root / "src"),
        "env": {
            "ETHERSCAN_API_KEY": "${ETHERSCAN_API_KEY}",
            "BSCSCAN_API_KEY": "${BSCSCAN_API_KEY}",
        },
    }

    if server_name in config["mcpServers"]:
        print(f"MCP server '{server_name}' already configured")
        response = input("Overwrite? [y/N]: ").strip().lower()
        if response != "y":
            return

    config["mcpServers"][server_name] = server_config

    # Ensure parent directory exists
    config_path.parent.mkdir(parents=True, exist_ok=True)

    # Write config with nice formatting
    config_path.write_text(json.dumps(config, indent=2))
    print(f"Added '{server_name}' to Claude Desktop config")
    print("\nNOTE: Replace ${ETHERSCAN_API_KEY} and ${BSCSCAN_API_KEY}")
    print("      with actual API keys in the Claude config, OR set them")
    print("      as environment variables in your shell profile.")


def print_next_steps(project_root: Path, venv_path: Path) -> None:
    """Print next steps for the user."""
    system = platform.system()

    if system == "Windows":
        activate_cmd = f".venv\\Scripts\\activate"
    else:
        activate_cmd = "source .venv/bin/activate"

    print("\n" + "=" * 50)
    print("Setup complete!")
    print("=" * 50)
    print("\nNext steps:")
    print(f"  1. cd {project_root}")
    print(f"  2. {activate_cmd}")
    print("  3. Edit .env with your API keys:")
    print("     - ETHERSCAN_API_KEY (from etherscan.io)")
    print("     - BSCSCAN_API_KEY (from bscscan.com)")
    print("  4. Run: python -m core.server (from src/ directory)")
    print("\nOr use Make commands:")
    print("  make run      - Start the MCP server")
    print("  make test     - Run tests")
    print("  make lint     - Check code style")


def main():
    """Main setup entry point."""
    print("=" * 50)
    print("MCP Blockchain Scanner - Development Setup")
    print("=" * 50)
    print(f"Platform: {platform.system()} {platform.machine()}")

    project_root = get_project_root()
    print(f"Project root: {project_root}\n")

    # Step 1: Find Python
    python_cmd = get_python_executable()

    # Step 2: Create virtual environment
    venv_path = create_venv(project_root, python_cmd)
    venv_python = get_venv_python(venv_path)

    # Step 3: Install dependencies
    install_dependencies(venv_python, project_root)

    # Step 4: Setup .env file
    setup_env_file(project_root)

    # Step 5: Configure Claude Desktop (optional)
    print("\n" + "-" * 50)
    response = input("Configure Claude Desktop automatically? [Y/n]: ").strip().lower()
    if response != "n":
        configure_claude_desktop(project_root, venv_python)

    # Print next steps
    print_next_steps(project_root, venv_path)


if __name__ == "__main__":
    main()
