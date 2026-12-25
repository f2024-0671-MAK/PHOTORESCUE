# PhotoRescue: Recovering Deleted Image Pieces Using Invertible Matrices

Splits a photo into 6 pieces. Any 4 pieces rebuild the photo exactly, so any 2 can be lost.
Maths: Y = G D (mod 257) to encode, D = S^-1 Y_S (mod 257) to recover.

## Setup
    pip install -r requirements.txt

## Demo
    python photorescue.py encode sample_photo.png pieces
    (delete any 2 of the piece_*.npy files)
    python photorescue.py recover pieces recovered.png

## Tests (all must say PASS)
    python test_recovery.py
    python test_photorescue.py

## Files
- recovery.py        linear algebra (generator matrix, Gauss-Jordan mod 257, encode, decode)
- photorescue.py     command-line tool for real photos
- test_recovery.py   all 15 deletions on random/black/white/tiny/large data, rank check
- test_photorescue.py all 15 deletions on a real PNG, pixel by pixel
