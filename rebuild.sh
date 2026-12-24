#!/bin/sh
# patch the engine copy, inject it, build the lesson
cd "$(dirname "$0")" && export PYTHONUTF8=1
C:/Users/ashis/AppData/Local/Programs/Python/Python313/python.exe engine_local/patch_moti.py && C:/Users/ashis/AppData/Local/Programs/Python/Python313/python.exe engine_local/inject_train.py | tail -1 && C:/Users/ashis/AppData/Local/Programs/Python/Python313/python.exe ../../scripts/build_skill_HI03H04_L03_S03.py | tail -3
