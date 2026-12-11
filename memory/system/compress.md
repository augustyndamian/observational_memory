# Compress Memory (weekly loop)

Run by the main session (orchestrator) once a week.

1. Determine `week` (ISO week, `WXX`) and `range` (Monday → Sunday of the week being closed).
2. Write a 3-5 line `digest` of the week from the conversation and recent observations.
3. Run the Reflector (`memory/system/reflector.md`) once, as a subagent if your tool supports it, otherwise in a fresh session, with:
   ```
   week: <WXX>
   range: <YYYY-MM-DD → YYYY-MM-DD>
   digest: |
     <digest>
   observations: memory/observations.md
   archive: memory/observations-archive.md
   ```
4. Read the proposal file. Show the user a diff: what moves to the archive, what stays Active, any deletion candidates.
5. Only after the user approves:
   - insert ARCHIVE-APPEND under `### WXX (range)` at the top of the archive (below its header), newest week first;
   - replace the `## Active` list with NEW-ACTIVE (keep frontmatter and header);
   - apply deletion candidates only if the user approved them explicitly;
   - set `last-cleared` (observations) and `last-compressed` (archive) in frontmatter to today.
6. Then run the Observer (`memory/system/observer.md`) for this session (max 3).
