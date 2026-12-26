S=$1; N=$2; shift 2
bash hero_art/rl.sh out/hero/low3.png $S $N escena=armg mod=_wood bg=frio "$@" | grep -v LISTO & bash hero_art/rl.sh out/hero/low3_matte.png $S 32 escena=armg mod=_wood bg=frio matte=1 "$@" | grep -v LISTO; wait
python hero_art/compose.py B out/hero/low3.png out/hero/low3_matte.png out/hero/low3c.png sh=.58 acc=150,222,216; python hero_art/compose.py B out/hero/low3.png out/hero/low3_matte.png out/hero/low3mini.png sh=.58 acc=150,222,216 mini
python -c "
from PIL import Image
a=Image.open('out/hero/low3c.png'); n=a.width; S=Image.new('RGB',(1956,1000),(27,40,56)); S.paste(a.resize((1000,1000),Image.LANCZOS),(0,0)); S.paste(a.crop((int(n*.25),int(n*.22),int(n*.6),int(n*.57))).resize((700,700),Image.LANCZOS),(1000,0)); S.paste(Image.open('out/hero/low3mini.png').resize((256,256),Image.LANCZOS),(1700,0)); S.save('out/hero/look.png')"
