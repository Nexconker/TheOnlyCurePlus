T=${1:-z}; python export_thigh_zoom.py $T >/dev/null; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
set -- $(python -c "
import json;k=list(json.load(open('out/scene_thigh/tomb_jobs.json')));print(*[','.join(k[i::3]) for i in range(3)])")
for j in $1 $2 $3; do "$B" -b -P blender_render.py -- out/scene_thigh out/renders_thigh 420 $j >/dev/null 2>&1 & done; wait
python - <<'E'
from PIL import Image,ImageDraw; import json
k=list(json.load(open("out/scene_thigh/tomb_jobs.json"))); W=Image.new("RGB",(6*330,2*440),(60,60,66)); d=ImageDraw.Draw(W)
for i,n in enumerate(k):
    im=Image.open("out/renders_thigh/%s.png"%n).convert("RGBA"); im=im.resize((int(im.width*420/im.height),420)); x=max(0,(im.width-330)//2); im=im.crop((x,0,x+330,420)); W.paste(im,((i%6)*330,(i//6)*440+18),im); d.text(((i%6)*330+4,(i//6)*440+3),n,fill=(255,255,255))
W.save("out/thigh_zoom.png")
E
