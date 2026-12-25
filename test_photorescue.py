"""End-to-end test with a real image file. Run: python test_photorescue.py"""
import os
import shutil
import tempfile
from itertools import combinations

from PIL import Image, ImageDraw

import photorescue as pr
import recovery as rc

work = tempfile.mkdtemp()
img = Image.new("RGB", (320, 240), "skyblue")
d = ImageDraw.Draw(img)
d.ellipse((220, 30, 280, 90), fill="gold")
d.polygon([(0, 240), (110, 100), (220, 240)], fill="seagreen")
src = os.path.join(work, "photo.png")
img.save(src)

enc = os.path.join(work, "enc")
pr.encode_image(src, enc)
passed = 0
for lost in combinations(range(1, rc.N + 1), 2):
    trial = os.path.join(work, "trial")
    shutil.copytree(enc, trial)
    for i in lost:
        os.remove(os.path.join(trial, f"piece_{i}.npy"))
    out = os.path.join(work, "out.png")
    assert pr.recover_image(trial, out), lost
    assert Image.open(out).tobytes() == img.tobytes(), lost
    shutil.rmtree(trial)
    passed += 1
print(f"PASS  real image: {passed}/15 deletions recovered pixel-for-pixel")

trial = os.path.join(work, "trial3")
shutil.copytree(enc, trial)
for i in (1, 2, 3):
    os.remove(os.path.join(trial, f"piece_{i}.npy"))
try:
    pr.recover_image(trial, os.path.join(work, "x.png"))
    raise AssertionError("should fail with 3 missing")
except ValueError as e:
    print("PASS  3 pieces deleted is refused:", e)
shutil.rmtree(work)
