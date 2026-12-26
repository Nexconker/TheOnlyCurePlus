X=$1; ST="$(cygpath -w "$PWD/out/lp/media")"; S=$([ $X = F ] && echo _F); B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; D=out/lp/real_r$X; rm -rf $D; mkdir -p $D; python export_leg_real.py "$ST" $X | tail -2
for i in 0 1 2; do J=$(python -c "import json;print(','.join(list(json.load(open('out/scene_real$S/tomb_jobs.json')))[$i::3]),end='')"); "$B" -b -P blender_render.py -- out/scene_real$S $D 480 $J >/dev/null 2>&1 & done; wait
python - $X <<'P'
import sys
from PIL import Image, ImageDraw
X=sys.argv[1]; T=["pegLeg","mechLeg","medicalLeg","cyberLeg"]; C=[(l,m,p) for l in ("CalfL","ThighL","ThighS") for p in ("rest","walk") for m in ("antes","despues")]; w,h=165,330; S=Image.new("RGB",(len(C)*w,4*h+18),(90,96,104)); d=ImageDraw.Draw(S)
for j,(l,m,p) in enumerate(C):
    d.text((j*w+6,3),"%s %s %s"%(l,p,m),fill="white")
    for i,t in enumerate(T): a=Image.open("out/lp/real_r%s/r_%s_%s_%s_%s.png"%(X,t,l,m,p)).convert("RGBA"); k=a.height*.5; a=a.crop((int(a.width/2-k/2),0,int(a.width/2+k/2),a.height)).resize((w,h)); S.paste(a,(j*w,i*h+18),a)
S.save("out/lp/legs_real_%s.png"%X)
P
