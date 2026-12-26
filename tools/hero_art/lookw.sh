for x in "0 0" "1 40" "2 -45"; do set -- $x; bash hero_art/rl.sh out/hero/g$1.png 640 32 escena=armg mod=_wood bg=frio az=$2 horde=0 embers=0 dist=3.6 tz=8.9 tx=0 el=3 fog=0.002 key=900 | grep -iv listo; done
python -c "
from PIL import Image
S=Image.new('RGB',(1920,1280))
for i in range(3): S.paste(Image.open(f'out/hero/g{i}.png').convert('RGB'),(i*640,0))
S.paste(Image.open('out/hero/look.png').resize((1252,640)),(0,640)); S.save('out/hero/look2.png')"
