#!/usr/bin/env python3
"""mt5cli/install.py — pip-style installer for MetaTrader 5 under Wine.

Downloads the official MetaTrader 5 web installer straight from MetaQuotes CDN
and installs it into a dedicated Wine prefix. No binaries are committed to git;
the .exe is fetched at install time from the official server:

    https://download.mql5.com/cdn/web/metaquotes.software.corp/mt5/mt5setup.exe

Usage:
    python3 install.py [--prefix <wine-prefix>] [--installer <path-to-exe>]

The --installer flag lets you supply a local installer instead of downloading.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

# Official MetaQuotes CDN URL for the MT5 web installer (release build).
OFFICIAL_URL = (
    "https://download.mql5.com/cdn/web/metaquotes.software.corp/mt5/mt5setup.exe"
)

DEFAULT_PREFIX = os.path.expanduser("~/.wine-mt5")
DOWNLOADS_DIR = Path(__file__).resolve().parent / "downloads"
DOWNLOAD_FILENAME = "mt5setup.exe"
TERMINAL_REL_PATH = Path("Program Files") / "MetaTrader 5" / "terminal.exe"


def log(msg: str) -> None:
    print(f"[mt5cli] {msg}", flush=True)


def find_wine() -> str | None:
    for candidate in ("wine64", "wine"):
        path = shutil.which(candidate)
        if path:
            return path
    return None


def ensure_wine() -> str:
    wine = find_wine()
    if wine is None:
        raise SystemExit(
            "Wine not found on PATH. Install with:\n"
            "  sudo dpkg --add-architecture i386\n"
            "  sudo mkdir -p /etc/apt/keyrings\n"
            "  wget -O /etc/apt/keyrings/winehq.key https://dl.winehq.org/wine-builds/winehq.key\n"
            "  sudo apt-key add /etc/apt/keyrings/winehq.key\n"
            "  sudo add-apt-repository 'deb https://dl.winehq.org/wine-builds/ubuntu/ jammy main'\n"
            "  sudo apt update && sudo apt install --install-recommends winehq-stable\n"
        )
    return wine


def download_installer(dest: Path, url: str) -> None:
    """Stream-download the installer with progress."""
    log(f"Downloading MT5 installer from official server: {url}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req) as resp, open(dest, "wb") as out:
        total = resp.headers.get("Content-Length")
        read = 0
        while True:
            chunk = resp.read(1024 * 1024)
            if not chunk:
                break
            out.write(chunk)
            read += len(chunk)
            if total:
                pct = read * 100 // int(total)
                print(f"\r  {pct}% ({read // 1024 // 1024} MB)", end="", flush=True)
    print()
    log(f"Installer saved to {dest} ({dest.stat().st_size // 1024 // 1024} MB)")


def install(wine: str, installer: Path, prefix: str) -> None:
    """Run the MT5 installer under Wine."""
    os.environ["WINEPREFIX"] = prefix
    os.environ["WINEDEBUG"] = "-all"

    # Initialize prefix (silent) so the installer has a clean bottle.
    log(f"Initializing Wine prefix at {prefix}")
    subprocess.run([wine, "boot"], check=False, capture_output=True)

    log("Launching MT5 installer under Wine (this may take a while)...")
    # MT5 setup accepts /silent for unattended install when available.
    result = subprocess.run([wine, str(installer), "/silent"])
    if result.returncode != 0:
        log("Installer exited with code %d — you may need to run it manually." % result.returncode)
        log(f"Try: wine {installer} (WINEPREFIX={prefix})")


def locate_terminal(prefix: str) -> Path | None:
    """Find terminal.exe / terminal64.exe under Program Files (MT5 installs 64-bit as terminal64.exe)."""
    base = Path(prefix) / "drive_c" / "Program Files"
    for exe_name in ("terminal.exe", "terminal64.exe"):
        p = base / "MetaTrader 5" / exe_name
        if p.exists():
            return p
    # Fallback: search for any terminal*.exe under Program Files
    try:
        for p in base.glob("MetaTrader*/terminal*.exe"):
            return p
    except Exception:
        pass
    return None


def main() -> None:
    parser = argparse.ArgumentParser(description="Install MetaTrader 5 under Wine")
    parser.add_argument("--prefix", default=DEFAULT_PREFIX, help="Wine prefix path")
    parser.add_argument("--installer", default=None, help="Local path to mt5setup.exe")
    args = parser.parse_args()

    prefix = Path(args.prefix).resolve()
    downloads_dir = Path(__file__).resolve().parent / "downloads"
    downloads_dir.mkdir(parents=True, exist_ok=True)

    wine = ensure_wine()
    log(f"Using Wine: {wine}")

    installer_path = Path(args.installer) if args.installer else None
    if installer_path is None:
        installer_path = downloads_dir / DOWNLOAD_FILENAME
        download_installer(installer_path, OFFICIAL_URL)

    install(wine, installer_path, str(prefix))

    terminal = locate_terminal(str(prefix))
    if terminal:
        log(f"MT5 terminal found: {terminal}")
        log("Next: copy Runners/src/mql5/SidecarExecutor.mq5 into the terminal's MQL5/Experts/ folder.")
    else:
        log("Could not auto-locate terminal.exe. Look under $WINEPREFIX/drive_c/Program Files/MetaTrader 5/")


if __name__ == "__main__":
    main()
