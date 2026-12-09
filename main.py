import os

FULL = 0x1FF
POP = [i.bit_count() for i in range(512)]
BIT = [0] + [1 << (i - 1) for i in range(1, 10)]
DIG = {1 << i: i + 1 for i in range(9)}
IDX_R = [i // 9 for i in range(81)]
IDX_C = [i % 9 for i in range(81)]
IDX_B = [(i // 27) * 3 + (i % 9) // 3 for i in range(81)]


def solve(p, _R=IDX_R, _C=IDX_C, _B=IDX_B, _P=POP, _F=FULL, _BIT=BIT, _DIG=DIG):
    rows = [0] * 9
    cols = [0] * 9
    box = [0] * 9
    grid = [0] * 81
    for i in range(81):
        c = p[i]
        if c != 46:
            b = _BIT[c - 48]
            r = _R[i]
            c9 = _C[i]
            k = _B[i]
            if rows[r] & b or cols[c9] & b or box[k] & b:
                return None
            rows[r] |= b
            cols[c9] |= b
            box[k] |= b
            grid[i] = c - 48

    def bt(_g=grid, _rw=rows, _cl=cols, _bx=box):
        best = -1
        bestmask = 0
        bestcnt = 10
        for i in range(81):
            if _g[i] == 0:
                r = _R[i]
                c9 = _C[i]
                k = _B[i]
                m = _F & ~(_rw[r] | _cl[c9] | _bx[k])
                n = _P[m]
                if n == 0:
                    return False
                if n < bestcnt:
                    bestcnt = n
                    best = i
                    bestmask = m
                    if n == 1:
                        break
        if best < 0:
            return True
        r = _R[best]
        c9 = _C[best]
        k = _B[best]
        m = bestmask
        while m:
            b = m & -m
            m ^= b
            _g[best] = _DIG[b]
            _rw[r] |= b
            _cl[c9] |= b
            _bx[k] |= b
            if bt():
                return True
            _rw[r] ^= b
            _cl[c9] ^= b
            _bx[k] ^= b
            _g[best] = 0
        return False

    if not bt():
        return None
    out = bytearray(81)
    for i in range(81):
        out[i] = 48 + grid[i]
    return bytes(out)


def main():
    name = next(f for f in os.listdir("/input") if f.endswith(".in"))
    with open("/input/" + name, "rb") as fh:
        data = fh.read().split()
    t = int(data[0])
    out = bytearray()
    for i in range(1, t + 1):
        out += solve(data[i]) + b"\n"
    with open("/output/" + name[:-3] + ".out", "wb") as fh:
        fh.write(out)


if __name__ == "__main__":
    main()
