# Jak and Daxter: OpenGOAL, a native PC port (not emulated), compiled from the PS2 disc.
# Run by game2pi-launcher from inside this folder.
#
#   original/          the PS2 disc (Jak and Daxter - The Precursor Legacy (USA) (En,Fr,De,Es,It).chd); only needed to rebuild
#   opengoal/          OpenGOAL's project folder for this game:
#     out/jak1/        the game, compiled from the disc by opengoal-extractor
#     game/            OpenGOAL's shaders and assets (same for all three Jak games)
#     goal_src/, decompiler/, custom_assets/
#                      OpenGOAL's source and config, as its release ships them;
#                      gk reads goal_src/user and goal_src/<game>/tools, and a
#                      rebuild from the disc needs all three
#     log/, imgui.ini  written by the game itself (it keeps its 10 newest logs)
#
# opengoal-gk is OpenGOAL's runtime, shared by Jak 1-3, in /opt/game2pi/bin.
# Settings and saves go to $SAVES/OpenGOAL/jak1/ (--config-path).
# The game has no quit button of its own: Star pressed twice ends it.
exec game2pi-quit-on-star 2 opengoal-gk --game jak1 --proj-path "$PWD/opengoal" --config-path "$SAVES" -- -boot -fakeiso
