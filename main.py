import os

def count_queens(n, forbidden):
    """Bitboard count of N-queens placements avoiding forbidden squares.
    Row-by-row DFS with column/diagonal masks; forbidden cells masked out
    from the available set of each row."""
    if n == 0:
        return 1
    full = (1 << n) - 1
    row_mask = [full] * n
    for r, c in forbidden:
        if 0 <= r < n and 0 <= c < n:
            row_mask[r] &= ~(1 << c)
    # If some row has no available cell, count is 0 (caught by search too).
    total = 0
    def dfs(row, cols, d1, d2):
        nonlocal total
        if row == n:
            total += 1
            return
        avail = (~(cols | d1 | d2)) & row_mask[row] & full
        while avail:
            bit = avail & -avail
            avail ^= bit
            dfs(row + 1, cols | bit, (d1 | bit) << 1, (d2 | bit) >> 1)
    dfs(0, 0, 0, 0)
    return total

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
