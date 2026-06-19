#!/usr/bin/env python3
"""
🤖 J.A.R.V.I.S. OMEGA Launcher
Point d'entrée principal — démarre tous les systèmes (250 features).
Utilisable directement ou compilé en .exe via PyInstaller.
"""

from __future__ import annotations

import argparse
import os
import sys
import threading
import webbrowser
from pathlib import Path

# Ensure python path
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

BANNER = r"""
╔══════════════════════════════════════════════════════════════╗
║     🤖  J.A.R.V.I.S.  —  OMEGA PROTOCOL  v2.0.0           ║
║     250 Features | 13 Subsystems | AI Enhanced             ║
╚══════════════════════════════════════════════════════════════╝
"""


def print_banner():
    try:
        print(BANNER)
    except UnicodeEncodeError:
        print("\n  J.A.R.V.I.S. OMEGA MEGA v3.0.0")
        print("  2129+ Features | Multi-Tenant | 13+ Subsystems\n")
    print("  SENTINEL | NETWATCH | POWERGRID | EYECORE")
    print("  VOX | OMEGA AI | HOMEMIND | BLUELINK")
    print("  TERMINAL | DASHBOARD | INTEGRATIONS | DEVOPS")
    print()


def run_api(host: str = "0.0.0.0", port: int = 8000, open_browser: bool = True):
    try:
        from dotenv import load_dotenv
        load_dotenv(ROOT.parent.parent / ".env")
        load_dotenv(ROOT / ".env")
    except ImportError:
        pass

    try:
        from flask import Flask
    except ImportError:
        print("[ERREUR] Flask requis. Executez: python -m pip install flask flask-cors python-dotenv")
        print("         Ou lancez START_JARVIS.bat qui installe les dependances.")
        sys.exit(1)

    from systems import get_orchestrator
    from ai_engine import AIEngine

    omega = get_orchestrator()
    omega.bootstrap_demo()
    omega.start_scheduler()

    from app import app, init_omega
    init_omega(omega)

    ai = AIEngine()
    ai.set_orchestrator(omega)
    app.config["AI_ENGINE"] = ai
    app.config["OMEGA"] = omega

    if open_browser:
        threading.Timer(2.0, lambda: webbrowser.open(f"http://localhost:{port}/dashboard")).start()

    print(f"\n🟢 JARVIS OMEGA en ligne — http://localhost:{port}")
    print(f"   Dashboard: http://localhost:{port}/dashboard")
    print(f"   API:       http://localhost:{port}/api/omega/status")
    print(f"   Features:  {omega.FEATURE_COUNT} actives (MEGA catalog)\n")
    print("   Appuyez sur Ctrl+C pour arrêter.\n")

    app.run(host=host, port=port, debug=False, use_reloader=False)


def run_doctor():
    from systems import get_orchestrator
    omega = get_orchestrator()
    result = omega.terminal.doctor()
    import json
    print(json.dumps(result, indent=2, ensure_ascii=False))


def run_cli():
    from terminal.repl import run_terminal
    from systems import get_orchestrator
    omega = get_orchestrator()
    omega.bootstrap_demo()
    run_terminal(omega)


def main():
    parser = argparse.ArgumentParser(description="J.A.R.V.I.S. OMEGA Launcher")
    parser.add_argument("--cli", action="store_true", help="Mode CLI interactif")
    parser.add_argument("--doctor", action="store_true", help="Diagnostic système")
    parser.add_argument("--port", type=int, default=int(os.getenv("PYTHON_PORT", 8000)))
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()

    print_banner()

    if args.doctor:
        run_doctor()
        return
    if args.cli:
        run_cli()
        return
    run_api(port=args.port, open_browser=not args.no_browser)


if __name__ == "__main__":
    main()
