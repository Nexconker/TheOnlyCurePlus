# bash act_sheet.sh MODO COLS [px] -> out/lp/act_MODO.png
m=$1; px=${3:-460}; export TOC_MEDIA="$(cygpath -w "$PWD/out/lp/media")" TOC_FLAT=1; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; rm -rf out/scene_$m out/preview/$m
python export_action_scene.py out/scene_$m $m > out/lp/x_$m.log 2>&1 || { tail -5 out/lp/x_$m.log; exit 1; }
for k in 0 1 2; do L=$(python -c "import json;print(','.join(list(json.load(open('out/scene_$m/tomb_jobs.json')))[$k::3]),end='')"); [ -n "$L" ] && "$B" -b -P blender_render.py -- out/scene_$m out/preview/$m $px "$L" > out/lp/s_$m$k.log 2>&1 & done; wait
python - $m $2 $px <<'P'
import json,sys
from PIL import Image
m,c,s=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); n=list(json.load(open('out/scene_%s/tomb_jobs.json'%m))); R=-(-len(n)//c); S=Image.new('RGB',(s*c,s*R),(90,96,104))
for i,f in enumerate(n): a=Image.open('out/preview/%s/%s.png'%(m,f)).convert('RGBA'); S.paste(a,(s*(i%c),s*(i//c)),a)
S.save('out/lp/act_%s.png'%m); print(S.size)
P
