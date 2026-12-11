# Memory System Rules

> Single source of truth for the Observer / Reflector loop. Model- and tool-agnostic.
> Every prompt and adapter links here instead of copying.

## Architecture

Two files, one bucket:

| File | Role |
|---|---|
| `memory/observations.md` | **Active** layer. Fresh observations appended during sessions. |
| `memory/observations-archive.md` | **Archive** layer. Compressed observations, grouped by week. |

Optional: `memory/profile.md` for permanent facts about the user (see Escalation).

Roles:
- **Observer**: the assistant in the main session. Writes new entries. Prompt: `memory/system/observer.md`.
- **Reflector**: a separate pass (subagent or fresh session). Compresses Active into Archive as a proposal. Prompt: `memory/system/reflector.md`.
- **Orchestrator**: the main session running the weekly loop and writing after approval. Prompt: `memory/system/compress.md`.

## Observer: when and how to save

**When:**
- After 5-6 meaningful exchanges in a session, OR
- Immediately when the user states a decision or changes a plan, OR
- Always at the end of a review/planning session (daily, weekly).

**Format:**

```
- YYYY-MM-DD | EMOJI | [source] one-liner
```

**Source tags** (trust level):

| Tag | Meaning | Lifetime |
|---|---|---|
| `[u]` | User stated it explicitly | Highest. Never expires, never deleted. |
| `[t]` | Tool result (data, file, API) | Medium. Condensed over time. |
| `[c]` | Assistant inferred it | Lowest. Compressed first, dropped first. |

**Type markers:**

| Marker | Meaning |
|---|---|
| `!` | Blocker |
| `?` | Decision |
| `+` | Win |
| `~` | Pattern |
| `i` | Insight |

**Limits:** max 3 observations per session. Append under `## Active` in `memory/observations.md`, newest first. One line each, a full sentence with context (a reader without the session must understand it).

**Escalation (optional):** a permanent `[u]` fact about the user (preference, constraint, identity) → also add to `memory/profile.md`.

## Reflector: compression

Run weekly (or when Active grows past ~30 entries). The Reflector writes a **proposal**; the user approves before the live files change.

**Archive format:**

```
### WXX (YYYY-MM-DD → YYYY-MM-DD)
- WXX | EMOJI | [source] G{N} | entry
```

**Generations:** `G0` = raw, `G1` = weekly compression, `G2` = monthly / second pass.

**Priority (what survives):**
1. `[u]` → never delete. `!`/`?` kept verbatim; `+`/`~`/`i` may be condensed if redundant.
2. `[t]` → condense to a one-line summary.
3. `[c]` → compress aggressively, merge related, drop first.

**Rules:**
- `[c]`/`[t]` entries at `G2` or older → deletion candidates (propose, never delete silently).
- Compression = shortening, never reinterpretation. No paraphrase that changes the meaning of a fact.
