# bash act_gif.sh run|swing ALTO/ANCHO  -> out/lp/<modo>.gif
m=$1; export TOC_MEDIA="$(cygpath -w "$PWD/out/lp/media")" TOC_FLAT=1; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; rm -rf out/scene_$m out/preview/$m; python export_action_scene.py out/scene_$m $m > out/lp/x_$m.log 2>&1
for k in 0 1; do L=$(python -c "import json,sys;print(','.join(list(json.load(open('out/scene_$m/tomb_jobs.json')))[$k::2]),end='')"); TOC_ASPECT=$2 "$B" -b -P blender_render.py -- out/scene_$m out/preview/$m 1100 "$L" > out/lp/r_$m$k.log 2>&1 & done; wait
python - $m <<'P'
import glob,sys,numpy as np
from PIL import Image
m=sys.argv[1]; F=[]
for f in sorted(glob.glob('out/preview/%s/%s_*.png'%(m,m))): a=Image.open(f).convert('RGBA'); S=Image.new('RGB',a.size,(90,96,104)); S.paste(a,(0,0),a); F.append(S)
d=np.max([np.abs(np.asarray(x,int)-np.array((90,96,104))).sum(-1) for x in F],0)>12; y,x=np.nonzero(d); F=[q.crop((x.min(),y.min(),x.max()+1,y.max()+1)) for q in F]; print(m,len(F),F[0].size)
F[0].save('out/lp/%s.gif'%m,save_all=True,append_images=F[1:],duration=45 if m=='run' else 60,loop=0); k=[F[i] for i in (len(F)//6,len(F)//2,len(F)-3)]; T=Image.new('RGB',(k[0].width,k[0].height*3)); [T.paste(q,(0,i*q.height)) for i,q in enumerate(k)]; T.save('out/lp/%s_chk.png'%m)
P
