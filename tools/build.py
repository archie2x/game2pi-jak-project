#!/usr/bin/env python3
"""Cross-build OpenGOAL's programs (gk, goalc, extractor) for the Pi on the Mac.

Builds whatever source/ has checked out (normally the fork's game2pi branch:
upstream master + PR #4439, Linux aarch64). The result is staged in
build/stage as opengoal-gk, opengoal-goalc and opengoal-extractor plus data/
(upstream's release layout). No game data is involved here; the games are
compiled from the discs on the Pi (tools/compile.sh).

Settings (environment or ~/.config/game2pi/local.mk):
  GAME2PI_TOOLCHAIN   CMake toolchain file for the Pi's sysroot (gamepi repo,
                      toolchain/cmake/aarch64-linux-gnu.cmake)
  GAME2PI_HOST_TOOLS  folder with a native wayland-scanner (gamepi repo,
                      build/host-tools, made by scripts/build-waynergy.py)
"""
import argparse, os, shutil, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "source"
BUILD = ROOT / "build"
STAGE = BUILD / "stage"
LLVM = Path("/opt/homebrew/opt/llvm/bin")
PROGRAMS = (("gk", "game/gk"), ("goalc", "goalc/goalc"), ("extractor", "decompiler/extractor"))


def setting(name):
    if os.environ.get(name):
        return os.environ[name]
    config = Path(os.environ.get("GAME2PI_CONFIG", Path.home() / ".config/game2pi/local.mk"))
    for line in config.read_text().splitlines() if config.exists() else ():
        key, sep, value = line.partition("=")
        if sep and key.strip() == name:
            return value.strip()
    return None


def run(*command, **kwargs):
    print("Running:", " ".join(map(str, command)), flush=True)
    subprocess.run([str(part) for part in command], check=True, **kwargs)


parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
parser.add_argument("--jobs", type=int, default=8)
args = parser.parse_args()
toolchain, host_tools = setting("GAME2PI_TOOLCHAIN"), setting("GAME2PI_HOST_TOOLS")
if not toolchain or not Path(toolchain).is_file():
    parser.error("set GAME2PI_TOOLCHAIN (see --help)")
if not host_tools or not (Path(host_tools) / "wayland-scanner").exists():
    parser.error("set GAME2PI_HOST_TOOLS to a folder with a native wayland-scanner (see --help)")
if not (Path(toolchain).parents[1] / "sysroot/usr/include/SDL2/SDL.h").exists():
    parser.error("the toolchain's sysroot is missing; extract it first (gamepi toolchain/README.md)")
if subprocess.check_output(["git", "-C", SOURCE, "status", "--porcelain", "--untracked-files=no"], text=True).strip():
    parser.error("source/ has uncommitted changes; commit them on a branch first")

environment = dict(os.environ, PATH=f"{host_tools}:{os.environ['PATH']}")
# STATICALLY_LINK: upstream's release setting. The project's own libraries
# (SDL3, curl, fmt, ...) go into each program; system libraries stay shared.
run("cmake", "-S", SOURCE, "-B", BUILD / "cmake", "-G", "Ninja", f"-DCMAKE_TOOLCHAIN_FILE={toolchain}",
    "-DCMAKE_BUILD_TYPE=Release", "-DSTATICALLY_LINK=ON",
    # discord-rpc's find_file would otherwise take Homebrew's rapidjson, if installed.
    f"-DRAPIDJSON={SOURCE}/third-party/discord-rpc/thirdparty/rapidjson-1.1.0", env=environment)
run("cmake", "--build", BUILD / "cmake", "--target", *(name for name, _ in PROGRAMS),
    "--parallel", args.jobs, env=environment)

shutil.rmtree(STAGE, ignore_errors=True)
STAGE.mkdir(parents=True)
# Upstream's release script lays out data/ (goal_src, decompiler config, assets, shaders).
run("bash", SOURCE / ".github/scripts/releases/extract_build_unix.sh", STAGE, BUILD / "cmake", SOURCE,
    env=dict(os.environ, PREP_BIN="false"))
for name, path in PROGRAMS:
    (STAGE / name).unlink(missing_ok=True)
    run(LLVM / "llvm-strip", "--strip-debug", "-o", STAGE / f"opengoal-{name}", BUILD / "cmake" / path)
head = subprocess.check_output(["git", "-C", SOURCE, "rev-parse", "HEAD"], text=True).strip()
branch = subprocess.check_output(["git", "-C", SOURCE, "rev-parse", "--abbrev-ref", "HEAD"], text=True).strip()
(STAGE / "SOURCE.txt").write_text(f"https://github.com/archie2x-upstream/jak-project\n{branch} {head}\n")
print("Staged:", STAGE)
