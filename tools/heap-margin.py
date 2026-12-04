#!/usr/bin/env python3
"""Measure how large Jak II's level-heap multiplier must be for ARM64.

Reads the level table (goal_src/jak2/engine/level/level-info.gc) and compares
each level's archive (NICKNAME.DGO) built for ARM64 and for x86-64. Only the
compiled code differs between the two builds; data and runtime allocations
are identical, so the size difference is the extra heap ARM64 needs. x86 is
known to fit at upstream's multiplier (1.1), so a level fits on ARM64 when

    m >= 1.1 + delta / base

where base is the level's room at multiplier 1.0: its memory-mode pages
x 126 KB minus the borrow heaps it reserves (host levels), or its borrow
size (levels that load into a borrow heap).

Usage: opengoal-heap-margin.py GOAL_SRC_JAK2 ARM64_ISO_DIR X86_ISO_DIR
"""
from pathlib import Path
import re
import struct
import sys

PAGE_KB = 126
PAGES = {"large": 96, "medium": 73, "small-center": 50, "small-edge": 48}
BASELINE = 1.1

goal_src, arm_dir, x86_dir = map(Path, sys.argv[1:4])
text = (goal_src / "engine/level/level-info.gc").read_text()

levels = []
for block in re.split(r"\n\(define ", text)[1:]:
    if "'level-load-info" not in block.split("\n", 1)[0] + block[:200]:
        continue
    get = lambda key: (re.search(rf":{key}\s+'?([\w-]+)", block) or [None, None])[1]
    mode = (re.search(r":memory-mode \(load-buffer-mode ([\w-]+)\)", block) or [None, None])[1]
    sizes = re.search(r":borrow-size \(new 'static 'array uint16 2 (#x[0-9a-f]+|\d+) (#x[0-9a-f]+|\d+)\)", block)
    borrow = [int(v.replace("#x", "0x"), 0) for v in sizes.groups()] if sizes else [0, 0]
    names = re.search(r":borrow-level '?\(new 'static 'array symbol 2 '?(\S+) '?(\S+)\)", block)
    borrowers = [n.strip("')") for n in names.groups()] if names else ["#f", "#f"]
    levels.append(dict(name=get("name"), nickname=get("nickname"), mode=mode,
                       borrow=borrow, borrowers=borrowers))

def resident_kb(dgo):
    """KB of an archive that stays in the level heap after linking.

    The Jak II linker (game/kernel/jak2/klink.cpp) frees link data, moves
    OpenGOAL (v3) top-level segments to the heap top and frees them, and puts
    debug segments in the debug heap. What stays: v3 main segments, v4
    code_size, v2 data before the link block.
    """
    data = dgo.read_bytes()
    count = struct.unpack_from("<I", data, 0)[0]
    offset, total = 64, 0
    for _ in range(count):
        size = struct.unpack_from("<I", data, offset)[0]
        start = offset + 64
        tag, length, version = struct.unpack_from("<iII", data, start)
        if struct.unpack_from("<I", data, start + 4)[0] == 3:      # OpenGOAL v3
            total += struct.unpack_from("<I", data, start + 12 + 8 * 3 + 4)[0]  # code_infos[main].size
        elif tag == -1 and version == 4:
            total += struct.unpack_from("<I", data, start + 12)[0]
        elif tag == -1 and version == 2:
            total += size - length
        else:
            total += size
        offset = (start + size + 15) & ~15
    return total / 1024


by_name = {lev["name"]: lev for lev in levels}
# Mission scripts pair a guest with a host's borrow slot at runtime, as
# (host slot guest mode) in 'borrow settings and race info. A guest's room is
# the smallest slot it is ever given (the worst case).
borrow_room, hosts_of = {}, {}
pair = re.compile(r"\(([a-z][a-z0-9-]*) ([01]) ([a-z][a-z0-9-]*) (?:#f|#t|special|display|'?[a-z0-9-]+)\)")
for source in goal_src.rglob("*.gc"):
    for host, slot, guest in pair.findall(source.read_text(errors="replace")):
        if host in by_name and guest in by_name and by_name[host]["borrow"][int(slot)]:
            size = by_name[host]["borrow"][int(slot)]
            borrow_room[guest] = min(borrow_room.get(guest, size), size)
            hosts_of.setdefault(guest, set()).add(f"{host}/{slot}")

rows, missing = [], []
for lev in levels:
    nick = lev["nickname"]
    if not nick or not lev["mode"]:
        continue
    arm, x86 = arm_dir / f"{nick.upper()}.DGO", x86_dir / f"{nick.upper()}.DGO"
    if not (arm.exists() and x86.exists()):
        missing.append(nick)
        continue
    arm_kb, x86_kb = resident_kb(arm), resident_kb(x86)
    delta_kb = arm_kb - x86_kb
    if lev["mode"] == "borrow":
        base_kb, kind = borrow_room.get(lev["name"], 0), "borrow " + ",".join(sorted(hosts_of.get(lev["name"], [])))[:22]
    else:
        base_kb, kind = PAGES[lev["mode"]] * PAGE_KB - sum(lev["borrow"]), lev["mode"]
    if base_kb <= 0:
        missing.append(f"{nick} (no room found)")
        continue
    need = BASELINE + delta_kb / base_kb
    rows.append((need, lev["name"], nick, kind, base_kb, x86_kb, arm_kb, delta_kb))

rows.sort(reverse=True)
print(f"{'level':<16}{'dgo':<6}{'room':<30}{'base KB':>9}{'x86 KB':>9}{'arm KB':>9}"
      f"{'delta KB':>10}{'needs m':>9}")
for need, name, nick, kind, base, x86, arm, delta in rows:
    print(f"{name:<16}{nick.upper():<6}{kind:<30}{base:>9.0f}{x86:>9.0f}{arm:>9.0f}"
          f"{delta:>10.1f}{need:>9.3f}")
over = [r[1] for r in rows if r[5] > r[4] * BASELINE]
print("\ncheck: x86 resident exceeds its room at 1.1 for:", ", ".join(over) or "none")
print(f"{len(rows)} levels compared; largest required multiplier {rows[0][0]:.3f} ({rows[0][1]})")
for m in (1.15, 1.2, 1.25, 1.5):
    short = [r[1] for r in rows if r[0] > m]
    print(f"at m={m}: {len(short)} level(s) would not fit" + (f": {', '.join(short[:8])}" if short else ""))
if missing:
    print("not compared:", ", ".join(missing))
