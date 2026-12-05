import sys
from PIL import Image
im = Image.open(sys.argv[1]).convert("RGB")
print("viewport capture", im.size)
im.crop((0, 0, 700, 64)).save(sys.argv[2])
