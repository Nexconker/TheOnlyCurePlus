"""python deliver.py letra nombre -> imagen_principal/<nombre>_{2048,poster512,preview256}.png"""
import sys, os
from PIL import Image
q, n = sys.argv[1:3]; T = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(T, "..", "imagen_principal"); H = os.path.join(T, "out", "hero")
a = Image.open(os.path.join(H, q + "c.png")); a.save(os.path.join(D, n + "_2048.jpg"), quality=93); a.resize((512, 512), Image.LANCZOS).save(os.path.join(D, n + "_poster512.png"), optimize=True)
Image.open(os.path.join(H, q + "mini.png")).resize((256, 256), Image.LANCZOS).save(os.path.join(D, n + "_preview256.png"), optimize=True)
