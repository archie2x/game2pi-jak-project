# make build                     cross-build OpenGOAL on the Mac into build/stage
# make install-runtime           opengoal-gk/goalc/extractor into /opt/game2pi/bin
# make install TITLE=jak-ii      data, launcher and TODO into the title folder
# make compile TITLE=jak-ii      compile the game from its disc on the Pi
TITLE ?= jak-and-daxter

build:
	tools/build.py

install-runtime:
	tools/install.sh runtime

install:
	tools/install.sh $(TITLE)

compile:
	tools/compile.sh $(TITLE)

.PHONY: build install-runtime install compile
