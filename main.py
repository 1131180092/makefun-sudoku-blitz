"""Batch Sudoku solver.

Reads the single *.in file in /input  (first line T, then T lines of 81 chars,
'1'-'9' or '.' for a blank), writes /output/<same name>.out with T lines of 81
digits, in input order.

Method: bitmask constraint propagation (naked singles) inside a DFS whose
branching cell is the most recently constrained two-candidate cell, falling back
to minimum-remaining-values.  Values are tried high-to-low.
"""
import os
import sys

# ------------------------------------------------------------------ statics
ROW = [i // 9 for i in range(81)]
COL = [i % 9 for i in range(81)]
BOX = [(i // 27) * 3 + (i % 9) // 3 for i in range(81)]
RCB = list(zip(ROW, COL, BOX))

PEERS = []
for _i in range(81):
    _r, _c, _b = ROW[_i], COL[_i], BOX[_i]
    PEERS.append(tuple(_j for _j in range(81) if _j != _i and (
        ROW[_j] == _r or COL[_j] == _c or BOX[_j] == _b)))

POP = [bin(m).count("1") for m in range(512)]
CHARBIT = [0] * 256
for _d in range(9):
    CHARBIT[49 + _d] = 1 << _d
DIGIT = [48] * 512                     # mask -> ASCII byte of the digit
for _m in range(1, 512):
    if _m & (_m - 1) == 0:
        DIGIT[_m] = 48 + _m.bit_length()

FULL = 0x1FF
FIX = bytes.maketrans(b".", b"0")


def parse(line):
    """bytes(81) -> (cand, stack) or None if the givens already contradict."""
    cand = [CHARBIT[c] for c in line]
    rows = [0] * 9
    cols = [0] * 9
    bxs = [0] * 9
    for i, b in enumerate(cand):
        if b:
            r, c, x = RCB[i]
            if rows[r] & b or cols[c] & b or bxs[x] & b:
                return None
            rows[r] |= b
            cols[c] |= b
            bxs[x] |= b
    stack = []
    for i, b in enumerate(cand):
        if not b:
            r, c, x = RCB[i]
            m = FULL ^ (rows[r] | cols[c] | bxs[x])
            if not m:
                return None
            cand[i] = m
            if not m & (m - 1):
                stack.append(i)
    return cand, stack


def propagate(cand, stack, twos, PEERS=PEERS, POP=POP):
    """Assign every single-candidate cell; collect new two-candidate cells."""
    while stack:
        i = stack.pop()
        b = cand[i]
        for p in PEERS[i]:
            cp = cand[p]
            if cp & b:
                cp ^= b
                if not cp:
                    return False
                cand[p] = cp
                if not cp & (cp - 1):
                    stack.append(p)
                elif POP[cp] == 2:
                    twos.append(p)
    return True


def search(cand, twos, PEERS=PEERS, POP=POP, propagate=propagate):
    """Depth-first search; the caller's `cand` receives the solution."""
    bi = -1
    bm = 0
    for i in reversed(twos):            # most recently constrained first
        m = cand[i]
        if POP[m] == 2:
            bi = i
            bm = m
            break
    if bi < 0:                          # otherwise minimum remaining values
        best = 10
        for i in range(81):
            m = cand[i]
            n = POP[m]
            if 1 < n < best:
                if n == 2:
                    bi = i
                    bm = m
                    break
                best = n
                bi = i
                bm = m
        if bi < 0:                      # every cell solved
            return True
    while bm:                           # try candidates high digit first
        b = 1 << (bm.bit_length() - 1)
        bm -= b
        c2 = cand.copy()
        c2[bi] = b
        t2 = []
        if propagate(c2, [bi], t2) and search(c2, t2):
            cand[:] = c2
            return True
    return False


def solve(line):
    st = parse(line)
    if st is None:
        return None
    cand, stack = st
    if not propagate(cand, stack, []):
        return None
    if not search(cand, []):
        return None
    return bytes([DIGIT[m] for m in cand])


def main():
    in_dir = sys.argv[1] if len(sys.argv) > 1 else "/input"
    out_dir = sys.argv[2] if len(sys.argv) > 2 else "/output"
    name = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    if data[:3] == b"\xef\xbb\xbf":          # tolerate a UTF-8 BOM
        data = data[3:]
    toks = data.split()
    t = int(toks[0])
    cache = {}
    out = []
    ap = out.append
    for k in range(1, t + 1):
        p = toks[k]
        s = cache.get(p)
        if s is None:
            s = solve(p)
            if s is None:                       # only for a contradictory input
                s = p.translate(FIX)
            cache[p] = s
        ap(s)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as f:
        f.write(b"\n".join(out))
        f.write(b"\n")


main()
