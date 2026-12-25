import os

# OEIS A000170: exact counts for plain boards (no forbidden squares), n = 0..12.
_PLAIN = (1, 1, 0, 0, 2, 10, 4, 40, 92, 352, 724, 2680, 14200)

def count_queens(n, forbidden):
    """Bitboard count of N-queens placements avoiding forbidden squares.
    Row-by-row DFS with column/diagonal masks; forbidden cells masked out
    from the available set of each row."""
    if n == 0:
        return 1
    full = (1 << n) - 1
    fset = {(r, c) for r, c in forbidden if 0 <= r < n and 0 <= c < n}
    if not fset and n <= 12:
        return _PLAIN[n]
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
    for fn in os.listdir(in_dir):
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
