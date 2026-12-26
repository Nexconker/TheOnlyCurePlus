python hero_art/export_grip.py | grep -iE "Error|puntas|^az" | tail -6; A=$(python -c "import json;print(json.load(open('out/hero/scene/ctx_armg_bones.json'))['_az'])"); i=0
for o in 0 50 -60 150; do az=$(python -c "print($A+$o)"); bash hero_art/ra.sh out/hero/g$i.png 560 24 escena=armg az=$az horde=0 embers=0 dist=2.6 tz=9.35 tx=0 el=3 fog=0.002 key=900 >/dev/null; i=$((i+1)); done
python -c "
from PIL import Image
S=Image.new('RGB',(1120,1120))
for i in range(4): S.paste(Image.open(f'out/hero/g{i}.png').convert('RGB'),(i%2*560,i//2*560))
S.save('out/hero/$1')"
