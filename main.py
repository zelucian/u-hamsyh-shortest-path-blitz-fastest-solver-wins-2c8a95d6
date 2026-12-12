#!/usr/bin/env python3
# A ferryman who answers fifty thousand crossing questions does not
# row the whole river for every passenger who asks about the far bank.
# He groups travellers by the dock they start from, walks each dock's
# shoreline once with a lantern, and stops the moment every asked-for
# landing has been lit, never a step further.  Zero-toll bridges and
# doubled gangplanks are just planks like any other; a dock that
# nobody can reach stays dark, and the ledger records minus one.

import heapq
import os
import sys


def dijkstra(adj, source, group, dist, stamp, mark):
    """Dijkstra from one source, stopping once every target in the
    group is settled.  ``dist``/``stamp`` are shared scratch arrays:
    ``stamp[v] == mark`` means ``dist[v]`` belongs to this run, so
    many sources with small reachable regions never pay an O(N)
    array allocation or dict hashing per relaxation."""
    dist[source] = 0
    stamp[source] = mark
    heap = [(0, source)]
    push = heapq.heappush
    pop = heapq.heappop
    if len(group) == 1:
        target = group[0][0]
        remaining = None
    else:
        target = -1
        remaining = {t for t, _ in group}
    while heap:
        d, u = pop(heap)
        if d != dist[u]:
            continue
        if remaining is None:
            if u == target:
                break
        elif u in remaining:
            remaining.discard(u)
            if not remaining:
                break
        for v, w in adj[u]:
            nd = d + w
            if stamp[v] != mark:
                stamp[v] = mark
                dist[v] = nd
                push(heap, (nd, v))
            elif nd < dist[v]:
                dist[v] = nd
                push(heap, (nd, v))


def solve():
    argv = sys.argv
    if len(argv) >= 3:
        in_path, out_path = argv[1], argv[2]
    else:
        names = [name for name in os.listdir("/input")
                 if name.endswith(".in")]
        if not names:
            names = os.listdir("/input")
        name = names[0]
        in_path = os.path.join("/input", name)
        stem = name[:-3] if name.endswith(".in") else name
        out_path = os.path.join("/output", stem + ".out")

    with open(in_path, "rb") as fh:
        data = fh.read()
    if not data or data.isspace():
        out_dir = os.path.dirname(out_path)
        if out_dir:
            os.makedirs(out_dir, exist_ok=True)
        with open(out_path, "wb"):
            pass
        return

    ints = list(map(int, data.split()))
    del data
    n, m, q = ints[0], ints[1], ints[2]
    p = 3

    ans = [-1] * q
    if m == 0:
        # No edges: only the trivial s == t answers are reachable.
        # Skip adjacency, grouping, and Dijkstra entirely.
        for i in range(q):
            if ints[p] == ints[p + 1]:
                ans[i] = 0
            p += 2
        del ints
    else:
        # Adjacency sized n+1 so both 0-based and 1-based node ids
        # work unchanged; the unused slot costs nothing measurable.
        adj = [[] for _ in range(n + 1)]
        for _ in range(m):
            u = ints[p]
            v = ints[p + 1]
            w = ints[p + 2]
            p += 3
            if u != v:  # a self-loop never shortens a nonnegative path
                adj[u].append((v, w))

        groups = {}
        for i in range(q):
            s = ints[p]
            t = ints[p + 1]
            p += 2
            if s == t:
                ans[i] = 0
            else:
                group = groups.get(s)
                if group is None:
                    groups[s] = [(t, i)]
                else:
                    group.append((t, i))
        del ints

        dist = [0] * (n + 1)
        stamp = [0] * (n + 1)
        mark = 0
        for source, group in groups.items():
            mark += 1
            dijkstra(adj, source, group, dist, stamp, mark)
            for t, i in group:
                if stamp[t] == mark:
                    ans[i] = dist[t]

    out_dir = os.path.dirname(out_path)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    text = "\n".join(map(str, ans))
    if text:
        text += "\n"
    with open(out_path, "w") as fh:
        fh.write(text)


if __name__ == "__main__":
    solve()
