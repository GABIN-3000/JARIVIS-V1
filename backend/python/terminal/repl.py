"""REPL interactif JARVIS Terminal avec historique et autocomplétion."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Optional

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from terminal.config import ASCII_LOGO, TerminalState
from terminal.engine import JarvisTerminalEngine

try:
    import readline
    HAS_READLINE = True
except ImportError:
    HAS_READLINE = False


class JarvisREPL:
    def __init__(self, omega):
        self.engine = JarvisTerminalEngine(omega)
        self.omega = omega
        self._hist_idx = 0

    def _tenant_slug(self) -> str:
        tid = self.omega.get_current_tenant_id()
        if tid:
            t = self.omega.tenants.get_tenant(tid)
            return t.get("slug", "maison") if t else "maison"
        return "maison-principale"

    def _prompt(self) -> str:
        return self.engine.state.get_prompt(self._tenant_slug())

    def _setup_readline(self) -> None:
        if not HAS_READLINE:
            return
        try:
            readline.parse_and_bind("tab: complete")
            readline.set_history_length(500)
            for h in self.engine.state.history[-100:]:
                readline.add_history(h)

            def complete(text, state_idx):
                line = readline.get_line_buffer()
                matches = self.engine.autocomplete(line)
                if state_idx < len(matches):
                    return matches[state_idx]
                return None

            readline.set_completer(complete)
        except Exception:
            pass

    def run(self) -> None:
        state = self.engine.state
        c = state.theme_colors()
        try:
            print(f"{c['accent']}{ASCII_LOGO}{c['reset']}")
        except UnicodeEncodeError:
            print("\n  JARVIS OMEGA TERMINAL v3.0\n")
        if state.maintenance_mode:
            print(f"{c['warn']}*** MODE MAINTENANCE ***{c['reset']}")
        print(self.engine.cmd_help([]))
        self._setup_readline()

        while True:
            try:
                line = input(self._prompt()).strip()
            except (EOFError, KeyboardInterrupt):
                print("\nAu revoir, monsieur.")
                break

            if not line:
                continue

            # Ctrl+R simulation: search history
            if line.startswith("\x12") or line == "history-search":
                continue

            try:
                result = self.engine.execute(line)
                if result:
                    print(result)
                if HAS_READLINE:
                    readline.add_history(line)
            except SystemExit:
                state.save()
                break
            except Exception as e:
                print(f"{c['error']}Erreur: {e}{c['reset']}")

        state.save()


def run_terminal(omega=None):
    if omega is None:
        from systems import get_orchestrator
        omega = get_orchestrator()
        omega.bootstrap_demo()
    repl = JarvisREPL(omega)
    repl.run()


if __name__ == "__main__":
    run_terminal()
