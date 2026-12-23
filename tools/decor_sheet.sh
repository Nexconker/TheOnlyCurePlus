python make_decor_decals.py && python export_decor_test.py | tail -1; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
set -- $(python -c "
import json;k=list(json.load(open('out/scene_decor/tomb_jobs.json')));print(','.join(k[:6]),','.join(k[6:12]),','.join(k[12:]))")
for j in $1 $2 $3; do "$B" -b -P blender_render.py -- out/scene_decor out/renders_decor 560 $j >/dev/null 2>&1 & done; wait
python - <<'E'
from PIL import Image,ImageDraw; import glob,os
fs=sorted(glob.glob("out/renders_decor/d_*.png")); W=Image.new("RGB",(6*330,3*350),(30,30,34)); d=ImageDraw.Draw(W)
for i,f in enumerate(fs):
    im=Image.open(f).convert("RGBA"); s=min(im.size); im=im.crop(((im.width-s)//2,(im.height-s)//2,(im.width+s)//2,(im.height+s)//2)).resize((330,330)); W.paste(im,((i%6)*330,(i//6)*350+18),im); d.text(((i%6)*330+4,(i//6)*350+3),os.path.basename(f),fill=(255,255,255))
W.save("out/decor_test.png")
E
