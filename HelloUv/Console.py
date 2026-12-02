# @author: YuZhangWang
# @date: 2026-11-10 04:37:12
# @link: https://yuzhang.wang/

from __future__ import annotations

import sys

from rich.console import Console
import contextlib


def MakeConsole() -> Console:
    """Create a UTF-8-friendly Rich console for Windows terminals and IDEs."""
    for Stream in (sys.stdout, sys.stderr):
        Reconfigure = getattr(Stream, "reconfigure", None)
        if callable(Reconfigure):
            with contextlib.suppress(OSError, ValueError):
                Reconfigure(encoding="utf-8", errors="replace")

    return Console(legacy_windows=False)
