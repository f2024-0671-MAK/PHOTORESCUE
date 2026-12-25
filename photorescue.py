"""PhotoRescue: Recovering Deleted Image Pieces Using Invertible Matrices

Usage:
  python photorescue.py encode photo.png pieces_folder
  (delete any 2 files named piece_*.npy from the folder)
  python photorescue.py recover pieces_folder recovered.png
"""
import hashlib
import json
import os
import sys

import numpy as np
from PIL import Image

import recovery as rc


def encode_image(path, folder):
    img = Image.open(path).convert("RGB")
    data = img.tobytes()
    os.makedirs(folder, exist_ok=True)
    for i, piece in enumerate(rc.encode(data)):
        np.save(os.path.join(folder, f"piece_{i + 1}.npy"), piece)
        # preview only: values mod 256 as a grey picture (the photo outline is still visible, so pieces are NOT encrypted)
        side = int(len(piece) ** 0.5)
        noise = (piece[:side * side] % 256).astype(np.uint8).reshape(side, side)
        Image.fromarray(noise).save(os.path.join(folder, f"piece_{i + 1}_preview.png"))
    meta = {"size": img.size, "length": len(data),
            "sha256": hashlib.sha256(data).hexdigest()}
    with open(os.path.join(folder, "meta.json"), "w") as f:
        json.dump(meta, f)
    return meta


def recover_image(folder, out_path):
    with open(os.path.join(folder, "meta.json")) as f:
        meta = json.load(f)
    pieces = {}
    for i in range(rc.N):
        p = os.path.join(folder, f"piece_{i + 1}.npy")
        if os.path.exists(p):
            pieces[i] = np.load(p)
    print(f"Pieces found: {[i + 1 for i in sorted(pieces)]} "
          f"(missing: {[i + 1 for i in range(rc.N) if i not in pieces]})")
    data = rc.decode(pieces, meta["length"])          # raises if fewer than 4
    ok = hashlib.sha256(data).hexdigest() == meta["sha256"]
    Image.frombytes("RGB", tuple(meta["size"]), data).save(out_path)
    print("Recovered photo saved:", out_path)
    print("Identical to original (SHA-256 check):", ok)
    return ok


if __name__ == "__main__":
    try:
        if len(sys.argv) == 4 and sys.argv[1] == "encode":
            m = encode_image(sys.argv[2], sys.argv[3])
            print(f"Done: 6 pieces written to {sys.argv[3]} ({m['size'][0]}x{m['size'][1]} photo).")
            print("Now delete any 2 piece_*.npy files, then run the recover command.")
        elif len(sys.argv) == 4 and sys.argv[1] == "recover":
            sys.exit(0 if recover_image(sys.argv[2], sys.argv[3]) else 1)
        else:
            print(__doc__)
    except (OSError, ValueError) as e:
        print("Error:", e)
        sys.exit(1)
