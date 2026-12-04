# Jak II level-heap margin on ARM64 (OpenGOAL PR #4439)

Measured 2026-12-01 on the gamepi. Context:
<https://github.com/open-goal/jak-project/pull/4439> raises Jak II's
`DEBUG_LEVEL_HEAP_MULT` from 1.1 to 1.15 on ARM64
(`goal_src/jak2/engine/level/level.gc`). Its comment says 1.1 failed in the kid
escort mission, and that 1.15 × 380 KB is "exactly 437 KB (~12 KB of slack)".
Related Apple Silicon issues: #4424 (Haven City has no traffic: a 32 KB pool
allocation fails because the CWI level heap is too small) and #4441 (crash when
starting "Escort Kid to power station").

## Environment

- Raspberry Pi 5, external AMD Radeon Pro WX 4100 (Polaris 11) on PCIe.
  OpenGL 4.6 Core, Mesa 26.2.7 radeonsi, as reported by gk.
- Kernel 6.18.48-v8+ (4 KB pages). The same build also ran Jak 3 on the
  16 KB kernel 6.18.48-v8-16k+.
- OpenGOAL master `acf0c3926` with PR head `630669984` merged, cross-built on
  macOS with Clang (`tools/build.py`, `STATICALLY_LINK=ON`).
- Game data extracted and compiled on the Pi from a US disc.

## Method

The data in a level (art, collision, actors) is identical on every
architecture. Only GOAL code differs. Upstream x86-64 works at 1.1 for every
level. So, per level,

    delta = resident code (ARM64) − resident code (x86-64)
    ARM64 fits if  m ≥ 1.1 + delta / room_at_1.0

This is conservative: it assumes x86 has no slack. Jak II was compiled twice
on the Pi with the same goalc: ARM64, as played, and x86-64
(`extractor -c --instruction-set x86`), into a separate project folder used
only for measurement. Resident code means the main segment of each
OpenGOAL v3 object in the level's DGO. The Jak II linker (game/kernel/jak2/
klink.cpp) frees link data and top-level segments, and puts debug segments
in the debug heap. room_at_1.0 is either the level's memory-mode pages × 126 KB
minus its borrow reservations (host levels), or the smallest borrow slot the
level is ever given in a `'borrow` setting (borrowing levels).
Script: `tools/heap-margin.py`. Full output for all 76 levels:
`build/old-gamepi/heap-margin-jak2.txt` (not in the repo).

Limitation: the deltas are exact, but my absolute resident totals are not.
They overcount something common to both builds: by that count, x86 itself
would not fit lkiddoge, lerlchal and ctywide at 1.1. So only the deltas and
the runtime numbers below are relied on.

## Static result: extra ARM64 code per level (top of 76)

| level | DGO | room at 1.0 | ARM64 − x86 | m needed (no x86 slack) |
|---|---|---:|---:|---:|
| lkiddoge (escort kid) | LKIDDOGE | ctywide borrow 0: 380 KB | +59.2 KB | 1.256 |
| lprtrace (port race) | LPRTRACE | ctywide borrow 0: 380 KB | +36.8 KB | 1.197 |
| lerlchal (Errol challenge) | LERLCHAL | ctywide borrow 0: 380 KB | +36.8 KB | 1.197 |
| ctywide | CWI | small-center 50 pages − borrows: 3825 KB | +226.5 KB | 1.159 |
| lmeetbrt (meet Brutter) | LMEETBRT | ctywide borrow 0: 380 KB | +19.0 KB | 1.150 |
| lbombbot (bomb bots) | LBOMBBOT | ctywide borrow 0: 380 KB | +18.1 KB | 1.148 |
| all other levels | | | | ≤ 1.129 |

At 1.15, a 380 KB borrow heap gains only about 19 KB over 1.1. Four borrow
levels and ctywide add more code than that, so they fit only if x86 left
enough unused space in those heaps.

## Runtime result on the Pi (game's own load notice, ARM64, m = 1.15)

Taken from load-dgo.gc's `NOTICE: loaded …, at top N`, which gives the
heap's fill point when the level finished loading.

| heap (ctywide borrow slot 0 unless noted) | used after load | free at 1.15 (446,464 B) | free at 1.1 (428,032 B) |
|---|---:|---:|---:|
| lerlchal (Errol challenge) | 446,176 B | **0.3 KB** | **−17.7 KB (overflow)** |
| lkiddoge (escort kid) | 443,984 B | **2.4 KB** | **−15.6 KB (overflow)** |
| lmeetbrt (meet Brutter) | 394,592 B | 50.7 KB | 32.7 KB |
| lbombbot (bomb bots) | 306,912 B | 136.3 KB | 118.3 KB |
| lprtrace (port race) | 255,280 B | 186.7 KB | 168.7 KB |
| ctywide (CWI level heap) | 4,208,384 B | ≈ 290 KB of ≈ 4,400 KB | ≈ 98 KB |

All five missions were entered through the debug Play menu, and each level
loaded with no heap error in the session log. Errol's challenge reached
`begin-race`/`begin-lap`; the port race reached `begin-race`. Brutter was at
`city-meet-brutter-meet-brutter`, bomb bots at `city-stop-bomb-bots-destroy`,
and the escort at `city-escort-kid-resolution`. The escort and Errol's
challenge would overflow at 1.1. Errol's challenge was not reported
upstream but has the least room.

- lkiddoge loaded, displayed, and its task ran (`lkiddoge is loaded`) with
  no heap errors in the log. The Play menu entered the task at
  `city-escort-kid-resolution`, so the full escort was not played through.
- At 1.1, the same lkiddoge load would be about 15.6 KB over (room 418 KB).
  This matches the reported failure.
- The PR comment's arithmetic is slightly off. `(the int (* 1.15 380))`
  truncates 436.99… to 436 KB, not 437 KB. The measured slack is about
  2.4 KB, not about 12 KB.
- Inferred x86 usage for lkiddoge: 433.6 − 59.2 ≈ 374 KB of 418 KB, about
  44 KB free. That is why x86 never hit this.
- The ctywide room figure comes from the level.gc arithmetic (50 debug pages
  minus both scaled borrow slots); it was not reported by the game.

## Conclusion

1.15 fixes the escort mission with almost no headroom (about 2.4 KB), and Errol's challenge, which was not reported, fits with only 288 bytes. Four
other missions add comparable ARM64 code to the same 380 KB borrow heap.
A multiplier derived from the measurement covers every level even with zero
x86 slack: about 1.26, versus 1.2 (all but lkiddoge) or 1.25. It costs about
2 MB of RAM over 1.15 (146 pages × 126 KB × 0.11). The silent failure mode
in #4424 also suggests logging a failed level-heap allocation.

Measured at runtime on the Pi, the static estimate was right about which
levels are at risk but not about how much. Levels that were nearly full on x86
(lerlchal, lkiddoge) end up with 0.3 KB and 2.4 KB free. Smaller levels with
similar code growth (lprtrace, lbombbot) keep plenty of room. The margins
that matter are the measured ones: 1.15 leaves Errol's challenge 288 bytes.
