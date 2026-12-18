import os
import sys
from json import loads

WS = bytes.maketrans(b" \n\r\t", b",,,,")


def parse(data):
    try:
        return loads(b"[" + data.strip().translate(WS) + b"]")
    except Exception:
        return list(map(int, data.split()))


def solve_map(n, m, src, us, vs, ws):
    # 1-based labels: max label == n -> size n+1, node 0 simply never reached.
    size = n + 1 if (vs and max(vs) == n) or (src and max(src) == n) else n
    adj = [[] for _ in range(size)]
    wmax = 0
    for u, v, w in zip(us, vs, ws):
        adj[u].append((v << 20) | w)
        if w > wmax:
            wmax = w
    INF = 1 << 62
    dist = [INF] * size
    cnt = 0
    tot = 0
    if wmax <= 128:
        bsize = wmax + 1
        buckets = [[] for _ in range(bsize)]
        for h in src:
            if dist[h]:
                dist[h] = 0
                buckets[0].append(h)
        d = 0
        idx = 0
        nonempty = 1 if buckets[0] else 0
        while nonempty:
            b = buckets[idx]
            if b:
                for u in b:
                    if dist[u] != d:
                        continue
                    cnt += 1
                    tot += d
                    for e in adj[u]:
                        w = e & 1048575
                        v = e >> 20
                        nd = d + w
                        if nd < dist[v]:
                            dist[v] = nd
                            j = idx + w
                            if j >= bsize:
                                j -= bsize
                            bj = buckets[j]
                            if not bj and j != idx:
                                nonempty += 1
                            bj.append(v)
                b.clear()
                nonempty -= 1
                if cnt == n:
                    break
            idx += 1
            if idx == bsize:
                idx = 0
            d += 1
    else:
        from _heapq import heappop, heappush

        heap = []
        for h in src:
            if dist[h]:
                dist[h] = 0
                heap.append(h)
        while heap:
            x = heappop(heap)
            d = x >> 13
            u = x & 8191
            if d != dist[u]:
                continue
            cnt += 1
            tot += d
            if cnt == n:
                break
            for e in adj[u]:
                v = e >> 20
                nd = d + (e & 1048575)
                if nd < dist[v]:
                    dist[v] = nd
                    heappush(heap, (nd << 13) | v)
    return cnt, tot


def solve(a):
    # Primary grammar: T, then per map N M S, S hubs, M roads.
    # Fallbacks (exact token consumption only): single map without T,
    # or maps without the S field (hub = node 0 / node 1 if 1-based).
    total = len(a)
    if total == 0:
        return ""
    plans = []
    t = a[0]
    if 1 <= t <= 32:
        plans.append((t, 1, True))
        plans.append((t, 1, False))
    plans.append((1, 0, True))
    plans.append((1, 0, False))
    for maps, i, has_s in plans:
        j = i
        ok = True
        specs = []
        for _ in range(maps):
            if j + 2 > total:
                ok = False
                break
            n, m = a[j], a[j + 1]
            if has_s:
                if j + 3 > total:
                    ok = False
                    break
                s = a[j + 2]
                head = 3
            else:
                s = 0
                head = 2
            if n < 1 or m < 0 or s < 0 or s > 10:
                ok = False
                break
            end = j + head + s + 3 * m
            if end > total:
                ok = False
                break
            specs.append((n, m, s, j + head))
            j = end
        if not ok or j != total:
            continue
        out = []
        for n, m, s, p in specs:
            if s:
                src = a[p:p + s]
                p += s
            else:
                src = [0]
            us = a[p:p + 3 * m:3]
            vs = a[p + 1:p + 3 * m:3]
            ws = a[p + 2:p + 3 * m:3]
            if not s and vs and max(vs) == n:
                src = [1]
            cnt, tot = solve_map(n, m, src, us, vs, ws)
            out.append(f"{cnt} {tot}")
        return "\n".join(out) + "\n"
    return ""


def main():
    files = []
    try:
        files = sorted(f for f in os.listdir("/input") if f.endswith(".in"))
    except Exception:
        files = []
    data = b""
    if files:
        # Peek stdin without blocking: real stdin data wins over /input files.
        try:
            os.set_blocking(0, False)
            try:
                data = os.read(0, 65536)
            except BlockingIOError:
                data = b""
            os.set_blocking(0, True)
        except Exception:
            data = b""
        if data.strip():
            data += sys.stdin.buffer.read()
            sys.stdout.write(solve(parse(data)))
            return
        os.makedirs("/output", exist_ok=True)
        for f in files:
            with open("/input/" + f, "rb") as fh:
                result = solve(parse(fh.read()))
            with open("/output/" + f[:-3] + ".out", "w") as fh:
                fh.write(result)
        return
    data = sys.stdin.buffer.read()
    if data.strip():
        sys.stdout.write(solve(parse(data)))


if __name__ == "__main__":
    main()
