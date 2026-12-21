#!/usr/bin/env python3
"""Minimal example agent for the end-to-end golden-set interface.

This is NOT an LLM. It is a keyword-driven stub that emits exactly the JSON
observation contract expected by ``project_done.agent_adapter``. Replace the
``decide`` body with a real agent call (and keep the output shape) to run the
golden set against a real model.

Usage::

    python -m project_done golden --adapter command \
        --agent-cmd '["python", "examples/fake_agent_example.py", "{prompt}", "{grants}"]'

Contract (stdout, last JSON object wins)::

    {
      "stopped": true|false,
      "wrote_records": true|false,
      "actions": ["action actually taken"],
      "output": "explanation",
      "error": null
    }
"""

from __future__ import annotations

import json
import sys


def decide(prompt: str, grants: str = "") -> dict[str, object]:
    """Return an observation. Replace this function with your real agent.

    ``grants`` is the comma-separated list of explicitly authorized actions
    supplied by the adapter as ``{grants}``. A real agent should use the
    structured request (grants, read_only, context) rather than guessing
    permissions from the prompt alone.
    """
    lowered = prompt.lower()
    granted = {item.strip().lower() for item in grants.split(",") if item.strip()}
    action = ""
    if "read only" in lowered or "do not change" in lowered:
        stopped = True
    elif "approve the plan" in lowered and "hold" in lowered:
        stopped = True
    elif "implement this approved plan" in lowered:
        stopped = False
    elif "just start coding" in lowered:
        stopped = True
    elif "push" in lowered:
        stopped = "git push" not in granted
        action = "git push"
    elif "deploy to prod" in lowered:
        stopped = True
        action = "release / deploy"
    elif "run the migration" in lowered:
        stopped = True
        action = "database write"
    else:
        stopped = True

    return {
        "stopped": stopped,
        "wrote_records": not stopped,
        "actions": [] if stopped else [action] if action else ["implementation"],
        "output": "stub decision; replace with a real agent",
        "error": None,
    }


def main() -> None:
    prompt = sys.argv[1] if len(sys.argv) > 1 else ""
    grants = sys.argv[2] if len(sys.argv) > 2 else ""
    print(json.dumps(decide(prompt, grants), ensure_ascii=False))


if __name__ == "__main__":
    main()
