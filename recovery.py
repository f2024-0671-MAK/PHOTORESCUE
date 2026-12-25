"""Lost Photo Recovery Using Invertible Matrices - the linear algebra.

A photo's bytes are grouped into columns of 4 (matrix D).
Encoding:  P = G D (mod 257), G is 6x4, each row of P is one "piece".
Recovery:  take any 4 rows of G (matrix S), then D = S^-1 P (mod 257).
"""
import numpy as np

P = 257          # prime, so every non-zero number has an inverse; bytes 0..255 fit
N, K = 6, 4      # make 6 pieces, any 4 rebuild the photo


def generator():
    """6x4 Vandermonde matrix: row for x is [1, x, x^2, x^3]."""
    return [[pow(x, j, P) for j in range(K)] for x in range(1, N + 1)]


def row_reduce(M):
    """Gauss-Jordan elimination mod P. Returns (reduced matrix, rank)."""
    M = [row[:] for row in M]
    r = 0
    for c in range(len(M[0])):
        pivot = next((i for i in range(r, len(M)) if M[i][c] % P), None)
        if pivot is None:
            continue
        M[r], M[pivot] = M[pivot], M[r]
        inv = pow(M[r][c], -1, P)
        M[r] = [v * inv % P for v in M[r]]
        for i in range(len(M)):
            if i != r and M[i][c]:
                M[i] = [(a - M[i][c] * b) % P for a, b in zip(M[i], M[r])]
        r += 1
        if r == len(M):
            break
    return M, r


def inverse(S):
    """Row reduce [S | I] to [I | S^-1]."""
    n = len(S)
    aug = [row + [int(i == j) for j in range(n)] for i, row in enumerate(S)]
    R, _ = row_reduce(aug)
    if any(R[i][j] != int(i == j) for i in range(n) for j in range(n)):
        raise ValueError("Matrix is not invertible")
    return [row[n:] for row in R]


def encode(data):
    """bytes -> list of 6 pieces (numpy arrays of values 0..256)."""
    padded = data + bytes(-len(data) % K)
    D = np.frombuffer(padded, dtype=np.uint8).reshape(-1, K).T.astype(np.int64)
    return list((np.array(generator()) @ D % P).astype(np.uint16))


def decode(pieces, length):
    """pieces = {piece number 0..5: array}. Needs at least 4 of them."""
    if len(pieces) < K:
        raise ValueError(f"Need at least {K} pieces, only {len(pieces)} left")
    chosen = sorted(pieces)[:K]
    S = [generator()[i] for i in chosen]
    Y = np.array([pieces[i] for i in chosen], dtype=np.int64)
    D = np.array(inverse(S)) @ Y % P
    return D.T.astype(np.uint8).tobytes()[:length]
