from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
import webbrowser
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent / "OpenJarvis"
API_URL = "http://127.0.0.1:8000"
HUD_URL = f"{API_URL}/code-hud/index.html"
MODEL = "qwen2.5-coder:3b"
EDGE_PATHS = tuple(
    Path(root) / "Microsoft/Edge/Application/msedge.exe"
    for root in (
        os.environ.get("ProgramFiles(x86)"),
        os.environ.get("ProgramFiles"),
    )
    if root
)


def api_model() -> str | None:
    try:
        with urllib.request.urlopen(f"{API_URL}/v1/info", timeout=3) as response:
            info = json.load(response)
    except (OSError, ValueError, urllib.error.URLError):
        return None
    return info.get("model") if isinstance(info, dict) else None


def hud_ready() -> bool:
    try:
        with urllib.request.urlopen(HUD_URL, timeout=2) as response:
            return response.status == 200 and b"Jarvis Code HUD" in response.read()
    except (OSError, urllib.error.URLError):
        return False


def main() -> int:
    parser = argparse.ArgumentParser(description="Launch the Jarvis Code app.")
    parser.add_argument(
        "--desktop",
        action="store_true",
        help="Open the HUD in a standalone desktop window.",
    )
    args = parser.parse_args()

    jarvis = Path(sys.executable).with_name("jarvis.exe")
    if not jarvis.is_file():
        print(f"Jarvis CLI was not found: {jarvis}", file=sys.stderr)
        return 1
    env = os.environ.copy()

    if api_model() is None:
        start = subprocess.run(
            [
                str(jarvis),
                "start",
                "--port",
                "8000",
                "--model",
                MODEL,
                "--agent",
                "orchestrator",
            ],
            cwd=PROJECT_DIR,
            env=env,
            check=False,
        )
        if start.returncode != 0:
            print("Waiting for an existing Jarvis API to finish starting.")
        deadline = time.monotonic() + 120
        while time.monotonic() < deadline:
            if api_model() is not None:
                break
            time.sleep(0.5)
        else:
            print(f"The OpenJarvis API did not become ready at {API_URL}.", file=sys.stderr)
            return 1

    active_model = api_model()
    if active_model != MODEL:
        print(
            f"The running OpenJarvis API uses {active_model!r}, not {MODEL!r}. "
            "Close the existing Jarvis server and restart this launcher.",
            file=sys.stderr,
        )
        return 1
    if not hud_ready():
        print(f"The custom HUD is not available at {HUD_URL}.", file=sys.stderr)
        return 1
    if args.desktop:
        edge = next((path for path in EDGE_PATHS if path.is_file()), None)
        if edge is None:
            print("Microsoft Edge was not found for desktop app mode.", file=sys.stderr)
            return 1
        subprocess.Popen([str(edge), f"--app={HUD_URL}"])
        print("Jarvis Code opened in a standalone desktop window.")
        return 0
    webbrowser.open_new(HUD_URL)
    print(f"Jarvis Code HUD is running at {HUD_URL}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
