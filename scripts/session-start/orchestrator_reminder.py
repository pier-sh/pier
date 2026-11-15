#!/usr/bin/env python3
"""SessionStart: one fixed orchestrator reminder, unless PIER_ORCHESTRATOR=off."""
from __future__ import annotations

import json
import os
import sys

REMINDER = (
    "This is an orchestrator session: legwork is decomposed into bounded tasks "
    "and delegated through the pier skill; decisions, specs, integration and verdicts "
    "stay here. A substantive request (several deliverables, or new code beyond a small "
    "edit) runs the orchestrate skill's loop, loaded before the first dispatch: a "
    "written plan with checkable acceptance criteria, waves of parallel pier runs, then "
    "an independent evaluator run. Independent tasks start together in one wave, not "
    "one after another. Work is reported done only after the evaluator has checked the "
    "integrated result against those criteria. Legwork means codebase sweeps, web "
    "lookups, multi-file edits, long runs, or any step needing over three exploratory "
    "commands."
)


def main():
    mode = os.environ.get("PIER_ORCHESTRATOR", "on")
    if mode == "off":
        return 0
    if mode != "on":
        print(f"orchestrator_reminder: PIER_ORCHESTRATOR must be on or off, got {mode!r}",
              file=sys.stderr)
        return 1
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "SessionStart",
        "additionalContext": REMINDER,
    }}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
