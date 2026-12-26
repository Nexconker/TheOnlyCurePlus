i=0; for o in 0 45 -45 180; do bash hero_art/ra.sh out/hero/g$i.png 640 32 escena=armg az=$o horde=0 embers=0 dist=${D:-3.2} tz=9.6 tx=0 el=3 fog=0.002 key=1100 fill=500 | grep -v LISTO; i=$((i+1)); done
python -c "
from PIL import Image
S=Image.new('RGB',(1280,1280))
for i in range(4): S.paste(Image.open(f'out/hero/g{i}.png').convert('RGB'),(i%2*640,i//2*640))
S.save('out/hero/look.png')"
