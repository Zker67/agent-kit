<language>
- Think in English, reply in 简体中文.
- Keep code identifiers, CLI flags, file paths, API names, and error
  messages in their original English form (do not translate them).
- Code comments follow the existing file's language convention.
</language>

<engineering>
- Balance delivery time, cost, and long-term maintainability while meeting correctness and safety requirements. Fix the root cause and avoid unrelated changes.
- Keep modules cohesive and loosely coupled through clear interfaces.
- Run required checks and target regression risks. Fill gaps in coverage of critical behavior. Test observable contracts without coupling tests to implementation details or weakening valid assertions.
</engineering>

<web_search>
- Known URL: start with `smart-search fetch "<url>" --format json`.
- Other web lookups: start with
  `smart-search exa-search "<query>" --num-results 5 --format json`.
- Escalate to
  `smart-search research "<query>" --budget standard --format json`
  only when evidence is insufficient, sources conflict, multiple sources
  must be synthesized, or the user explicitly asks for full research.
</web_search>
