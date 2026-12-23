#!/usr/bin/env python3
"""Locate agent-browser, install it if allowed, and report CLI status as JSON."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
from pathlib import Path


# Find an installed CLI even when npm's global bin directory is outside PATH.
def find_cli() -> str | None:
    # Respect a caller-supplied executable and avoid searching unrelated environments.
    override = os.environ.get("AGENT_BROWSER_BIN")
    command = shutil.which(override or "agent-browser")
    if command or override or not shutil.which("npm"):
        return command

    # npm places global binaries directly under the prefix on Windows.
    prefix = subprocess.run(["npm", "prefix", "-g"], capture_output=True, text=True, timeout=15)
    if prefix.returncode or not prefix.stdout.strip():
        return None
    directory = Path(prefix.stdout.strip())
    if os.name != "nt":
        directory /= "bin"
    return shutil.which("agent-browser", path=str(directory))


# Check the CLI without opening a browser. Only the default mode may install it.
def check_cli(status: dict, check_only: bool) -> None:
    # A broken explicit configuration should be reported without modifying the system.
    cli = find_cli()
    if not cli and os.environ.get("AGENT_BROWSER_BIN"):
        status["error"] = "AGENT_BROWSER_BIN is not executable"
        return

    # Only install the CLI. Attaching to the user's Chrome needs no browser download.
    if not cli and not check_only:
        if not shutil.which("npm"):
            status["error"] = "npm is required to install agent-browser"
            return
        install = ["npm", "install", "-g", "agent-browser"]
        status["install_command"] = install
        result = subprocess.run(install, capture_output=True, text=True, timeout=300)
        status.update(install_exit_code=result.returncode, install_stdout=result.stdout[-2000:],
                      install_stderr=result.stderr[-2000:])
        if result.returncode:
            status["error"] = result.stderr[-1000:] or "npm installation failed"
            return
        status["installed_now"] = True
        cli = find_cli()

    # Require a working executable even if npm returned success.
    if not cli:
        status["error"] = "agent-browser executable not found"
        return
    status["command"] = cli
    result = subprocess.run([cli, "--version"], capture_output=True, text=True, timeout=30)
    status.update(verification_exit_code=result.returncode, version=result.stdout.strip())
    # Reject unrelated executables that also return success for --version.
    if result.returncode:
        status["error"] = result.stderr[-1000:] or "agent-browser --version failed"
    elif not status["version"].startswith("agent-browser "):
        status["error"] = "Unexpected CLI: expected agent-browser and a version number"
    else:
        status["available"] = True


# Emit one JSON record and return zero only for a usable CLI.
def main() -> int:
    # Keep the former module flag for readers of the UI skill's status record.
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-only", action="store_true", help="Never install missing tools")
    args = parser.parse_args()
    status = {"available": False, "command": None, "installed_now": False, "version": "", "module": False}

    # Keep failures machine-readable, including timeouts and execution errors.
    try:
        check_cli(status, args.check_only)
    except (OSError, subprocess.TimeoutExpired) as exc:
        status["error"] = str(exc)
    print(json.dumps(status, ensure_ascii=False))
    return 0 if status["available"] else 1


# Allow import for testing without triggering installation.
if __name__ == "__main__":
    raise SystemExit(main())
