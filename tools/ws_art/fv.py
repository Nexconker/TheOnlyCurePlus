import glob,sys; from PIL import Image
F=[f for f in sorted(glob.glob("out/ws36/final/*.jpg")) if not sys.argv[1:] or any(f.endswith("_%s.jpg"%a) for a in sys.argv[1:])]; o=Image.new("RGB",(1605,454*((len(F)+1)//2)))
for i,f in enumerate(F): o.paste(Image.open(f).resize((800,450)),(i%2*805,i//2*454))
o.save("out/ws36/_f.png")
