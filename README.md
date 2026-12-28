# Slither.io Trainer Panel

A browser-injectable trainer for [slither.io](https://slither.io). You start the
game normally, inject `dist/trainer.js`, and the panel can take over the
snake you already spawned. It reads the client's own live state and writes only
the game's normal local steering and boost fields.

The production trainer is **takeover-only**. It never launches a browser,
navigates, clicks **Play**, reconnects, or creates a run. The Playwright harness
in `tests/trainer/` is test-only.

![Trainer at 180 seconds](assets/screenshots/trainer/v040/headed/timeline/180s.png)

> **Project status: experimental.** v0.4.0 has a radar, threat-aware steering,
> food-density farming, corpse feasts, peer hunting, tail bait and a map
> frontier. The current best headed live result is a **180 s** run that was
> released while alive at trainer length `36`, displayed length/score `585`,
> rank `51`, with `0` confirmed kills. Rank `1` and reliable live kills remain
> open problems; see [Results](#results) and
> [docs/performance.md](docs/performance.md).

> **Responsible use:** this is a research project about planning and collision
> avoidance. It is not affiliated with Slither.io or Lowtech Studios. Using bots
> may break the game's terms of service. Run it sparingly, one instance at a
> time, and do not use it to disrupt other players or hammer the game's servers.
> Use it at your own risk.

---

## Features

- **Live-state planner:** 24 coarse, 14 fine and 8 ultra-fine headings scored by a
  short rollout with turn-rate limits and a control-lag model.
- **Threat radar:** heads, predicted head motion, enemy body points and walls
  inside `2,400` units. Time-to-collision, closest approach, crowd pressure and
  faster-chaser checks decide whether a head is actually dangerous.
- **Body-aware safety:** enemy bodies are collected even when their heads are
  outside the threat radius. The locked target's body gets priority in the body
  budget.
- **Hunting and peer traps:** chase, cut, coil, tail bait and gated boost bursts.
  Prey up to the trainer's own length is eligible when it is slower or crossing.
  A fast peer that closes head-on is dropped early instead of traded.
- **Feeding and feasts:** food lanes, local pellet-density weighting, large
  pellets and timed corpse sites. Food pull is cut to `8%` while a hunt is live.
- **Map exploration:** a coarse visited grid, coverage percentage and nearest
  unvisited frontier. The **Explore** slider controls the vote; safety always has
  the final say.
- **Takeover boundary:** input shielding while active, instant **Release**,
  hotkeys, and a death that stops control without clicking **Play Again**.

---

## Quick start

### DevTools (no install)

1. Build the generated bundle once: `python scripts/build.py` (creates the
   gitignored `dist/trainer.js`).
2. Open <https://slither.io> and start a run yourself.
3. Press `F12` and open the **Console**.
4. Open `dist/trainer.js`, copy the whole file, paste it into the console, and
   press `Enter`.
5. The **SLITHER TRAINER** panel appears in the top-right corner.
6. Click **Take over**. Click **Release** or press `Alt+Shift+X` to return
   control immediately.

The panel exists only in the current page. Reloading removes it.

### Userscript

Install Tampermonkey or a compatible manager, create a userscript, and paste
`src/trainer/loaders/trainer.user.js`. It loads `trainer.js` from the published
`dist` branch on jsDelivr. Change the `@require` URL for a fork or a different
branch.

### Bookmarklet

`src/trainer/loaders/bookmarklet.txt` contains a one-line loader for the
published copy on the `dist` branch. The userscript and bookmarklet work once
the publish workflow has built and pushed that branch, or once you host your
own copy and update the URL. If the site blocks the external script, use the
DevTools method.

For the full control reference, hunting model and troubleshooting steps, see
[docs/trainer/guide.md](docs/trainer/guide.md).

---

## Controls

| Control | What it does |
| --- | --- |
| **Take over** | Starts steering the live snake. If no snake is live, it waits for the next run you start. |
| **Release** | Stops steering and restores the game's own input handlers. |
| **Re-arm after death** | Keeps the trainer armed after a death. It still never creates the next run. |
| **Hunt snakes** | Enables target selection and hunting. |
| **Safety** | Extra clearance in world units around every obstacle. |
| **Food pull** | Pellet attraction strength. `0` disables farming. |
| **Explore** | Map-frontier vote when no hunt or feast is active. |
| **Aggro** | Hunt range and commitment. `0` disables hunting. |
| **Radar range** | Rendered radar radius, `800` to `2,400` units. |
| **Allow gated boost** | Permits short boosts for a clear escape or a gated cut-off. It never boosts just to chase food. |

Hotkeys: `Alt+B` show/hide the panel, `Alt+T` take over/release,
`Alt+Shift+X` emergency release.

---

## How it works

The client derives its requested heading from viewport-centre offsets:

```js
eang = Math.atan2(ym, xm)
```

While takeover is active, the trainer saves and replaces the game's mouse/touch
handlers, writes `xm`/`ym` every animation frame, and sets the boost flag only
when a gated burst is wanted. Release restores the saved handlers. Death stops
control and leaves the game on its own screen; **Play Again** is never clicked
by the trainer.

The maintained source is grouped by concern under `src/trainer/` and
concatenated by `scripts/build.py` into the generated, gitignored
`dist/trainer.js` bundle:

| Module | Role |
| --- | --- |
| `core/00-foundation.js` | version, tunables, settings, math helpers, shared state |
| `world/10-world.js` | game-state readers, threats, bodies, food, corpses, kill tracking |
| `world/15-map.js` | visited grid, coverage, frontier heading |
| `strategy/20-hunt.js` | target selection, peer rules, tail bait, danger, open-sector choice |
| `strategy/25-feed.js` | food-density weighting |
| `strategy/30-planner.js` | rollout scoring, hunt maneuvers, boost gates |
| `interface/40-control.js` | steering writes, release, snapshots, control tick |
| `interface/50-panel.js` | shadow-DOM panel, controls, radar, map readout |
| `interface/60-input.js` | input shielding, takeover/release, auto-arm, hotkeys |
| `runtime/70-main.js` | animation loop, session lifecycle, public API, boot |

The planner still has the final safety vote: food, map and hunt terms can only
choose among rollout paths that keep clearance and wall margins. See
[docs/architecture.md](docs/architecture.md) and
[docs/trainer/modules.md](docs/trainer/modules.md).

---

## Tests

The harness uses the installed default browser and never contacts slither.io.
The trainer itself does not launch a browser.

```bash
python -m pip install -r tests/trainer/requirements.txt
python scripts/build.py
node --check dist/trainer.js
python scripts/run_tests.py
```

`scripts/run_tests.py` rebuilds `dist/trainer.js` before running the suites.

Force the full suite through Edge:

```bash
TRAINER_BROWSER=msedge python scripts/run_tests.py
```

On PowerShell:

```powershell
$env:TRAINER_BROWSER='msedge'; python scripts/run_tests.py
```

Current deterministic coverage:

```text
test_modes.py       31/31 closed-loop modes
test_takeover.py    31/31 takeover/input checks
test_hunt_radar.py  42/42 hunt/radar/map/UI checks
bench.py            60 fps with five enemies x 120 points
```

The closed-loop modes include body visibility, head-on evasion, peer/equal
hunts, equal-size tail bait, evasive pressure, feast and map exploration. See
[docs/trainer/testing.md](docs/trainer/testing.md) for geometry and the live
checklist.

### Build

After editing a source module:

```bash
python scripts/build.py
python scripts/build.py --check
node --check dist/trainer.js
```

The userscript, bookmarklet and tests all consume the generated bundle, which
is gitignored and not committed to the source tree.

---

## Results

All scores are per-run and server-dependent. "Trainer length" is `slither.sct`;
the game-displayed length/score is the computed score often shown as
`Your length`.

| Run | Browser | Duration | State | Trainer len | Displayed len/score | Rank | Kills |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: |
| v0.4.0 headed | Chrome | 180.8 s | released alive | 36 | 585 | 51 | 0 |
| v0.4.0 headed | Chrome | 66.6 s | died | — | — | — | 0 |
| v0.3.0 headed | Chrome | 180 s | released alive | 39 | 647 | 70 of 319 | 0 |

The 180 s v0.4.0 run tested the map-persistence, body-caution and fast-peer
bailout changes. The trainer survived a crowded arena, returned to farming and
hunting after danger, and was released while alive. It did not record a live
kill. Equal-speed kiters, boosted peers and multi-snake box-ins remain the hard
cases; see [docs/performance.md](docs/performance.md) for the full log and
screenshots.

---

## Project layout

```text
.github/                issue templates, PR template, CI and bundle publish workflows
assets/
  screenshots/
    game/               game-start reference screenshots
    trainer/            curated trainer screenshots by version
docs/
  architecture.md       runtime, planner and takeover model
  client-probe.md       probe boundaries and usage
  performance.md        live runs, death profile and open problems
  trainer/
    guide.md            detailed trainer panel and hunting reference
    modules.md          module map, build and data flow
    testing.md          test harness, scenarios and live checklist
scripts/
  build.py              ordered source concatenation and --check
  run_tests.py          offline Playwright suite runner
src/
  probe/
    state_probe.js      read-only client-state probe
  trainer/
    core/               foundation, settings, shared state
    interface/          steering control, panel UI, input shield
    loaders/            userscript and bookmarklet loaders
    runtime/            animation loop and boot
    strategy/           hunting, feeding and rollout planner
    world/              client-state readers and map coverage
tests/
  trainer/
    fixtures/           local mock and simulation pages
    helpers/            shared paths and browser launcher
    suites/             Playwright suites and FPS benchmark
dist/                   generated bundle (gitignored; python scripts/build.py)
```

There is no production Python driver in this repository. The browser panel is
the product; Python and Playwright are used only for testing and diagnostics.

---

## Limitations

- The client is server-authoritative. The trainer only requests local steering
  and boost; it does not edit length, speed, collision results, packets or
  another snake's state.
- The map sees only state the client has already received.
- A perfect equal-speed kiter can avoid a body trap in open space.
- A fast or larger snake can still end a run, especially in a multi-snake box.
- Offline tests prove geometry, input and UI invariants, not a leaderboard rank.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). The useful work is survival and
multi-threat escape, faster-peer prediction, map/farming balance, reproducible
live logs, and focused geometry tests.

## Changelog

See [CHANGELOG.md](CHANGELOG.md).

## License

MIT, see [LICENSE](LICENSE).
