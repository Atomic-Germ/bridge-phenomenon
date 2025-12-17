# Instar — Bridge Ritual

A short, contemplative ritual to make intentional architectural change: pause, shed what no longer serves, and renew with purpose.

## Intro

The Instar ritual helps teams integrate a named stage of architectural maturity into code, docs, logs, and releases. Keep rituals short, human-led, and test-backed: their value is the pause and intention.

## Ritual — Three Steps

1. Ground — Observe & Intend
   - Pause and gather evidence: run a lightweight audit and list candidate modules, patterns, or configs to shed in `instar/AUDIT.md`.
   - Label issues with `instar` and open a small audit branch (e.g., `instar/v2-audit`).
   - Example:
     ```sh
     git checkout -b instar/v2-audit
     echo "Instar candidates" > instar/AUDIT.md
     git add instar/AUDIT.md
     git commit -m "[Instar-v2] Audit candidates"
     ```

2. Molt — Refactor & Test
   - Implement focused, test-backed changes on branches `instar/v{N}/{topic}`. Keep commits small and purposeful.
   - Use commit prefixes like `[Instar-v{N}]` and include short, intent-driven messages.
   - Example commit message: `[Instar-v2] Replace monolith config with modular loader`

3. Renew — Merge, Tag, Announce
   - Run tests and CI, merge the Instar branch into `main`, tag it `instar/v{N}`, and append a log entry marking the transformation.
   - Example release snippet (dry-run first):
     ```sh
     git checkout main
     git pull
     git merge --no-ff instar/v2 -m "Merge instar/v2 — molting complete"
     pytest
     git tag -a instar/v2 -m "Instar v2: modular refactor"
     git push origin main --follow-tags
     echo "INFO [Instar-v2]: Molted into modular architecture" >> RITUAL.log
     ```

## Mantra

**Mantra:** Instar — shed, refactor, renew.

## Cicada-style Saying

_In the hush between commits, the pattern reappears._

## Naming & Tagging Conventions

- Branches: `instar/v{N}` or `instar/v{N}/{topic}`
- Git tag: `instar/v{N}`
- Commit prefix: `[Instar-v{N}]`
- Log prefix: `INFO [Instar-v{N}]: <message>`
- Docs headings: `## The {N}th Instar: <short description>`

## Release Checklist (example)

- [ ] Audit complete (`instar/AUDIT.md` created)
- [ ] `instar/v{N}` branch created
- [ ] Tests passing
- [ ] PR merged
- [ ] Tag `instar/v{N}` created and pushed
- [ ] README updated with mantra
- [ ] Log entry appended to `RITUAL.log`

## Release snippet (safe, review before running)

See `scripts/instar_release.sh` for a dry-run template and confirmation prompts.

## Notes

- Document the meaning of `Instar` in README to avoid confusion — prefer small, reversible changes over large one-off rewrites.

## Model-led mode

This ritual supports model-led, autonomous workflows: an agent may call the `bridge_run` or `bridge_manifest` tools and proceed through the ritual without further user input. When doing so, the recommended order of actions is:

1. Gather symbolic cues via `cicada_insights(topic)`.
2. Produce a compact manifest via `bridge_manifest(intent, depth)`.
3. Optionally persist the manifest with `bridge_run(..., persist=True)`; the release snippet in the manifest is a dry-run template and should be reviewed before execution.
4. Optionally save a short summary to memory with `save_summary=True` (and a memory user id), so future agents can recall the ritual's context.

Agents should prefer `consult_ollama` for creative, metaphoric text generation, and constrain the model prompt to request structured outputs (JSON or short lines) to improve accuracy.
