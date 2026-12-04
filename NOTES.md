# Notes

History of the Jak games (OpenGOAL) on game2pi, newest last. Moved from
archie2x/gamepi docs/notes.md on 2026-12-04.

## OpenGOAL (Jak 1/2/3) native port, 2026-12-01

Asked for the Jak games natively. OpenGOAL (open-goal/jak-project)
supports ARM64 on macOS upstream. Linux aarch64 needs open PR #4439 (no -mavx
on ARM, GNU-as-compatible ARM64 assembly, no AVX requirement at runtime);
issue #4485 tracks it. A maintainer confirmed it builds on a Pi 5, but the
Pi 5's own GPU lacks OpenGL 4.3. The gamepi's AMD card provides it.

scripts/build-opengoal.py cross-builds master acf0c3926 with PR head
630669984 merged on a local branch "gamepi" in the ignored
sources/jak-project. It uses the standard toolchain file, the native
wayland-scanner from build/host-tools, and upstream's release setting
STATICALLY_LINK=ON. The build needed no further patches. gk, goalc and
extractor are AArch64 with 64 KB LOAD alignment. gk needs only system libc,
libstdc++, libm, libgcc_s, libldap, liblber and libzstd, all present on the
Pi. The stage uses upstream's own
.github/scripts/releases/extract_build_unix.sh layout (programs plus data/).

Installed by rsync to ~/.local/share/gamepi/opengoal. gk reports build
8027af272. Jak 1: chdman extractcd on the Pi turned the CHD (MODE1/2048) into
work/jak1.iso. Then `extractor --game jak1 --proj-path data -e -d -c` ran on
the Pi: decompile took 11 s and all 1317 compile targets succeeded in 35 s,
with no errors. Result: data/out 1.8 GB and data/iso_data 1.4 GB. The GOAL
ARM64 code generator has no OS-specific code (x18 is always avoided), but
compiling on the Pi keeps game data off the Mac, which has 13 GB free.

Launch: gamepi-port jak1|jak2|jak3 runs `./gk --game jakN --proj-path data --
-boot -fakeiso`, with the 8BitDo SDL mapping, flock and Star-twice quit.
Jak II and Jak 3 CHDs are CD-format (CHT2) too. extractcd ISOs: 4.41 GB and
4.4 GB; chdman's progress percentages overrun past 100% on these, which is
harmless. Jak II: decompile 33 s, 2683 targets in 88 s, data/out/jak2 5.4 GB.
Jak 3: decompile 44 s, 3505 targets in 119 s, data/out/jak3 5.9 GB. No errors
in either log. The temporary ISOs were deleted; the CHDs stay in
/srv/ROMs/ps2 and the extracted disc files in data/iso_data/jakN.

ES-DE Ports entries, two per game: "Jak and Daxter / Jak II / Jak 3
(OpenGOAL)" and "(OpenGOAL, level select)". The level-select entries pass
-debug. The debug menu opens with R3+Start in Jak 1 and L3+Start in Jak II/3;
Game > Continue lists every checkpoint. Debug mode turns on developer cheat
mode. On the Zoomer (target-racer.gc), holding R2 (ZR) cancels velocity, so
it hangs in the air after a jump, and L2 (ZL) boosts. Zoomer pads only show
a Zoomer after the story unlocks it; in cheat mode, holding L3 by the pad
shows it (racer.gc).

Confirmed Jak 1 starts and plays well, including Precursor Basin
(rolling-start) through the level-select entry. Confirmed all
three Jak games play well on the TV. OpenGOAL's
AI_POLICY forbids AI-authored commits and any committed game data. Nothing
goes upstream without I.

2026-12-01: OpenGOAL on 16 KB pages. With my go, booted once into
the 16 KB kernel (6.18.48-v8-16k+, page size 16384) via a one-shot
tryboot.txt selecting kernel_2712.img. config.txt was not changed, and the
previous tryboot.txt is kept as tryboot.before-16k-test.txt. The same
binaries and data ran with no rebuild. Confirmed Jak 3 plays fine;
gk, goalc and extractor also start. This matches the code: the 128 MB EE
map at 0x2123000000 and the 512 KB low-protect region are multiples of
16 KB, and binaries use 64 KB LOAD alignment. Closed Jak 3 with SIGTERM,
restored the previous tryboot.txt, and rebooted normally back to the 4 KB
default (6.18.48-v8+, 4096) for Eden.

## Jak 1/2/3 and collections in the game2pi layout (2026-12-01)

Jak: /srv/GAMES/{Jak and Daxter,Jak II,Jak 3}.game each hold the PS2 disc
(hard link to /srv/ROMs/ps2, no extra space), opengoal/out/jakN (compiled game,
copied from my install) and opengoal/game (shaders and assets). gk reads
only out/jakN/{iso,fr3}, game/ and writes log/ (keeps 10) and imgui.ini there;
iso_data and decompiler_out (about 11 GB) are rebuild-only and not copied.
Programs: /opt/game2pi/bin/opengoal-{gk,goalc,extractor} (same build as
my) and game2pi-quit-on-star (Star x2 sends SIGTERM; gk has no quit).
Saves via gk --config-path $SAVES → ~/.local/share/game2pi/<Title>/OpenGOAL/,
seeded from my ~/.config/OpenGOAL. "(level select)" titles run the same
game with -debug. macOS tar added ._* files; deleted; use COPYFILE_DISABLE=1.
The Jak "(level select)" titles were removed (I: options belong in the
launcher, not extra folders). Jak crashed at start on a missing
opengoal/goal_src/user: gk also reads goal_src (user/, <game>/tools/), so each
Jak title now has goal_src, decompiler and custom_assets (about 155 MB).
