# Lan

A lightweight global hotkey launcher that runs your apps with keyboard shortcuts.

## Quick start

1. Install Python 3.10+.
2. Install dependencies:

```bash
python -m pip install -r requirements.txt
```

3. Copy the sample config and edit it (or let the app auto-create it on first run):

```bash
cp config.json.example config.json
```

4. Run the launcher:

```bash
python launcher.py
```

Press the hotkeys you configured to launch apps.

## Config format

`config.json` must contain a `hotkeys` map. Each key is a hotkey combo supported by `pynput`, and each value is either:

- A string command (runs in a shell by default), or
- An object with `command`, optional `cwd`, and optional `shell`.

Example (Windows):

```json
{
  "hotkeys": {
    "<ctrl>+<alt>+n": {"command": "C:/Windows/System32/notepad.exe"},
    "<ctrl>+<alt>+c": {"command": "calc"}
  }
}
```

Example (macOS):

```json
{
  "hotkeys": {
    "<ctrl>+<alt>+s": {"command": "open -a Safari"}
  }
}
```

Example (Linux):

```json
{
  "hotkeys": {
    "<ctrl>+<alt>+t": {"command": "gnome-terminal"}
  }
}
```

## Tips

- If a command includes spaces and you don’t want a shell, set `"shell": false` and provide a list of arguments instead.
- Run the launcher on login using your OS startup apps if you want it always available.
