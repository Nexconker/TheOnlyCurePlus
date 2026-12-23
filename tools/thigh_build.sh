# reconstruye las prótesis de muslo (vanilla y Tomb) -> .X reducidos en out/thigh_media, out/thigh_tomb_media
BL="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
one() { rm -rf out/$2; "$BL" -b -P blender_build.py -- $1 out/$2 LegThigh 2>&1 | grep -i "error\|DONE\|AVISO\|Trace"; rm -rf out/$2_media; mkdir -p out/$2_media/models_X/Prosthesis out/$2_media/models_X/Amputation; python blender_to_x.py out/$2 out/$2_media >/dev/null; rm -f out/$2_media/models_X/Prosthesis/*_Ground.X; python slim_models.py out/$2_media 2>&1 | tail -1; }
one out/fit.json thigh & one out/fit_tomb.json thigh_tomb & wait
cp out/thigh_media/models_X/Prosthesis/*.X /c/Users/nexco/Zomboid/mods/TheOnlyCurePlus/42/media/models_X/Prosthesis/
