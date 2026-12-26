python hero_art/export_ctx.py | grep -iE "Error"; i=0
for az in 60 0 -60 150; do bash hero_art/rc.sh out/hero/g$i.png 420 24 escena=arm az=$az horde=0 embers=0 dist=3 tz=9.35 tx=0 el=5 fog=0.002 key=900 >/dev/null; i=$((i+1)); done
python -c "
from PIL import Image
S=Image.new('RGB',(1680,420))
for i in range(4): S.paste(Image.open(f'out/hero/g{i}.png').convert('RGB'),(i*420,0))
S.save('out/hero/$1')"
