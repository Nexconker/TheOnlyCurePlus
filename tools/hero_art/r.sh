#!/bin/bash
"/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b -P hero_art/render_hero.py -- "$@" 2>&1 | grep -iE "error|line|LISTO|suelo|AgX" | grep -v HIP
