import os
import sys
import heapq


def solve(in_dir, out_dir):
    names = os.listdir(in_dir)
    name = names[0]
    if not name.endswith('.in'):
        for f in names:
            if f.endswith('.in'):
                name = f
                break

    with open(os.path.join(in_dir, name), 'rb') as f:
        a = list(map(int, f.read().split()))

    it = iter(a)
    n = next(it)
    m = next(it)
    q = next(it)

    adj = [[] for _ in range(n)]
    for _ in range(m):
        u = next(it)
        v = next(it)
        w = next(it)
        adj[u].append((v, w))

    res = [0] * q
    smap = {}
    for i in range(q):
        s = next(it)
        t = next(it)
        if s != t:
            lst = smap.get(s)
            if lst is None:
                smap[s] = [(t, i)]
            else:
                lst.append((t, i))

    dist = [0] * n
    ver = [0] * n
    tok = 0
    push = heapq.heappush
    pop = heapq.heappop
    bits = max(1, (n - 1).bit_length())
    mask = (1 << bits) - 1

    for src, tlist in smap.items():
        a_src = adj[src]
        if not a_src:
            for t, i in tlist:
                res[i] = -1
            continue

        tok += 1
        ver[src] = tok
        dist[src] = 0
        heap = [src]

        while heap:
            item = pop(heap)
            u = item & mask
            d = item >> bits
            if d != dist[u]:
                continue

            for v, w in adj[u]:
                nd = d + w
                if ver[v] != tok or nd < dist[v]:
                    ver[v] = tok
                    dist[v] = nd
                    push(heap, (nd << bits) | v)

        for t, i in tlist:
            res[i] = dist[t] if ver[t] == tok else -1

    os.makedirs(out_dir, exist_ok=True)
    case_id = name[:-3] if name.endswith('.in') else name
    with open(os.path.join(out_dir, case_id + '.out'), 'w') as f:
        f.write('\n'.join(map(str, res)))
        f.write('\n')


if __name__ == '__main__':
    if len(sys.argv) >= 3:
        solve(sys.argv[1], sys.argv[2])
    else:
        solve('/input', '/output')
