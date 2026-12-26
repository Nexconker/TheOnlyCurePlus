# copia de trabajo de los brazos nuevos: genera, convierte y renderiza sobre el personaje. bash lp_stage.sh "filtro" vista1,vista2 [M|F]
set -e; M=out/lp/media; SX=${3:-M}
if [ ! -d $M/models_X/Amputation ]; then mkdir -p $M/models_X; cp -r /c/Users/nexco/Zomboid/mods/TheOnlyCurePlus/42/media/models_X/{Amputation,Prosthesis} $M/models_X/; cp -r /c/Users/nexco/Zomboid/mods/TheOnlyCurePlus/42/media/textures $M/; fi
export TOC_MEDIA="$(cygpath -w "$PWD/$M")" TOC_SEX=$SX; rm -rf out/lp/json; python lowpoly_arms.py out/fit.json out/lp/json $1 > out/lp/gen.log; python make_lowpoly_tex.py "$TOC_MEDIA"; python blender_to_x.py out/lp/json "$TOC_MEDIA" | tail -1
export TOC_FLAT=1; python export_modular_showcase.py | tail -1; S=; [ $SX = F ] && S=_F; V=$(echo $2 | tr , ' '); i=0; rm -rf out/preview/lp; mkdir -p out/preview/lp
python -c "
import json,sys
p=sys.argv[1]+'/tomb_jobs.json'; J=json.load(open(p))
for v in sys.argv[2].split(','):
    if '@' in v: b,q=v.split('@'); az,zoom,dz,el=(list(map(float,q.split('_')))+[8.])[:4]; j=J[b]; J[v]=[j[0],az,[j[2][0],j[2][1],j[2][2]+dz],zoom,el]
json.dump(J,open(p,'w'))" out/scene_show$S $2
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; "$B" -b -P blender_render.py -- out/scene_show$S out/preview/lp ${4:-560} $2 > out/lp/r.log 2>&1
python - $V <<'P'
import sys, math
from PIL import Image
v=sys.argv[1:]; n=min(5,len(v)); s=2000//n; S=Image.new('RGB',(s*n,s*math.ceil(len(v)/n)),(90,96,104))
for i,f in enumerate(v): a=Image.open('out/preview/lp/%s.png'%f).resize((s,s),Image.LANCZOS); S.paste(a,(s*(i%n),s*(i//n)),a)
S.save('out/lp/look.png')
P
