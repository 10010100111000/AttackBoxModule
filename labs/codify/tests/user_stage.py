#!/usr/bin/env python3
"""Run the verified Web-to-User half of attack_chain.py as a separate CI stage."""
from __future__ import annotations

import builtins
import runpy
from pathlib import Path

original_print = builtins.print
user_flag_marker = "PASS: SSH joshua returned the exact User Flag."


def stop_after_user_flag(*args, **kwargs):
    original_print(*args, **kwargs)
    if args and str(args[0]) == user_flag_marker:
        raise SystemExit(0)


if __name__ == "__main__":
    builtins.print = stop_after_user_flag
    try:
        runpy.run_path(str(Path(__file__).with_name("attack_chain.py")), run_name="__main__")
    finally:
        builtins.print = original_print
