---
name: Good first issue
about: Propose a small, well-scoped starter task
title: "[good first issue] "
labels: good first issue
assignees: ""
---

## Task

Describe the small, self-contained change. It should be doable without a full
planner rewrite.

## Files likely involved

- [ ] `src/trainer/` module plus rebuilt, gitignored `dist/trainer.js`
- [ ] `tests/trainer/fixtures/sim_modes.html` or a suite assertion
- [ ] `docs/trainer/guide.md`
- [ ] `docs/architecture.md` / `docs/trainer/modules.md`
- [ ] `docs/trainer/testing.md` / `docs/performance.md`
- [ ] `src/probe/state_probe.js` documentation

## Acceptance criteria

- [ ] The change is behind a setting if it affects steering.
- [ ] `python scripts/build.py --check` and `node --check dist/trainer.js` pass.
- [ ] A deterministic scenario or assertion fails before and passes after.
- [ ] Chrome and Edge suites pass (`31/31`, `31/31`, `42/42`).
- [ ] A live result is recorded when the issue needs live evidence.
- [ ] The production trainer still never starts or restarts a run.

## Mentorship notes

Add hints, links to relevant constants, or a suggested first PR shape here.
