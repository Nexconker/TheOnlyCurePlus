T=${1:-a}; python export_thigh_test.py $T >/dev/null; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
set -- $(python -c "
import json;k=list(json.load(open('out/scene_thigh/tomb_jobs.json')));print(*[','.join(k[i::3]) for i in range(3)])")
for j in $1 $2 $3; do "$B" -b -P blender_render.py -- out/scene_thigh out/renders_thigh 480 $j >/dev/null 2>&1 & done; wait
python - $T <<'E'
from PIL import Image,ImageDraw; import sys,json
k=[x for t in ("pegLeg","mechLeg","medicalLeg","cyberLeg") for x in ["%s_%s_%s"%(sys.argv[1],t,s) for s in ("Male_180","Male_90","Female_180","Female_0")]]; W=Image.new("RGB",(8*250,2*400),(30,30,34)); d=ImageDraw.Draw(W)
for i,n in enumerate(k):
    im=Image.open("out/renders_thigh/%s.png"%n).convert("RGBA"); w=int(im.height*.66); im=im.crop(((im.width-w)//2,0,(im.width+w)//2,im.height)).resize((250,380)); W.paste(im,((i%8)*250,(i//8)*400+16),im); d.text(((i%8)*250+4,(i//8)*400+2),n,fill=(255,255,255))
W.save("out/thigh_%s.png"%sys.argv[1])
E
