#!/bin/sh
# compile.sh TITLE: compile the game on the Pi from its disc (original/*.chd)
# with the installed opengoal-extractor, into the title folder's opengoal/out.
# Needed after a new runtime: out/ must match the gk that runs it. Takes a few
# minutes and about 10 GB of temporary space in /var/tmp. Not yet run.
set -eu
cfg=${GAME2PI_CONFIG:-$HOME/.config/game2pi/local.mk}
[ -f "$cfg" ] && . "$cfg"
host=${PI_HOST:-game2pi}
case ${1:-} in
jak-and-daxter) name="Jak and Daxter" game=jak1 ;;
jak-ii)         name="Jak II" game=jak2 ;;
jak-3)          name="Jak 3" game=jak3 ;;
*) echo "usage: compile.sh jak-and-daxter|jak-ii|jak-3" >&2; exit 2 ;;
esac
ssh "$host" "set -eu
    cd '/srv/GAMES/$name.game'
    pgrep -x opengoal-gk >/dev/null && { echo 'a Jak game is running; quit it first' >&2; exit 1; }
    tmp=/var/tmp/opengoal-$game; rm -rf \$tmp; mkdir -p \$tmp
    chdman extractcd -i original/*.chd -o \$tmp/disc.cue -ob \$tmp/disc.iso
    nice opengoal-extractor --game $game --proj-path \"\$PWD/opengoal\" -e -d -c \$tmp/disc.iso
    rm -rf \$tmp opengoal/iso_data opengoal/decompiler_out
    du -sh opengoal/out/$game"
