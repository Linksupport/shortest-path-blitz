import os
import sys
import time
import random
import heapq
import subprocess
import shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(ROOT, 'work')
IN_DIR = os.path.join(WORK, 'in')
OUT_DIR = os.path.join(WORK, 'out')
MAIN = os.path.join(ROOT, 'main.py')


def clear(d):
    if os.path.isdir(d):
        for f in os.listdir(d):
            p = os.path.join(d, f)
            if os.path.isdir(p):
                shutil.rmtree(p)
            else:
                os.remove(p)
    else:
        os.makedirs(d)


def fmt_case(n, edges, queries):
    parts = ['%d %d %d\n' % (n, len(edges), len(queries))]
    parts.extend('%d %d %d\n' % e for e in edges)
    parts.extend('%d %d\n' % q for q in queries)
    return ''.join(parts)


def run_solver(text, cid='case', repeat=1):
    clear(IN_DIR)
    clear(OUT_DIR)
    with open(os.path.join(IN_DIR, cid + '.in'), 'w') as f:
        f.write(text)
    best = None
    out = None
    for _ in range(repeat):
        clear(OUT_DIR)
        t0 = time.perf_counter()
        subprocess.run([sys.executable, MAIN, IN_DIR, OUT_DIR],
                       stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        dt = time.perf_counter() - t0
        if best is None or dt < best:
            best = dt
        if out is None:
            with open(os.path.join(OUT_DIR, cid + '.out')) as f:
                out = [int(x) for x in f.read().split()]
    return out, best


def ref_dijkstra(n, edges, queries):
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w))
    INF = None
    cache = {}
    ans = []
    for s, t in queries:
        if s == t:
            ans.append(0)
            continue
        if s not in cache:
            dist = [INF] * n
            dist[s] = 0
            h = [(0, s)]
            while h:
                d, u = heapq.heappop(h)
                if d != dist[u]:
                    continue
                for v, w in adj[u]:
                    nd = d + w
                    if dist[v] is None or nd < dist[v]:
                        dist[v] = nd
                        heapq.heappush(h, (nd, v))
            cache[s] = dist
        d = cache[s][t]
        ans.append(-1 if d is None else d)
    return ans


def ref_bellman_ford(n, edges, queries):
    cache = {}
    ans = []
    for s, t in queries:
        if s == t:
            ans.append(0)
            continue
        if s not in cache:
            INF = float('inf')
            dist = [INF] * n
            dist[s] = 0
            for _ in range(n - 1):
                changed = False
                for u, v, w in edges:
                    if dist[u] != INF and dist[u] + w < dist[v]:
                        dist[v] = dist[u] + w
                        changed = True
                if not changed:
                    break
            cache[s] = dist
        d = cache[s][t]
        ans.append(-1 if d == float('inf') else d)
    return ans


# ---------------- generators ----------------

def gen_edge_cases(rng):
    n = rng.randint(1, 6)
    m = rng.randint(0, n * 3)
    edges = []
    for _ in range(m):
        u = rng.randrange(n)
        v = rng.randrange(n)
        w = rng.choice([0, 0, 1, 2, 5, 10 ** 12, rng.randrange(0, 10 ** 12 + 1)])
        edges.append((u, v, w))
    q = rng.randint(1, 20)
    queries = [(rng.randrange(n), rng.randrange(n)) for _ in range(q)]
    return n, edges, queries


def gen_zero_cycle(rng):
    n = rng.randint(2, 30)
    edges = []
    for i in range(n):
        edges.append((i, (i + 1) % n, rng.choice([0, 0, 0, 1])))
    for _ in range(rng.randint(0, 20)):
        edges.append((rng.randrange(n), rng.randrange(n), rng.choice([0, 0, 1, 2])))
    queries = [(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(1, 30))]
    return n, edges, queries


def gen_random_sparse(rng):
    n = rng.randint(50, 400)
    m = rng.randint(0, 3 * n)
    edges = [(rng.randrange(n), rng.randrange(n), rng.choice([0, 1, 1, 2, 3, rng.randrange(1, 1000), rng.randrange(0, 10 ** 12 + 1)]))
             for _ in range(m)]
    ns = rng.randint(1, 4)
    srcs = rng.sample(range(n), min(ns, n))
    queries = [(rng.choice(srcs), rng.randrange(n)) for _ in range(rng.randint(1, 60))]
    return n, edges, queries


def gen_many_small_components(rng):
    nc = rng.randint(2, 25)
    n = 0
    edges = []
    queries = []
    comps = []
    for _ in range(nc):
        sz = rng.randint(1, 30)
        base = n
        n += sz
        for _ in range(rng.randint(0, sz * 2)):
            edges.append((base + rng.randrange(sz), base + rng.randrange(sz),
                          rng.choice([0, 1, 2, 5, rng.randrange(0, 10 ** 12 + 1)])))
        comps.append((base, sz))
    for _ in range(rng.randint(5, 40)):
        b, sz = rng.choice(comps)
        queries.append((b + rng.randrange(sz), rng.randrange(n)))
    return n, edges, queries


def gen_chain(rng):
    n = rng.randint(30, 300)
    edges = []
    for i in range(n - 1):
        edges.append((i, i + 1, rng.randint(10 ** 11, 10 ** 12)))
    for _ in range(rng.randint(0, n // 2)):
        u = rng.randrange(n - 1)
        v = rng.randrange(n)
        edges.append((u, v, rng.randint(10 ** 11, 10 ** 12)))
    for _ in range(rng.randint(0, 10)):
        u = rng.randrange(1, n)
        v = rng.randrange(0, u)
        edges.append((u, v, rng.randint(10 ** 11, 10 ** 12)))
    queries = [(0, rng.randrange(n)) for _ in range(rng.randint(1, 40))]
    return n, edges, queries


def gen_hubs(rng):
    n = rng.randint(60, 400)
    hubs = rng.sample(range(n), min(rng.randint(2, 8), n))
    edges = []
    for _ in range(rng.randint(n, 3 * n)):
        style = rng.random()
        if style < 0.5:
            u = rng.randrange(n)
            v = rng.choice(hubs)
        else:
            u = rng.choice(hubs)
            v = rng.randrange(n)
        edges.append((u, v, rng.choice([1, 2, 3, rng.randrange(1, 100000)])))
    srcs = rng.sample(range(n), min(rng.randint(1, 3), n))
    queries = [(rng.choice(srcs), rng.randrange(n)) for _ in range(rng.randint(1, 50))]
    return n, edges, queries


def gen_repeated_pairs(rng):
    n = rng.randint(50, 300)
    edges = [(rng.randrange(n), rng.randrange(n), rng.randint(0, 100))
             for _ in range(rng.randint(n, 3 * n))]
    pairs = [(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(1, 25))]
    queries = [rng.choice(pairs) for _ in range(rng.randint(20, 100))]
    return n, edges, queries


def gen_ties_grid(rng):
    side = rng.randint(2, 15)
    n = side * side
    edges = []
    for r in range(side):
        for c in range(side):
            u = r * side + c
            if c + 1 < side:
                edges.append((u, u + 1, rng.choice([0, 1, 2])))
            if r + 1 < side:
                edges.append((u, u + side, rng.choice([0, 1, 2])))
    for _ in range(rng.randint(0, n)):
        edges.append((rng.randrange(n), rng.randrange(n), rng.choice([0, 1, 2, 64])))
    srcs = rng.sample(range(n), min(rng.randint(1, 3), n))
    queries = [(rng.choice(srcs), rng.randrange(n)) for _ in range(rng.randint(1, 40))]
    return n, edges, queries


def gen_road_grid(rng):
    side = rng.randint(3, 20)
    n = side * side
    edges = []
    for r in range(side):
        for c in range(side):
            u = r * side + c
            if c + 1 < side:
                edges.append((u, u + 1, rng.randint(1, 1000)))
            if r + 1 < side:
                edges.append((u, u + side, rng.randint(1, 1000)))
    for _ in range(rng.randint(0, 20)):
        edges.append((rng.randrange(n), rng.randrange(n), rng.randint(1, 27692)))
    srcs = rng.sample(range(n), min(rng.randint(1, 3), n))
    queries = [(rng.choice(srcs), rng.randrange(n)) for _ in range(rng.randint(1, 50))]
    return n, edges, queries


def gen_parallel_self(rng):
    n = rng.randint(1, 20)
    edges = []
    for _ in range(rng.randint(0, 80)):
        u = rng.randrange(n)
        v = rng.choice([u, rng.randrange(n)])
        edges.append((u, v, rng.choice([0, 0, 1, 3, 100, 10 ** 12])))
    queries = [(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(1, 20))]
    return n, edges, queries


GENS = [
    ('edge_cases', gen_edge_cases),
    ('zero_cycles', gen_zero_cycle),
    ('random_sparse', gen_random_sparse),
    ('many_small_components', gen_many_small_components),
    ('chain', gen_chain),
    ('hubs', gen_hubs),
    ('repeated_pairs', gen_repeated_pairs),
    ('ties_grid', gen_ties_grid),
    ('road_grid', gen_road_grid),
    ('parallel_self', gen_parallel_self),
]


def check_examples():
    ok = True
    ex_in = os.path.join(ROOT, 'examples', 'input')
    ex_ref = os.path.join(ROOT, 'examples', 'reference')
    for fn in sorted(os.listdir(ex_in)):
        if not fn.endswith('.in'):
            continue
        cid = fn[:-3]
        with open(os.path.join(ex_in, fn)) as f:
            text = f.read()
        out, _ = run_solver(text, cid)
        with open(os.path.join(ex_ref, cid + '.out')) as f:
            ref = [int(x) for x in f.read().split()]
        good = out == ref
        ok = ok and good
        print('example %-14s %s (%d answers)' % (cid, 'PASS' if good else 'FAIL', len(ref)))
        if not good:
            for i, (a, b) in enumerate(zip(out, ref)):
                if a != b:
                    print('  first mismatch line %d: got %s expected %s' % (i, a, b))
                    break
    return ok


def verify_random(count_per_gen=25, seed=12345):
    rng = random.Random(seed)
    total = 0
    bad = 0
    for name, gen in GENS:
        for k in range(count_per_gen):
            n, edges, queries = gen(rng)
            text = fmt_case(n, edges, queries)
            got, _ = run_solver(text, 'rnd')
            if n <= 60 and len(edges) <= 250:
                want = ref_bellman_ford(n, edges, queries)
            else:
                want = ref_dijkstra(n, edges, queries)
            total += 1
            if got != want:
                bad += 1
                print('FAIL %s case %d n=%d m=%d q=%d' % (name, k, n, len(edges), len(queries)))
                for i, (a, b) in enumerate(zip(got, want)):
                    if a != b:
                        print('  line %d got %s want %s query %s' % (i, a, b, queries[i]))
                        break
                if bad > 5:
                    return False, total
    print('random verification: %d cases, %d failures' % (total, bad))
    return bad == 0, total


# ---------------- timing shapes ----------------

def build_timing_cases():
    rng = random.Random(999)
    cases = []

    def add(name, n, edges, queries):
        cases.append((name, fmt_case(n, edges, queries)))

    def active_srcs(edges, k, n):
        seen = {}
        for u, v, w in edges:
            seen[u] = 1
        nodes = list(seen)
        if len(nodes) < k:
            nodes += [i for i in range(n) if i not in seen]
        return rng.sample(nodes, min(k, len(nodes)))

    # many small graphs merged: ~458 sources, tiny comps
    n = 0
    edges = []
    comps = []
    for _ in range(458):
        sz = rng.randint(1, 20)
        base = n
        n += sz
        for _ in range(sz):
            edges.append((base + rng.randrange(sz), base + rng.randrange(sz), rng.randint(0, 1000)))
        comps.append((base, sz))
    queries = []
    for b, sz in comps:
        queries.append((b, b + rng.randrange(sz)))
    add('many_small_merged', n, edges, queries)

    # M=0
    n = 1000
    queries = [(rng.randrange(n), rng.randrange(n)) for _ in range(603)]
    add('m_zero', n, [], queries)

    # random sparse 15k nodes 30k edges 15k queries 2 sources
    n = 15000
    edges = [(rng.randrange(n), rng.randrange(n), rng.randint(0, 10 ** 12)) for _ in range(30000)]
    srcs = active_srcs(edges, 2, n)
    queries = [(rng.choice(srcs), rng.randrange(n)) for _ in range(15000)]
    add('random_sparse', n, edges, queries)

    # long chain 20k, 3 sources
    n = 20000
    edges = [(i, i + 1, rng.randint(10 ** 11, 10 ** 12)) for i in range(n - 1)]
    for _ in range(5000):
        u = rng.randrange(n - 1)
        v = rng.randrange(n)
        edges.append((u, v, rng.randint(10 ** 11, 10 ** 12)))
    for _ in range(1000):
        u = rng.randrange(1, n)
        v = rng.randrange(0, u)
        edges.append((u, v, rng.randint(10 ** 11, 10 ** 12)))
    queries = [(rng.choice([0, 1, 2]), rng.randrange(n)) for _ in range(20000)]
    add('long_chain', n, edges, queries)

    # hubs 21k 52k 2 sources
    n = 21000
    hubs = rng.sample(range(n), 8)
    edges = []
    for _ in range(52000):
        if rng.random() < 0.5:
            u, v = rng.randrange(n), rng.choice(hubs)
        else:
            u, v = rng.choice(hubs), rng.randrange(n)
        edges.append((u, v, rng.randint(1, 10 ** 6)))
    srcs = active_srcs(edges, 2, n)
    queries = [(rng.choice(srcs), rng.randrange(n)) for _ in range(20000)]
    add('hubs', n, edges, queries)

    # 50k queries over 25 distinct pairs 6 sources
    n = 5000
    edges = [(rng.randrange(n), rng.randrange(n), rng.randint(0, 1000)) for _ in range(12000)]
    srcs = active_srcs(edges, 6, n)
    pairs = []
    for _ in range(25):
        pairs.append((rng.choice(srcs), rng.randrange(n)))
    queries = [rng.choice(pairs) for _ in range(50000)]
    add('repeated_pairs', n, edges, queries)

    # many ties grid weights 0/1/2 + shortcuts 64, 35k edges, 3 sources
    side = 150
    n = side * side
    edges = []
    for r in range(side):
        for c in range(side):
            u = r * side + c
            if c + 1 < side:
                edges.append((u, u + 1, rng.choice([0, 1, 2])))
            if r + 1 < side:
                edges.append((u, u + side, rng.choice([0, 1, 2])))
    while len(edges) < 35000:
        edges.append((rng.randrange(n), rng.randrange(n), rng.choice([0, 1, 2, 64])))
    srcs = active_srcs(edges, 3, n)
    queries = [(rng.choice(srcs), rng.randrange(n)) for _ in range(20000)]
    add('ties_grid', n, edges, queries)

    # road grid ~12k nodes weights 1..1000 20 highways 3 sources
    side = 110
    n = side * side
    edges = []
    for r in range(side):
        for c in range(side):
            u = r * side + c
            if c + 1 < side:
                edges.append((u, u + 1, rng.randint(1, 1000)))
            if r + 1 < side:
                edges.append((u, u + side, rng.randint(1, 1000)))
    for _ in range(20):
        edges.append((rng.randrange(n), rng.randrange(n), rng.randint(1, 27692)))
    srcs = active_srcs(edges, 3, n)
    queries = [(rng.choice(srcs), rng.randrange(n)) for _ in range(20000)]
    add('road_grid', n, edges, queries)

    # many sources 291 over small comps (kept within N<=25000, M<=60000)
    n = 0
    edges = []
    comps = []
    for _ in range(291):
        sz = rng.randint(40, 80)
        base = n
        n += sz
        for _ in range(sz * 2):
            edges.append((base + rng.randrange(sz), base + rng.randrange(sz), rng.randint(0, 1000)))
        comps.append((base, sz))
    queries = []
    for b, sz in comps:
        queries.append((b, b + rng.randrange(sz)))
    add('many_sources', n, edges, queries)

    # mixed: random + chain + fan joined by bridges, 3 sources
    n = 15000
    edges = []
    chain_n = 5000
    for i in range(chain_n - 1):
        edges.append((i, i + 1, rng.randint(10 ** 11, 10 ** 12)))
    base = chain_n
    for _ in range(6000):
        edges.append((base + rng.randrange(n - base), base + rng.randrange(n - base), rng.randint(0, 10 ** 6)))
    hubs = [base + i for i in range(0, n - base, 500)][:10]
    for _ in range(4000):
        edges.append((rng.choice(hubs), rng.randrange(n), rng.randint(1, 1000)))
    for _ in range(20):
        edges.append((rng.randrange(n), rng.randrange(n), rng.randint(1, 1000)))
    srcs = active_srcs(edges, 3, n)
    queries = [(rng.choice(srcs), rng.randrange(n)) for _ in range(20000)]
    add('mixed', n, edges, queries)

    return cases


def check_bigints():
    # Chain of 20000 edges with weights ~1e12 => answer ~2e16 > 2^53.
    # Exercises exact integer arithmetic far beyond float precision.
    n = 20000
    edges = [(i, i + 1, 10 ** 12 - i) for i in range(n - 1)]
    queries = [(0, n - 1), (0, 0), (n - 1, 0), (0, 10000)]
    text = fmt_case(n, edges, queries)
    got, _ = run_solver(text, 'big')
    want = ref_dijkstra(n, edges, queries)
    ok = got == want
    assert want[0] > 2 ** 53
    print('bigint exactness     %s (0->last = %d, > 2^53 = %s)' % (
        'PASS' if ok else 'FAIL', want[0], want[0] > 2 ** 53))
    return ok


def time_shapes(repeat=3):
    clear(WORK)
    cases = build_timing_cases()
    print('\ntimings (subprocess wall, best of %d):' % repeat)
    print('%-22s %8s %8s %8s %9s' % ('shape', 'N', 'M', 'Q', 'ms'))
    results = []
    for name, text in cases:
        head = text.split('\n', 1)[0].split()
        n, m, q = int(head[0]), int(head[1]), int(head[2])
        out, dt = run_solver(text, 'timing', repeat=repeat)
        assert len(out) == q, (name, len(out), q)
        results.append((name, n, m, q, dt))
        print('%-22s %8d %8d %8d %9.1f' % (name, n, m, q, dt * 1000))
    return results


def main():
    ok = check_examples()
    if not ok:
        print('EXAMPLE FAILURE')
        sys.exit(1)
    ok2, total = verify_random()
    if not ok2:
        print('RANDOM FAILURE')
        sys.exit(1)
    if not check_bigints():
        print('BIGINT FAILURE')
        sys.exit(1)
    time_shapes()
    clear(IN_DIR)
    clear(OUT_DIR)
    print('\nALL CHECKS PASSED (%d random cases + 4 examples + bigint)' % total)


if __name__ == '__main__':
    main()
