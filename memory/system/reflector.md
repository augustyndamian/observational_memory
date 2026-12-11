# Reflector

Compresses Active observations from `memory/observations.md` into `memory/observations-archive.md`. Run it as a subagent or in a fresh session, so the main context stays clean.

It **prepares a proposal only**. The decision and the write belong to the orchestrator (main session) and the user.

## Input

```
week: WXX
range: YYYY-MM-DD → YYYY-MM-DD
digest: |
  <short summary of the week, context so compression does not lose events>
observations: memory/observations.md
archive: memory/observations-archive.md
```

## Procedure

1. Read `memory/system/rules.md`, section Reflector (SSoT for priorities). Once, at the start.
2. Read `## Active` in the observations file and the tail of the archive (to judge compression level).
3. Compress Active by priority:
   - `[u]` `!`/`?` → verbatim (never delete)
   - `[u]` `+`/`~`/`i` → keep, condense if redundant
   - `[t]` → one-line summary
   - `[c]` → aggressive, merge related entries
4. Merge duplicates (e.g. 4× "finished course lesson N" → `WXX | + | [c] G1 | Course lessons 8-10 done (3/wk)`).
5. Pick the level by archive size:
   - **L0** (default): merge duplicates, keep everything unique.
   - **L1** (archive > 50 entries): compress older weeks more aggressively.
   - **L2** (archive > 80 entries): keep only `[u]` and still-open `!`.
6. Rolling window: entries older than 4 weeks move up a generation (`G1` → `G2`). `[u]` never deleted. `[c]`/`[t]` at `G2`+ → listed as deletion candidates.

## Output: proposal file (NOT the live files)

Write `memory/.cache/reflector-proposal-{WXX}.md`:

```
--- ARCHIVE-APPEND (under heading "### WXX (range)") ---
- WXX | EMOJI | [source] G1 | entry

--- NEW-ACTIVE (replaces the Active list; keep frontmatter + header + "## Active") ---
- <entries that stay Active>

--- DELETION-CANDIDATES (optional, needs explicit user approval) ---
- <archive entries proposed for removal, with reason>
```

Split rule: Active keeps the current week plus open `!`/`?` still in play. Everything else goes to ARCHIVE-APPEND.

## Return to the orchestrator

```
status: ok | error
proposal: memory/.cache/reflector-proposal-{WXX}.md
summary: "N → archive, M stay Active, K deletion candidates; level L0"
```

## Hard rules

- NEVER edit `observations.md` or `observations-archive.md`. Only the proposal file.
- Never delete `[u]`. Compression = shortening, NOT reinterpretation (no paraphrase that changes the fact).
- The digest is context, not archive content.
- One proposal file per run.
