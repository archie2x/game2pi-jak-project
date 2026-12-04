# Jak 3 (OpenGOAL)

- [ ] Confirm it starts from Pegasus as game2pi, Star twice quits, and saves land
      in ~/.local/share/game2pi/Jak 3/OpenGOAL/jak3/.
- [ ] Rebuild (not yet run): `make build`, `make install-runtime`,
      `make install TITLE=jak-3`, then `make compile TITLE=jak-3` recompiles out/jak3
      from the disc on the Pi.
- [x] tools/build.py stages the programs as opengoal-gk, opengoal-goalc and
      opengoal-extractor.
- [ ] Built from OpenGOAL master acf0c3926 + PR #4439 (Linux ARM64). When the PR
      merges, rebuild from upstream and recompile this game's out/ with it.
