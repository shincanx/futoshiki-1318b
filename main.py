import os

POP = [i.bit_count() for i in range(256)]
LT = [0] * 256
GT = [0] * 256
for _m in range(1, 256):
    LT[_m] = (1 << (_m.bit_length() - 1)) - 1
    GT[_m] = 0xFF ^ ((1 << ((_m & -_m).bit_length())) - 1)
STR = ("1", "2", "3", "4", "5", "6", "7", "8")
_cache = {}


def _layout(n):
    lay = _cache.get(n)
    if lay is None:
        peers = []
        unitbits = []
        for r in range(n):
            for c in range(n):
                peers.append(tuple(
                    [r * n + cc for cc in range(n) if cc != c]
                    + [rr * n + c for rr in range(n) if rr != r]))
                unitbits.append((1 << r) | (1 << (n + c)))
        units = [tuple(r * n + c for c in range(n)) for r in range(n)]
        units += [tuple(r * n + c for r in range(n)) for c in range(n)]
        lay = (peers, units, unitbits)
        _cache[n] = lay
    return lay


def _solve(n, givens, ineq):
    m = n * n
    full = (1 << n) - 1
    peers, units, unitbits = _layout(n)
    smaller = [[] for _ in range(m)]
    greater = [[] for _ in range(m)]
    for a, b in ineq:
        greater[a].append(b)
        smaller[b].append(a)
    deg = [len(smaller[i]) + len(greater[i]) for i in range(m)]
    seen = [0] * m
    gen = 0
    lt_tab = LT
    gt_tab = GT
    pop_tab = POP

    def prop(dom, q, dirty):
        nonlocal gen
        gen += 1
        g = gen
        for i in q:
            seen[i] = g
        head = 0
        while True:
            while head < len(q):
                i = q[head]
                head += 1
                seen[i] = 0
                d = dom[i]
                if d == 0:
                    return False
                if d & (d - 1) == 0:
                    keep = ~d
                    for p in peers[i]:
                        pd = dom[p]
                        if pd & d:
                            nd = pd & keep
                            if nd == 0:
                                return False
                            dom[p] = nd
                            dirty |= unitbits[p]
                            if seen[p] != g:
                                seen[p] = g
                                q.append(p)
                lt = lt_tab[d]
                for s in smaller[i]:
                    sd = dom[s]
                    nd = sd & lt
                    if nd != sd:
                        if nd == 0:
                            return False
                        dom[s] = nd
                        dirty |= unitbits[s]
                        if seen[s] != g:
                            seen[s] = g
                            q.append(s)
                gt = gt_tab[d]
                for gr in greater[i]:
                    gd = dom[gr]
                    nd = gd & gt
                    if nd != gd:
                        if nd == 0:
                            return False
                        dom[gr] = nd
                        dirty |= unitbits[gr]
                        if seen[gr] != g:
                            seen[gr] = g
                            q.append(gr)
            if not dirty:
                return True
            dunits = dirty
            dirty = 0
            while dunits:
                lsb = dunits & -dunits
                u = lsb.bit_length() - 1
                dunits ^= lsb
                once = 0
                twice = 0
                for i in units[u]:
                    d = dom[i]
                    twice |= once & d
                    once |= d
                if once != full:
                    return False
                hs = once & ~twice
                while hs:
                    bit = hs & -hs
                    hs ^= bit
                    for i in units[u]:
                        if dom[i] & bit:
                            if dom[i] != bit:
                                dom[i] = bit
                                dirty |= unitbits[i]
                                if seen[i] != g:
                                    seen[i] = g
                                    q.append(i)
                            break
            if head >= len(q) and not dirty:
                return True

    def search(dom, q, dirty):
        if not prop(dom, q, dirty):
            return None
        return branch(dom)

    def branch(dom):
        best = -1
        bestpop = 9
        bestdeg = -1
        for i, dv in enumerate(dom):
            pc = pop_tab[dv]
            if 1 < pc < bestpop or (pc == bestpop and deg[i] > bestdeg):
                best = i
                bestpop = pc
                bestdeg = deg[i]
        if best < 0:
            return dom
        d = dom[best]
        ub = unitbits[best]
        cands = []
        while d:
            bit = 1 << (d.bit_length() - 1)
            d ^= bit
            nd = dom[:]
            nd[best] = bit
            if prop(nd, [best], ub):
                cands.append((sum(map(pop_tab.__getitem__, nd)), nd))
        cands.sort(key=lambda x: x[0])
        for _, nd in cands:
            r = branch(nd)
            if r is not None:
                return r
        return None

    dom = [full] * m
    for i, v in enumerate(givens):
        if v:
            dom[i] = 1 << (v - 1)
    return search(dom, list(range(m)), (1 << (2 * n)) - 1)


def solve_bytes(data):
    nums = list(map(int, data.split()))
    t = nums[0]
    p = 1
    parts = []
    for _ in range(t):
        n = nums[p]
        k = nums[p + 1]
        p += 2
        givens = nums[p:p + n * n]
        p += n * n
        ineq = []
        for _ in range(k):
            ineq.append((nums[p] * n + nums[p + 1],
                         nums[p + 2] * n + nums[p + 3]))
            p += 4
        dom = _solve(n, givens, ineq)
        for r in range(n):
            base = r * n
            parts.append(" ".join(STR[dom[base + c].bit_length() - 1]
                                   for c in range(n)))
    return "\n".join(parts) + "\n"


def main():
    names = os.listdir(os.environ.get("MAKEFUN_INPUT_DIR", "/input"))
    name = names[0]
    for cand in names:
        if cand.endswith(".in"):
            name = cand
            break
    with open(os.path.join(os.environ.get("MAKEFUN_INPUT_DIR", "/input"), name), "rb") as f:
        data = f.read()
    outname = (os.path.basename(name)[:-3] + ".out" if name.endswith(".in")
               else os.path.basename(name) + ".out")
    text = solve_bytes(data)
    with open(os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"), outname), "w") as f:
        f.write(text)


if __name__ == "__main__":
    main()
