# game2pi-jak-project

Builds Jak and Daxter, Jak II and Jak 3 for game2pi, a Raspberry Pi 5 (8 GB,
Raspberry Pi OS, arm64, AMD GPU over PCIe for OpenGL 4.3+) running Pegasus.
The games are OpenGOAL (open-goal/jak-project), a native port compiled from
the PS2 discs. Nothing is emulated.

## State (2026-12-04)

- All three games are installed on the Pi and play well. They run the
  2026-12-01 build (master acf0c3926 + PR #4439), the same tree as game2pi.
- `source/` is a submodule pointing to archie2x-upstream/jak-project, branch
  game2pi: upstream master with upstream PR #4439 (alhockly, "Fix the Linux
  aarch64 runtime build and boot", open) merged. There are no topic branches
  of our own.
- `make build/install/compile` have not been run yet.

## Next

- Watch PR #4439. Once it's merged, game2pi becomes plain upstream master:
  rebuild, `make install-runtime`, then `make compile` for every title (out/
  must match the runtime).
- Jak II's level heap on ARM64: docs/jak2-heap.md.

## Build and install

- `make build` cross-builds gk, goalc and extractor from source/ (must be
  clean) into build/cmake and stages them in build/stage, named opengoal-*,
  with upstream's data/ layout. Needs GAME2PI_TOOLCHAIN and GAME2PI_HOST_TOOLS
  in ~/.config/game2pi/local.mk (see tools/build.py).
- `make install-runtime` puts the programs in /opt/game2pi/bin on PI_HOST
  (sudo), shared by all three games. The old ones are kept as *.previous.
- `make install TITLE=jak-and-daxter|jak-ii|jak-3` copies OpenGOAL's data,
  the launcher (as `<Title>.game`) and TODO.md into `/srv/GAMES/<Title>.game`.
- `make compile TITLE=...` compiles the game from its disc (original/*.chd) on
  the Pi into the title's opengoal/out. Game data never leaves the Pi.
- The launchers are titles/<title>/launch.sh. game2pi-launcher (gamepi repo)
  runs them.
- build/old-gamepi/ has the earlier gamepi build output (logs, the Jak II heap
  measurements). Reference only.

## Rules

- OpenGOAL's AI_POLICY forbids AI-authored commits upstream and any committed
  game data. Nothing goes upstream from here. This repo only builds.
- No patches. Any source change would be a commit on a topic branch of the
  fork, merged into game2pi.
- I test a build before fixes for it are pushed.
- No private information in the repo.
- Commit messages: plain English, short, no Co-Authored-By lines.
- History goes in NOTES.md, newest last.
