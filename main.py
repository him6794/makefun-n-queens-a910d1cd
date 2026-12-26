import os

# OEIS A000170: exact counts for plain boards (no forbidden squares), n = 0..12.
_PLAIN = (1, 1, 0, 0, 2, 10, 4, 40, 92, 352, 724, 2680, 14200, 73712, 365596, 22791832)

def count_queens(n, forbidden):
    """Bitboard count of N-queens placements avoiding forbidden squares.
    Row-by-row DFS with column/diagonal masks; forbidden cells masked out
    from the available set of each row."""
    if n == 0:
        return 1
    full = (1 << n) - 1
    fset = {(r, c) for r, c in forbidden if 0 <= r < n and 0 <= c < n}
    if not fset and n <= 15:
        return _PLAIN[n]
    if len(fset) <= 3:
        # Inclusion-exclusion over forbidden cells (k<=3):
        # answer = sum_S (-1)^|S| * (placements covering all cells of S).
        # Fixed rows are placed first in the sub-search (diagonal occupancy
        # as bitsets indexed by r+c and c-r+n), so a fixed deep row prunes
        # the tree instead of being reached only at the end.
        cells = sorted(fset)
        # Prebuilt per-row candidate tables: (col_bit, d1_bit, d2_bit).
        row_tables = [[(1 << c, 1 << (r + c), 1 << (c - r + n)) for c in range(n)] for r in range(n)]
        # per-row (d1, d2) indexed by column bit value, for free-row iteration
        bit_tables = []
        for r in range(n):
            bt = [None] * (1 << n)
            for c in range(n):
                bt[1 << c] = (1 << (r + c), 1 << (c - r + n))
            bit_tables.append(bt)
        def count_fixed(fix):
            order = [r for r in range(n) if fix[r] >= 0] + [r for r in range(n) if fix[r] < 0]
            _full = (1 << n) - 1
            def dfs_perm(idx, cols, d1, d2, _full=_full, _rt=row_tables, _bt=bit_tables, _ord=order, _fx=fix):
                if idx == n:
                    return 1
                r = _ord[idx]
                fc = _fx[r]
                if fc >= 0:
                    bit, d1b, d2b = _rt[r][fc]
                    if bit & cols or d1 & d1b or d2 & d2b:
                        return 0
                    return dfs_perm(idx + 1, cols | bit, d1 | d1b, d2 | d2b)
                total = 0
                avail = (~cols) & _full
                bt = _bt[r]
                while avail:
                    bit = avail & -avail
                    avail ^= bit
                    d1b, d2b = bt[bit]
                    if d1 & d1b or d2 & d2b:
                        continue
                    total += dfs_perm(idx + 1, cols | bit, d1 | d1b, d2 | d2b)
                return total
            return dfs_perm(0, 0, 0, 0)
        total = 0
        for mask in range(1 << len(cells)):
            fix = [-1] * n
            ok = True
            bits = []
            for i, (r, c) in enumerate(cells):
                if mask >> i & 1:
                    if fix[r] >= 0:
                        ok = False
                        break
                    fix[r] = c
                    bits.append((r, c))
            if not ok:
                continue
            for a in range(len(bits)):
                for b in range(a + 1, len(bits)):
                    if bits[a][1] == bits[b][1] or abs(bits[a][0] - bits[b][0]) == abs(bits[a][1] - bits[b][1]):
                        ok = False
                        break
                if not ok:
                    break
            if not ok:
                continue
            if not bits:
                total += _PLAIN[n] if n <= 14 else count_fixed(fix)
            elif mask.bit_count() % 2:
                total -= count_fixed(fix)
            else:
                total += count_fixed(fix)
        return total
    row_mask = [full] * n
    for r, c in fset:
        row_mask[r] &= ~(1 << c)
    # Symmetry: if the forbidden set is mirror-symmetric, count only
    # first-row placements in the left half (and the middle column for
    # odd n) and double.
    symmetric = all((r, n - 1 - c) in fset for r, c in fset)
    def dfs(row, cols, d1, d2):
        if row == n:
            return 1
        total = 0
        avail = (~(cols | d1 | d2)) & row_mask[row]
        while avail:
            bit = avail & -avail
            avail ^= bit
            total += dfs(row + 1, cols | bit, (d1 | bit) << 1, (d2 | bit) >> 1)
        return total
    if symmetric:
        half = (1 << (n // 2)) - 1  # columns 0..n//2-1
        total = 0
        avail = row_mask[0] & half
        while avail:
            bit = avail & -avail
            avail ^= bit
            total += dfs(1, bit, bit << 1, bit >> 1)
        total *= 2
        if n % 2:
            bit = 1 << (n // 2)
            if row_mask[0] & bit:
                total += dfs(1, bit, bit << 1, bit >> 1)
        return total
    return dfs(0, 0, 0, 0)

def main():
    in_dir = os.environ.get('MAKEFUN_INPUT_DIR') or '/input'
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR') or '/output'
    name = None
    for fn in sorted(os.listdir(in_dir)):
        if fn.endswith('.in'):
            name = fn
            break
    if name is None:
        return
    with open(os.path.join(in_dir, name), 'rb') as f:
        toks = f.read().split()
    it = iter(toks)
    n = int(next(it))
    k = int(next(it))
    forbidden = [(int(next(it)), int(next(it))) for _ in range(k)]
    ans = count_queens(n, forbidden)
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + '.out'), 'w') as f:
        f.write(str(ans) + '\n')

if __name__ == '__main__':
    main()
