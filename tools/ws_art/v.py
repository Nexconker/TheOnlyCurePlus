import sys; from PIL import Image
n=sys.argv[1:]; o=Image.new('RGB',(1290,365*((len(n)+1)//2)))
for i,k in enumerate(n): im=Image.open('out/ws36/%s.png'%k).convert('RGB'); im.thumbnail((640,640)); o.paste(im,(i%2*645,i//2*365))
o.save('out/ws36/_v.png')
