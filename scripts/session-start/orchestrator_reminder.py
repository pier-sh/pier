#!/usr/bin/env python3
"""SessionStart: one fixed orchestrator reminder."""
from __future__ import annotations

import json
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
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "SessionStart",
        "additionalContext": REMINDER,
    }}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
