"""Exact minimum vertex cover sizes for a batch of graphs (N <= 40).

Reads the batch from the only file in /input and writes one integer per
graph to /output/<id>.out; with no /input file it reads stdin and prints
(the brief's sample mode).

Method, per graph: split into connected components (bitmask BFS that also
2-colours each component).  A bipartite component is answered exactly by
Koenig's theorem -- cover = vertices - maximum matching, found by a greedy
matching completed with Kuhn augmentations.  Any other component is solved
as a maximum clique on the complement graph (a maximum independent set of
the original) with a bitmask branch and bound: greedy colouring of the
complement gives the pruning bound, seeded by two greedy independent sets.
The answer is N minus the total independence number.
"""

import os
import sys


def solve_one(n, adj):
    full = (1 << n) - 1
    comp = [full & ~adj[v] & ~(1 << v) for v in range(n)]
    alpha = 0
    rem = full
    while rem:
        seed = rem & -rem
        color0 = seed
        color1 = 0
        colored = seed
        frontier = seed
        parity = 0
        bipartite = True
        while frontier:
            union = 0
            q = frontier
            while q:
                b = q & -q
                union |= adj[b.bit_length() - 1]
                q ^= b
            if union & (color0 if parity == 0 else color1):
                bipartite = False
            nxt = union & ~colored
            parity ^= 1
            if parity:
                color1 |= nxt
            else:
                color0 |= nxt
            colored |= nxt
            frontier = nxt
        rem &= ~colored
        cn = colored.bit_count()
        if cn == 1:
            alpha += 1
            continue
        if bipartite:
            # Maximum matching (greedy first, then Kuhn), Koenig: alpha =
            # cn - matching.
            match_r = [-1] * n
            matching = 0
            used = 0
            unmatched = []
            q = color0
            while q:
                b = q & -q
                u = b.bit_length() - 1
                q ^= b
                cand = adj[u] & color1 & ~used
                if cand:
                    b2 = cand & -cand
                    match_r[b2.bit_length() - 1] = u
                    used |= b2
                    matching += 1
                else:
                    unmatched.append(u)

            def augment(u, seen):
                cand = adj[u] & color1 & ~seen
                while cand:
                    b = cand & -cand
                    v = b.bit_length() - 1
                    cand ^= b
                    seen |= b
                    if match_r[v] < 0 or augment(match_r[v], seen):
                        match_r[v] = u
                        return True
                return False

            for u in unmatched:
                if augment(u, 0):
                    matching += 1
            alpha += cn - matching
            continue
        # Greedy independent sets (lowest- and highest-index first) seed
        # the branch-and-bound lower bound.
        best = 0
        p = colored
        c = 0
        while p:
            b = p & -p
            c += 1
            p &= comp[b.bit_length() - 1]
        best = c
        p = colored
        c = 0
        while p:
            c += 1
            p &= comp[p.bit_length() - 1]
        if c > best:
            best = c

        def expand(r, p):
            nonlocal best
            order = []
            colors = []
            oappend = order.append
            cappend = colors.append
            col = 0
            pp = p
            while pp:
                col += 1
                avail = pp
                while avail:
                    b = avail & -avail
                    v = b.bit_length() - 1
                    oappend(v)
                    cappend(col)
                    pp &= ~b
                    avail &= ~b
                    avail &= ~comp[v]
            for idx in range(len(order) - 1, -1, -1):
                if r + colors[idx] <= best:
                    return
                v = order[idx]
                new_p = p & comp[v]
                if new_p:
                    expand(r + 1, new_p)
                elif r + 1 > best:
                    best = r + 1
                p &= ~(1 << v)

        expand(0, colored)
        alpha += best
    return n - alpha


def run(data):
    ints = list(map(int, data.split()))
    if not ints:
        return ""
    t = ints[0]
    i = 1
    out = []
    for _ in range(t):
        n = ints[i]
        m = ints[i + 1]
        i += 2
        adj = [0] * n
        for _ in range(m):
            u = ints[i]
            v = ints[i + 1]
            i += 2
            adj[u] |= 1 << v
            adj[v] |= 1 << u
        out.append(str(solve_one(n, adj)))
    return "\n".join(out) + "\n"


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
        with open("/output/" + out_name, "w") as f:
            f.write(result)
    else:
        sys.stdout.write(run(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
