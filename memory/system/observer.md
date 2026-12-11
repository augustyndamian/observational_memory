# Observer

Save a session observation (decision, blocker, win, pattern, insight) to `memory/observations.md`.

Rules SSoT: `memory/system/rules.md` (read it if not already in context).

**Format:** `- YYYY-MM-DD | EMOJI | [source] one-liner`
**Source:** `[u]` user stated (highest, never expires) | `[t]` tool result (medium) | `[c]` assistant inferred (low)
**Emoji:** `!` blocker | `?` decision | `+` win | `~` pattern | `i` insight
**Where:** append under `## Active` in `memory/observations.md` (newest first). Single bucket, no topic routing.
**Max:** 3 per session. Pick the ones that would change a future decision.

## When

- After 5-6 meaningful exchanges.
- Immediately when the user states a decision or changes a plan.
- At the end of any review or planning session.

## Procedure

1. Pick up to 3 candidates from the session. Skip trivia and anything already recorded.
2. Tag honestly: use `[u]` only when the user actually said it. Your own conclusions are `[c]`.
3. Write each as one full sentence with enough context to be understood months later, without the conversation.
4. Append under `## Active`. Never rewrite or delete existing entries (that is the Reflector's job).
5. Optional: a permanent `[u]` fact about the user → also add to `memory/profile.md`.

## Examples

```
- 2026-03-04 | ? | [u] Decided to drop the side project until Q3 to focus on the certification exam.
- 2026-03-04 | ~ | [c] Third week in a row the Friday deep-work block was lost to ad-hoc meetings.
- 2026-03-05 | ! | [t] Build pipeline fails on Node 22; blocked until the lockfile is regenerated.
```
