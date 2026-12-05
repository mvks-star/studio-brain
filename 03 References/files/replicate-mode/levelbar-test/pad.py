import sys
import numpy as np
from PIL import Image
a = np.asarray(Image.open(sys.argv[1]).convert("RGB"))
a = np.concatenate([a[:1], a[:1], a, a[-1:], a[-1:]], axis=0)
Image.fromarray(a).save(sys.argv[2])
print(a.shape)
