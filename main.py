import os
import sys

# Futoshiki solver: bitmask domains, queue-driven propagation
# (singleton elimination in rows/columns, hidden singles per row/column,
# and inequality bound trimming through empty cells), branching on the
# cell with fewest remaining values (MRV).

TABLES = {}
# Domain masks only ever hold bits 1..8, so popcount/min/max are table lookups.
POPCOUNT = [bin(i).count("1") for i in range(512)]
MINV = [(i & -i).bit_length() - 1 if i else 0 for i in range(512)]
MAXV = [i.bit_length() - 1 for i in range(512)]


def tables_for(n):
    tab = TABLES.get(n)
    if tab is None:
        full = (1 << (n + 1)) - 2  # bits 1..n
        lt_mask = [((1 << v) - 2) & full for v in range(n + 2)]  # values < v
        gt_mask = [full ^ ((1 << (v + 1)) - 2) for v in range(n + 2)]  # values > v
        peers = []
        for r in range(n):
            for c in range(n):
                ps = [r * n + cc for cc in range(n) if cc != c]
                ps += [rr * n + c for rr in range(n) if rr != r]
                peers.append(tuple(ps))
        units = [tuple(r * n + c for c in range(n)) for r in range(n)]
        units += [tuple(r * n + c for r in range(n)) for c in range(n)]
        cell_units = [(r, n + c) for r in range(n) for c in range(n)]
        tab = (full, lt_mask, gt_mask, peers, units, cell_units)
        TABLES[n] = tab
    return tab


def solve(n, grid, cons):
    """grid: list of n*n ints (0 = empty). cons: list of (a, b) with grid[a] < grid[b].
    Returns list of n*n ints, or None if no solution."""
    nn = n * n
    full, lt_mask, gt_mask, peers, units, cell_units = tables_for(n)
    greater = [[] for _ in range(nn)]  # greater[a]: cells b with a < b
    lesser = [[] for _ in range(nn)]   # lesser[b]: cells a with a < b
    for a, b in cons:
        greater[a].append(b)
        lesser[b].append(a)
    degree = [len(greater[i]) + len(lesser[i]) for i in range(nn)]

    dom0 = [full] * nn
    seeds = []
    seen = bytearray(nn)
    for i, v in enumerate(grid):
        if v:
            dom0[i] = 1 << v
            seeds.append(i)
            seen[i] = 1
    for a, b in cons:
        if not seen[a]:
            seen[a] = 1
            seeds.append(a)
        if not seen[b]:
            seen[b] = 1
            seeds.append(b)

    def propagate(dom, queue, dirty_all=False):
        inq = bytearray(nn)
        for x in queue:
            inq[x] = 1
        dirty = bytearray(2 * n)
        dirty_list = list(range(2 * n)) if dirty_all else []
        for u in dirty_list:
            dirty[u] = 1
        while True:
            while queue:
                x = queue.pop()
                inq[x] = 0
                dx = dom[x]
                if dx == 0:
                    return False
                ru, cu = cell_units[x]
                if not dirty[ru]:
                    dirty[ru] = 1
                    dirty_list.append(ru)
                if not dirty[cu]:
                    dirty[cu] = 1
                    dirty_list.append(cu)
                if dx & (dx - 1) == 0:  # singleton: remove from row/column peers
                    for p in peers[x]:
                        if dom[p] & dx:
                            nd = dom[p] & ~dx
                            if nd == 0:
                                return False
                            dom[p] = nd
                            if not inq[p]:
                                inq[p] = 1
                                queue.append(p)
                if greater[x] or lesser[x]:
                    mn = MINV[dx]
                    mx = MAXV[dx]
                    gm = gt_mask[mn]
                    for y in greater[x]:  # x < y, so y > min(x)
                        nd = dom[y] & gm
                        if nd != dom[y]:
                            if nd == 0:
                                return False
                            dom[y] = nd
                            if not inq[y]:
                                inq[y] = 1
                                queue.append(y)
                    lm = lt_mask[mx]
                    for y in lesser[x]:  # y < x, so y < max(x)
                        nd = dom[y] & lm
                        if nd != dom[y]:
                            if nd == 0:
                                return False
                            dom[y] = nd
                            if not inq[y]:
                                inq[y] = 1
                                queue.append(y)
            if not dirty_list:
                return True
            # Hidden singles: a value that fits in only one cell of a
            # row/column must go there. once/twice bit tricks find them.
            todo = dirty_list[:]
            dirty_list.clear()
            for u in todo:
                dirty[u] = 0
            found = False
            for u in todo:
                unit = units[u]
                once = 0
                twice = 0
                for cell in unit:
                    d = dom[cell]
                    twice |= once & d
                    once |= d
                if once != full:
                    return False
                singles = once & ~twice
                while singles:
                    bit = singles & -singles
                    singles ^= bit
                    for cell in unit:
                        if dom[cell] & bit:
                            if dom[cell] != bit:
                                dom[cell] = bit
                                found = True
                                if not inq[cell]:
                                    inq[cell] = 1
                                    queue.append(cell)
                            break
            if not found:
                return True

    def search(dom):
        # pick MRV cell, tie-break on inequality degree
        best = -1
        best_cnt = n + 1
        best_deg = -1
        for i in range(nn):
            d = dom[i]
            cnt = POPCOUNT[d]
            if 1 < cnt < best_cnt or (cnt == best_cnt and degree[i] > best_deg):
                best = i
                best_cnt = cnt
                best_deg = degree[i]
                if cnt == 2 and best_deg >= 4:
                    break
        if best < 0:
            return dom
        d = dom[best]
        while d:
            bit = d & -d
            d ^= bit
            child = dom[:]
            child[best] = bit
            if propagate(child, [best]):
                res = search(child)
                if res is not None:
                    return res
        return None

    if not propagate(dom0, seeds, dirty_all=True):
        return None
    solved = search(dom0)
    if solved is None:
        return None
    return [MAXV[d] for d in solved]


def run(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    pos = 1
    out_lines = []
    for _ in range(nums[0]):
        n, k = nums[pos], nums[pos + 1]
        pos += 2
        grid = nums[pos:pos + n * n]
        pos += n * n
        cons = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            cons.append((r1 * n + c1, r2 * n + c2))
        sol = solve(n, grid, cons)
        if sol is None:
            sol = grid
        for r in range(n):
            out_lines.append(" ".join(map(str, sol[r * n:(r + 1) * n])))
    return ("\n".join(out_lines) + "\n").encode()


def main():
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    names = [x for x in names if x.endswith(".in")] or names
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as f:
            data = f.read()
        result = run(data)
        out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
        os.makedirs("/output", exist_ok=True)
        with open("/output/" + out_name, "wb") as f:
            f.write(result)
    else:
        sys.stdout.buffer.write(run(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
