# primeros planos: bash legs_close.sh M|F knee|foot  -> out/lp/close_<que>_<sexo>.png
X=$1; W=$2; S=$([ $X = F ] && echo _F); B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; D=out/lp/close_$W$X; rm -rf $D; mkdir -p $D
python - $X $W $S <<'P'
import json,sys
X,W=sys.argv[1:3]; S=sys.argv[3] if len(sys.argv)>3 else ""; p="out/scene_legs%s/tomb_jobs.json"%S; J=json.load(open(p)); J={k:v for k,v in J.items() if not k.startswith("z")}
for t in ("pegLeg","mechLeg","medicalLeg","cyberLeg"):
    if W=="knee": V=[("Calf","rest",265),("Calf","rest",20),("Calf","walk",290),("Thigh","rest",265),("Thigh","rest",200),("Thigh","walk",290)]
    else: V=[("Calf","rest",235),("Calf","rest",280),("Calf","rest",20),("Ankle","rest",235),("Ankle","rest",330),("Ankle","rest",160)]
    for i,(l,q,az) in enumerate(V): n="lg_%s_%s_%s"%(t,l,q); f=J[n][2]; f=[f[0],f[1],f[2]+(.9+(.35 if l=="Thigh" else 0) if W=="knee" else -1.05)]; J["z%s_%s_%d"%(W,t,i)]=[n,az,f,3.2 if W=="knee" else 2.5,8 if W=="knee" else 20]
json.dump(J,open(p,"w"))
P
for i in 0 1 2 3; do J=$(python -c "import json;print(','.join([k for k in json.load(open('out/scene_legs$S/tomb_jobs.json')) if k.startswith('z$W')][$i::4]),end='')"); "$B" -b -P blender_render.py -- out/scene_legs$S $D 420 $J >/dev/null 2>&1 & done; wait
python - $X $W <<'P'
import sys
from PIL import Image
X,W=sys.argv[1:3]; S=Image.new("RGB",(6*340,4*340),(90,96,104))
for i,t in enumerate(("pegLeg","mechLeg","medicalLeg","cyberLeg")):
    for j in range(6): a=Image.open("out/lp/close_%s%s/z%s_%s_%d.png"%(W,X,W,t,j)).convert("RGBA"); s=min(a.size); a=a.crop(((a.width-s)//2,(a.height-s)//2,(a.width+s)//2,(a.height+s)//2)).resize((340,340)); S.paste(a,(j*340,i*340),a)
S.save("out/lp/close_%s_%s.png"%(W,X))
P
