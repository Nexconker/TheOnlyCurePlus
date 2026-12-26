# piernas nuevas en la carpeta de pruebas + lamina: bash legs_stage.sh [M|F]  -> out/lp/legs_M.png
X=${1:-M}; ST="$(cygpath -w "$PWD/out/lp/media")"; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
rm -rf out/lp/jL$X; python lowpoly_legs.py out/lp/jL$X _R_$X > out/lp/l_$X.log && python make_lowpoly_tex.py "$ST" >/dev/null && python blender_to_x.py out/lp/jL$X "$ST" | tail -1 || exit 1
S=$([ $X = F ] && echo _F); TOC_SEX=$X python export_leg_showcase.py "$ST" | tail -1; D=out/lp/legs_r$X; rm -rf $D; mkdir -p $D
for i in 0 1 2 3; do J=$(python -c "import json;print(','.join([k for k in json.load(open('out/scene_legs$S/tomb_jobs.json')) if 'walk2' not in k][$i::4]),end='')"); "$B" -b -P blender_render.py -- out/scene_legs$S $D 620 $J >/dev/null 2>&1 & done; wait
python - $X <<'P'
import sys
from PIL import Image
X=sys.argv[1]; T=["pegLeg","mechLeg","medicalLeg","cyberLeg"]; L=["Ankle","Calf","Thigh"]; S=Image.new("RGB",(6*330,4*440),(90,96,104))
for i,t in enumerate(T):
    for j,l in enumerate(L):
        for k,p in enumerate(("cl_lg_%s_%s_rest","lg_%s_%s_walk")):
            a=Image.open("out/lp/legs_r%s/"%X+p%(t,l)+".png").convert("RGBA"); w=a.width; a=a.crop((int(w*.14),0,int(w*.89),a.height)).resize((330,440)); S.paste(a,((j*2+k)*330,i*440),a)
S.save("out/lp/legs_%s.png"%X)
P
