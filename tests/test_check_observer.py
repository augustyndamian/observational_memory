"""Tests for the Claude Code Stop hook. Run: python3 -m unittest discover -s tests"""
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parents[1] / "adapters" / "claude-code" / ".claude" / "hooks" / "check_observer.py"


def iso_minutes_ago(minutes: int) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - minutes * 60))


def write_transcript(path: Path, prompts: int, start_iso: str) -> None:
    lines = [{"type": "summary", "timestamp": start_iso}]
    for i in range(prompts):
        lines.append({"type": "user", "timestamp": start_iso, "message": {"content": f"q{i}"}})
        lines.append({"type": "user", "message": {"content": [{"type": "tool_result", "content": "x"}]}})
        lines.append({"type": "assistant", "message": {"content": [{"type": "text", "text": "a"}]}})
    path.write_text("\n".join(json.dumps(x) for x in lines), encoding="utf-8")


class HookTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "memory").mkdir()
        self.obs = self.root / "memory" / "observations.md"
        self.obs.write_text("## Active\n")
        self.transcript = self.root / "t.jsonl"

    def tearDown(self):
        self.tmp.cleanup()

    def run_hook(self, stdin: str) -> subprocess.CompletedProcess:
        env = {**os.environ, "CLAUDE_PROJECT_DIR": str(self.root)}
        return subprocess.run([sys.executable, str(HOOK)], input=stdin, capture_output=True, text=True, env=env)

    def make_obs_old(self):
        old = time.time() - 3600
        os.utime(self.obs, (old, old))

    def test_warns_when_long_session_and_no_observation(self):
        self.make_obs_old()
        write_transcript(self.transcript, 6, iso_minutes_ago(10))
        res = self.run_hook(json.dumps({"transcript_path": str(self.transcript)}))
        self.assertEqual(res.returncode, 0)
        self.assertIn("Observer skipped: 6 exchanges", json.loads(res.stdout)["systemMessage"])

    def test_silent_when_short_session(self):
        self.make_obs_old()
        write_transcript(self.transcript, 5, iso_minutes_ago(10))
        res = self.run_hook(json.dumps({"transcript_path": str(self.transcript)}))
        self.assertEqual((res.returncode, res.stdout.strip()), (0, ""))

    def test_silent_when_observation_saved_this_session(self):
        write_transcript(self.transcript, 8, iso_minutes_ago(10))
        res = self.run_hook(json.dumps({"transcript_path": str(self.transcript)}))
        self.assertEqual((res.returncode, res.stdout.strip()), (0, ""))

    def test_silent_on_bad_input(self):
        res = self.run_hook("not json")
        self.assertEqual((res.returncode, res.stdout), (0, ""))


if __name__ == "__main__":
    unittest.main()
