A=$(python -c "import json;print(json.load(open('out/hero/scene/ctx_armg_bones.json'))['_az'])")
for x in "0 0" "1 40" "2 -45"; do set -- $x; bash hero_art/rg.sh out/hero/g$1.png 640 32 escena=armg az=$(python -c "print($A+$2)") horde=0 embers=0 dist=2.6 tz=9.35 tx=0 el=3 fog=0.002 key=900 | grep -iv listo; done
python -c "
from PIL import Image
S=Image.new('RGB',(1920,1280))
for i in range(3): S.paste(Image.open(f'out/hero/g{i}.png').convert('RGB'),(i*640,0))
S.paste(Image.open('out/hero/look.png').resize((1252,640)),(0,640)); S.save('out/hero/look2.png')"
