# Observational Memory

A small, model-agnostic memory loop for AI assistants working on a long-running project or personal knowledge base. Plain Markdown, no dependencies, works with any agent that can read and write files (Claude Code, Codex, Cursor, Gemini CLI, Copilot, Aider, a custom agent).

Two roles:

- **Observer**: during a session, the assistant saves up to 3 short, source-tagged observations (decisions, blockers, wins, patterns, insights) to one file.
- **Reflector**: once a week, a separate pass compresses those observations into a weekly archive. It only writes a *proposal*; you review the diff and approve before anything changes.

Everything lives in one bucket: `memory/observations.md`.

## Why

Chat history disappears between sessions, and built-in memory features tend to keep everything at the same weight. This keeps a small log ranked by trust:

| Tag | Source | Lifetime |
|---|---|---|
| `[u]` | **You** said it | Never deleted |
| `[t]` | A **tool** returned it (file, API, data) | Condensed over time |
| `[c]` | The **assistant** inferred it | Compressed and dropped first |

So your own decisions survive forever, while the assistant's guesses fade out.

## How it works

```
 session ──Observer──▶ memory/observations.md (Active)
                              │
                       weekly │ Reflector (subagent / fresh session)
                              ▼
               memory/.cache/reflector-proposal-WXX.md
                              │
                    you review the diff, approve
                              ▼
               memory/observations-archive.md (Archive, by week)
```

Entry (Active):

```
- 2026-03-04 | ? | [u] Decided to drop the side project until Q3 to focus on the exam.
```

Entry (Archive):

```
### W10 (2026-03-02 → 2026-03-08)
- W10 | ? | [u] G1 | Side project paused until Q3 (exam focus).
```

Markers: `!` blocker, `?` decision, `+` win, `~` pattern, `i` insight. Generations: `G1` weekly, `G2` second pass (old `[c]`/`[t]` at `G2` become deletion candidates).

## Repository layout

```
memory/                          # copy this folder into your project
  observations.md                # Active layer (template)
  observations-archive.md        # Archive layer (template)
  system/
    rules.md                     # SSoT: format, tags, compression priorities
    observer.md                  # Observer prompt
    reflector.md                 # Reflector prompt (proposal only)
    compress.md                  # Weekly loop for the main session
adapters/
  agents-md/AGENTS.snippet.md    # for any tool that reads AGENTS.md / CLAUDE.md / GEMINI.md / rules files
  claude-code/                   # native Claude Code subagent, skill, command and Stop hook
tests/                           # tests for the Claude Code hook
```

The prompts in `memory/system/` are the product. Adapters are thin wrappers that point to them.

## Install

### Any assistant

1. Copy `memory/` into your project root.
2. Paste `adapters/agents-md/AGENTS.snippet.md` into your instruction file (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.cursor/rules/...`, `.github/copilot-instructions.md`, or a system prompt).
3. Add `memory/.cache/` to `.gitignore`.

Usage: the assistant saves observations on its own; once a week say "compress memory".

### Claude Code (native)

Do the steps above, then:

1. Copy `adapters/claude-code/.claude/` into your project (merge with an existing `.claude/`).
2. Optional reminder hook: merge `adapters/claude-code/settings.snippet.json` into `.claude/settings.json`.

You get the `observer` skill, the `reflector` subagent and the `/compress-memory` command.

The Stop hook fires a non-blocking reminder when a session has 6+ user prompts and no new observation. Config via env vars:

| Env var | Default |
|---|---|
| `OBSERVER_MIN_EXCHANGES` | `6` |
| `OBSERVER_FILE` | `memory/observations.md` |

### Other tools with subagents

Point your subagent definition at `memory/system/reflector.md` and give it read/write file access. No subagents? Run the Reflector in a fresh session with that prompt; it only writes the proposal file, so it is safe.

## Customizing

- **Several buckets** (e.g. work / health): create `memory/<topic>/observations.md` per topic and pass each pair to the Reflector.
- **Cadence, limits, tags**: edit `memory/system/rules.md`; the other prompts refer to it.

## Tests

```
python3 -m unittest discover -s tests
```

## License

MIT, see [LICENSE](LICENSE).
