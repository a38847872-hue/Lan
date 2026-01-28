#!/usr/bin/env python3
"""Lightweight global hotkey launcher."""
from __future__ import annotations

import argparse
import json
import os
import shlex
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Callable, Dict

from pynput import keyboard


CommandSpec = Dict[str, Any]


def _load_config(path: Path) -> Dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(f"Config not found: {path}.")
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def _ensure_config(path: Path) -> None:
    if path.exists():
        return

    example_path = path.with_name("config.json.example")
    if example_path.exists():
        shutil.copyfile(example_path, path)
        print(
            f"Created {path} from {example_path}. Edit it to set your hotkeys, then rerun."
        )
    else:
        raise FileNotFoundError(
            f"Config not found: {path}. Create it based on config.json.example."
        )


def _launch_command(command: Any, *, cwd: str | None, shell: bool | None) -> None:
    if isinstance(command, list):
        cmd = command
        use_shell = False if shell is None else shell
    elif isinstance(command, str):
        cmd = command
        use_shell = True if shell is None else shell
        if not use_shell:
            cmd = shlex.split(command)
    else:
        raise ValueError("Command must be a string or list of arguments.")

    subprocess.Popen(cmd, cwd=cwd, shell=use_shell)  # noqa: S603


def _build_action(spec: Any) -> Callable[[], None]:
    if isinstance(spec, dict):
        command = spec.get("command")
        if command is None:
            raise ValueError("Each hotkey entry must include a 'command'.")
        cwd = spec.get("cwd")
        shell = spec.get("shell")
    else:
        command = spec
        cwd = None
        shell = None

    def _action() -> None:
        _launch_command(command, cwd=cwd, shell=shell)

    return _action


def _parse_hotkeys(config: Dict[str, Any]) -> Dict[str, Callable[[], None]]:
    hotkeys = config.get("hotkeys")
    if not isinstance(hotkeys, dict) or not hotkeys:
        raise ValueError("Config must contain a non-empty 'hotkeys' dictionary.")

    return {combo: _build_action(spec) for combo, spec in hotkeys.items()}


def main() -> int:
    parser = argparse.ArgumentParser(description="Lightweight global hotkey launcher")
    parser.add_argument(
        "--config",
        default="config.json",
        help="Path to config JSON (default: config.json)",
    )
    args = parser.parse_args()

    config_path = Path(args.config)
    _ensure_config(config_path)
    config = _load_config(config_path)
    actions = _parse_hotkeys(config)

    print("Hotkey launcher running. Press Ctrl+C to exit.")
    for combo in actions:
        print(f"Registered: {combo}")

    with keyboard.GlobalHotKeys(actions) as listener:
        try:
            listener.join()
        except KeyboardInterrupt:
            print("Exiting.")

    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # noqa: BLE001
        print(f"Error: {exc}")
        if os.name == "nt":
            input("Press Enter to exit...")
        sys.exit(1)
