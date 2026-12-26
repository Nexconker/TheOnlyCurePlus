B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; D=out/lp/walk_r; rm -rf $D; mkdir -p $D; python export_leg_walk.py "$(cygpath -w "$PWD/out/lp/media")" ${1:-Bob_Walk} 14 | tail -1
for i in 0 1 2 3; do J=$(python -c "import json;print(','.join(list(json.load(open('out/scene_walk/tomb_jobs.json')))[$i::4]),end='')"); "$B" -b -P blender_render.py -- "$(cygpath -m "$PWD/out/scene_walk")" $D 420 $J >/dev/null 2>&1 & done; wait
python - <<'P'
from PIL import Image
fr=[]
for i in range(14):
    S=Image.new("RGB",(1000,420),(90,96,104))
    for n in range(4): a=Image.open("out/lp/walk_r/w%d_%02d.png"%(n,i)).convert("RGBA"); k=int(a.height*250/420); a=a.crop((a.width//2-k//2,0,a.width//2+k//2,a.height)).resize((250,420)); S.paste(a,(n*250,0),a)
    fr.append(S)
fr[0].save("out/lp/legs_walk.gif",save_all=True,append_images=fr[1:],duration=75,loop=0); T=Image.new("RGB",(1000,1260))
for k,i in enumerate((0,4,9)): T.paste(fr[i],(0,k*420))
T.save("out/lp/legs_walk_chk.png")
P
