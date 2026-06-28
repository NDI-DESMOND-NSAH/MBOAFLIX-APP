---
name: Python venv for turtle app
description: The correct Python interpreter and LD_LIBRARY_PATH required to run the Cameroon app
---
Run command must be:
  LD_LIBRARY_PATH=/nix/store/bmi5znnqk4kg2grkrhk6py0irc8phf6l-gcc-14.2.1.20250322-lib/lib:$LD_LIBRARY_PATH /home/runner/workspace/.venv312/bin/python main.py

**Why:** Replit's system Python 3.11 lacks _tkinter. Only .venv312 (Python 3.12 created manually with python3Full) has it. numpy/matplotlib C extensions need the gcc lib path or they crash on import.

**How to apply:** Always use this run command in the "Run main.py" workflow. Never use python3 or python from PATH.
