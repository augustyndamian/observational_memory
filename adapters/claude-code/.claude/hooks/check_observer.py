#!/usr/bin/env python3
"""
Claude Code Stop hook: reminds to save an observation when a longer session has none.

Logic:
  1. Read the Stop event from stdin (Claude Code passes `transcript_path`).
  2. Count real user prompts in the transcript (tool results excluded) and
     take the session start time from the first timestamped entry.
  3. If prompts >= MIN_EXCHANGES and memory/observations.md was not modified
     since the session started -> emit a non-blocking reminder.
  4. Always exit 0. Never block, never trigger a second model round-trip.

Config (env vars, optional):
  OBSERVER_MIN_EXCHANGES   default 6
  OBSERVER_FILE            default memory/observations.md (relative to project)
"""
import json
import os
import sys
from datetime import datetime
from pathlib import Path

PROJECT_DIR = Path(os.environ.get("CLAUDE_PROJECT_DIR", Path(__file__).resolve().parents[2]))
OBS_FILE = PROJECT_DIR / os.environ.get("OBSERVER_FILE", "memory/observations.md")
MIN_EXCHANGES = int(os.environ.get("OBSERVER_MIN_EXCHANGES", "6"))


def is_user_prompt(entry: dict) -> bool:
    if entry.get("type") != "user" or entry.get("isMeta"):
        return False
    content = (entry.get("message") or {}).get("content")
    if isinstance(content, str):
        return bool(content.strip())
    if isinstance(content, list):
        return any(isinstance(b, dict) and b.get("type") == "text" for b in content)
    return False


def parse_ts(value: str) -> float | None:
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp()
    except (AttributeError, ValueError):
        return None


def scan_transcript(path: Path) -> tuple[int, float | None]:
    """Returns (user_prompt_count, session_start_epoch)."""
    prompts, start = 0, None
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            try:
                entry = json.loads(line)
            except json.JSONDecodeError:
                continue
            if start is None and entry.get("timestamp"):
                start = parse_ts(entry["timestamp"])
            if is_user_prompt(entry):
                prompts += 1
    return prompts, start


def needs_reminder(prompts: int, start: float | None, obs_file: Path) -> bool:
    if prompts < MIN_EXCHANGES or start is None:
        return False
    try:
        return obs_file.stat().st_mtime < start
    except OSError:
        return True  # file missing -> nothing saved yet


def main() -> None:
    event = json.load(sys.stdin)
    if event.get("stop_hook_active"):
        return
    transcript = Path(event.get("transcript_path") or "")
    if not transcript.is_file():
        return
    prompts, start = scan_transcript(transcript)
    if needs_reminder(prompts, start, OBS_FILE):
        print(json.dumps({
            "systemMessage": (
                f"Observer skipped: {prompts} exchanges and no new entry in "
                f"{OBS_FILE.relative_to(PROJECT_DIR)}. Consider running the observer skill."
            )
        }))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
