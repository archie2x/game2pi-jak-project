#!/bin/sh
# install.sh runtime        opengoal-{gk,goalc,extractor} into /opt/game2pi/bin
#                           (sudo on the Pi; the old ones are kept as *.previous)
# install.sh TITLE          OpenGOAL's data (goal_src, decompiler, game,
#                           custom_assets), the launcher and TODO.md into the
#                           title folder. out/ (the compiled game), the disc,
#                           logs and saves are not touched.
# Settings from ~/.config/game2pi/local.mk (or $GAME2PI_CONFIG): PI_HOST.
set -eu
cd "$(dirname "$0")/.."
cfg=${GAME2PI_CONFIG:-$HOME/.config/game2pi/local.mk}
[ -f "$cfg" ] && . "$cfg"
host=${PI_HOST:-game2pi}
[ -f build/stage/opengoal-gk ] || { echo "install.sh: nothing staged; run make build first" >&2; exit 1; }
if ssh "$host" pgrep -x opengoal-gk >/dev/null; then
    echo "install.sh: a Jak game is running on $host; quit it first" >&2; exit 1
fi

case ${1:-} in
runtime)
    tmp=/var/tmp/opengoal-install
    ssh "$host" mkdir -p "$tmp"
    rsync -lt build/stage/opengoal-gk build/stage/opengoal-goalc build/stage/opengoal-extractor \
        build/stage/SOURCE.txt "$host:$tmp/"
    ssh "$host" "set -e; cd /opt/game2pi/bin
        for p in opengoal-gk opengoal-goalc opengoal-extractor; do
            [ -f \$p ] && sudo cp -p \$p \$p.previous
            sudo install -m 755 $tmp/\$p \$p
        done
        sudo install -D -m 644 $tmp/SOURCE.txt /opt/game2pi/share/opengoal/SOURCE.txt
        rm -r $tmp; sha256sum opengoal-gk | cut -c1-8"
    exit 0 ;;
jak-and-daxter) name="Jak and Daxter" ;;
jak-ii)         name="Jak II" ;;
jak-3)          name="Jak 3" ;;
*) echo "usage: install.sh runtime|jak-and-daxter|jak-ii|jak-3" >&2; exit 2 ;;
esac
title=titles/$1
dest="/srv/GAMES/$name.game"
# -s keeps the spaces in the remote path.
for d in goal_src decompiler game custom_assets; do
    rsync -s -rlt --delete --chmod=Dg+s,ug+rwx,o+rx,Fug+rw,o+r "build/stage/data/$d/" "$host:$dest/opengoal/$d/"
done
rsync -s -lt --chmod=ug+rw,o+r "$title/launch.sh" "$host:$dest/$name.game"
rsync -s -lt --chmod=ug+rw,o+r "$title/TODO.md" "$host:$dest/"
