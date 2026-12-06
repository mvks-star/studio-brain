# Crop Bespoke (Studs default) sheet pieces to attach to the image generator.
import sys, os
from PIL import Image
src = sys.argv[1]; out = sys.argv[2]
im = Image.open(src).convert("RGB")
boxes = {
  "bespoke-daily-rewards": (518, 445, 1201, 875),
  "bespoke-quests": (17, 910, 759, 1309),
  "bespoke-invite": (17, 445, 490, 644),
  "bespoke-confirm-row": (17, 3192, 1602, 3458),
  "bespoke-voting-purple": (1047, 1375, 1736, 1775),
}
for k, b in boxes.items():
    im.crop(b).save(os.path.join(out, k + ".png"))
    print(k, im.crop(b).size)
