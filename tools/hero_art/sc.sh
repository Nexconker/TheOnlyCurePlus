"/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b -P hero_art/sculpt_arm.py -- ${1:-0.7} 2>&1 | grep -E "Error|line|VACIO|ESCULP|dedo"
