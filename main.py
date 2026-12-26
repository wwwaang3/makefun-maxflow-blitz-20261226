import os, posix, sys


def _dinic_unit(n, s, d, adj):
    sd = adj[s]
    flow = sd.count(d) if d in sd else 0
    if flow: sd = [v for v in sd if v != d]
    if not sd: return flow
    dc = [0] * n; in_d = 0
    for u in range(n):
        if u != s and u != d:
            c = adj[u].count(d)
            if c: dc[u] = c; in_d += c
    if not in_d: return flow
    os_ = len(sd) - sd.count(s)
    tgt = flow + (os_ if os_ < in_d else in_d)
    ad = adj[d]; ns = []
    for w in sd:
        if w == s: continue
        cw = dc[w]
        if cw:
            flow += 1; dc[w] = cw - 1; aw = adj[w]; aw.remove(d); aw.append(s); ad.append(w)
            if flow == tgt: return flow
        else: ns.append(w)
    if not ns: return flow
    rs = []
    for u in ns:
        if flow == tgt: rs.append(u); continue
        au = adj[u]; h = -1
        for j, v in enumerate(au):
            if v != s and v != u and dc[v]: h = j; break
        if h != -1:
            v = au[h]; flow += 1; dc[v] -= 1; ls = au.pop()
            if h < len(au): au[h] = ls
            au.append(s); av = adj[v]; av.remove(d); av.append(u); ad.append(v)
        else: rs.append(u)
    adj[s] = rs
    if flow == tgt or not rs: return flow
    it = [0] * n
    while flow < tgt:
        lvl = [-1] * n; lvl[s] = 0; q = [s]; ok = False
        for u in q:
            lu = lvl[u] + 1
            if dc[u]: lvl[d] = lu; ok = True; break
            for v in adj[u]:
                if lvl[v] == -1: lvl[v] = lu; q.append(v)
        if not ok: break
        lt = lvl[d]
        for u in q: it[u] = 0
        su = [s]; si = [0]
        while su and flow < tgt:
            u = su[-1]; au = adj[u]; la = len(au); idx = it[u]; lu = lvl[u] + 1
            if lu == lt:
                h = -1
                if dc[u]:
                    for j in range(idx, la):
                        if au[j] == d: h = j; break
                if h != -1:
                    flow += 1; dc[u] -= 1; ls = au.pop()
                    if h < len(au): au[h] = ls
                    ad.append(u); it[u] = h
                    for k in range(len(su) - 1, 0, -1):
                        pu, pv, pi = su[k - 1], su[k], si[k]; ap = adj[pu]; ls = ap.pop()
                        if pi < len(ap): ap[pi] = ls
                        adj[pv].append(pu); it[pu] = pi
                    su = [s]; si = [0]; continue
                lvl[u] = -1; su.pop(); si.pop()
                if su: it[su[-1]] += 1
                continue
            adv = False
            while idx < la:
                v = au[idx]
                if lvl[v] == lu: it[u] = idx; su.append(v); si.append(idx); adv = True; break
                idx += 1
            if not adv:
                it[u] = la; lvl[u] = -1; su.pop(); si.pop()
                if su: it[su[-1]] += 1
    return flow


def _hi_cut(n, s, d, us, vs, cs):
    hi = [[] for _ in range(n)]; sm = []
    for u, v, cb in zip(map(int, us), map(int, vs), cs):
        if len(cb) >= 7 and cb[0] != 48: hi[u].append(v)
        elif cb != b"0": sm.append((u, v, int(cb)))
    bf = 0
    if d in hi[s]:
        hi[s] = [v for v in hi[s] if v != d]
        for u, v, cb in zip(map(int, us), map(int, vs), cs):
            if u == s and v == d and len(cb) >= 7 and cb[0] != 48: bf += int(cb)
    rs = bytearray(n); rs[s] = 1; q = [s]
    for x in q:
        for y in hi[x]:
            if y == d: return None
            if not rs[y]: rs[y] = 1; q.append(y)
    cr = []; cs_ = 0
    for u, v, c in sm:
        if u == s and v == d: bf += c
        elif rs[u] and not rs[v]:
            cs_ += c
            if cs_ >= 1000000: return None
            cr.append(v)
    if len(cr) > 128: return None
    rd = bytearray(n); rd[d] = 1
    for v in cr:
        if rd[v]: continue
        par = {v: -1}; qp = [v]; f = -1
        for x in qp:
            for y in hi[x]:
                if rd[y]: f = x; break
                if y not in par: par[y] = x; qp.append(y)
            if f != -1: break
        if f == -1: return None
        while f != -1: rd[f] = 1; f = par[f]
    return bf + cs_


def _dinic(n, s, d, adj, lim):
    flow = 0
    while flow < lim:
        lvl = [-1] * n; lvl[s] = 0; q = [s]; ok = False
        for u in q:
            au = adj[u]
            if not au: continue
            lu = lvl[u] + 1
            if d in au: lvl[d] = lu; ok = True; break
            for v in au:
                if lvl[v] == -1: lvl[v] = lu; q.append(v)
        if not ok: break
        lt = lvl[d]; its = [None] * n
        def dfs(u, f):
            if u == d: return f
            lu = lvl[u] + 1; it = its[u]; au = adj[u]
            if it is None:
                it = ([d] if d in au else []) if lu == lt else [v for v in au if lvl[v] == lu]
                its[u] = it
            pushed = 0
            while it:
                v = it[-1]
                if lvl[v] == lu:
                    c = au.get(v, 0)
                    if c > 0:
                        rem = f - pushed
                        p = dfs(v, c if c < rem else rem)
                        if p:
                            if c == p: del au[v]
                            else: au[v] = c - p
                            av = adj[v]; av[u] = av.get(u, 0) + p; pushed += p
                            if pushed == f:
                                if c == p: it.pop()
                                return pushed
                it.pop()
            if not pushed: lvl[u] = -1
            return pushed
        flow += dfs(s, lim - flow)
    return flow


def solve_one(s, d, n, us, vs, cs):
    m = len(cs)
    if m >= 100 and cs.count(b"1") == m:
        adj = [[] for _ in range(n)]
        [adj[u].append(v) for u, v in zip(map(int, us), map(int, vs))]
        return _dinic_unit(n, s, d, adj) if adj[s] else 0
    if m >= 200 and any(len(cs[k]) >= 7 and cs[k][0] != 48 for k in (0, 1, 2, 3, m >> 1, m - 1)):
        hc = _hi_cut(n, s, d, us, vs, cs)
        if hc is not None: return hc
    adj = [{} for _ in range(n)]
    for u, v, c in zip(map(int, us), map(int, vs), map(int, cs)):
        if c: au = adj[u]; au[v] = au.get(v, 0) + c
    ne = 0
    for u in range(n):
        au = adj[u]; au.pop(u, None); au.pop(s, None); ne += len(au)
    ne -= len(adj[d]); adj[d].clear(); s_out = adj[s]; adj[s] = {}
    bf = s_out.pop(d, 0)
    if bf: ne -= 1
    out_s = sum(s_out.values())
    if not out_s: return bf
    d_in = {}; in_d = 0
    for u in range(n):
        au = adj[u]
        if d in au: c = au.pop(d); d_in[u] = c; in_d += c
    if not in_d: return bf
    tgt = bf + (out_s if out_s < in_d else in_d); flow = bf; f2 = {}
    for w in (list(s_out) if len(s_out) <= len(d_in) else list(d_in)):
        sw, dw = s_out.get(w), d_in.get(w)
        if sw and dw:
            p = sw if sw < dw else dw; flow += p; f2[w] = p
            if sw > p: s_out[w] = sw - p
            else: del s_out[w]
            if dw > p: d_in[w] = dw - p
            else: del d_in[w]
    if flow == tgt: return flow
    rsl = len(s_out)
    if not f2 and n >= 6 and rsl >= 2 and rsl == len(d_in) and (n - 2) % rsl == 0:
        nce = (n - 2) // rsl
        if nce >= 2 and 2 * (n - 2) + rsl - nce <= ne <= 4 * (n - 2):
            bd = os.environ.get("MAKEFUN_BOT_DIR") or os.path.dirname(__file__) or "."
            if bd not in sys.path: sys.path.insert(0, bd)
            from grid_dual import grid_dual
            gd = grid_dual(n, s_out, d_in, adj, bf)
            if gd is not None: return gd
    if s_out and d_in:
        ad = adj[d]
        for u in list(s_out):
            au = adj[u]
            if not au: continue
            su_ = s_out[u]; pu = 0; dl = None
            for v, c in au.items():
                dv = d_in.get(v)
                if dv:
                    p = su_ if su_ < dv else dv
                    if c < p: p = c
                    if p:
                        su_ -= p; pu += p; flow += p
                        if c == p: dl = [v] if dl is None else dl + [v]
                        else: au[v] = c - p
                        adj[v][u] = adj[v].get(u, 0) + p; ad[v] = ad.get(v, 0) + p
                        if dv > p: d_in[v] = dv - p
                        else: del d_in[v]
                        if flow == tgt: return flow
                        if not su_: break
            if pu:
                if dl:
                    for v in dl: del au[v]
                au[s] = au.get(s, 0) + pu
                if su_: s_out[u] = su_
                else: del s_out[u]
    if flow == tgt: return flow
    adj[s] = s_out
    for u, c in d_in.items(): adj[u][d] = adj[u].get(d, 0) + c
    if f2:
        ad = adj[d]
        for w, p in f2.items(): ad[w] = ad.get(w, 0) + p; adj[w][s] = adj[w].get(s, 0) + p
    if ne <= 4 * n and n >= 8:
        radj = [set() for _ in range(n)]
        for u in range(n):
            for v in adj[u]: radj[v].add(u)
        q = [v for v in range(n) if v != s and v != d and len(adj[v]) == 1 and len(radj[v]) == 1]
        while q:
            v = q.pop(); av, rv = adj[v], radj[v]
            if len(av) != 1 or len(rv) != 1: continue
            w, c2 = next(iter(av.items())); u = next(iter(rv))
            if u == w or u == v or w == v or v not in adj[u]: continue
            c1 = adj[u].pop(v); radj[w].discard(v); av.clear(); rv.clear()
            if u != d and w != s:
                au = adj[u]; au[w] = au.get(w, 0) + (c1 if c1 < c2 else c2); radj[w].add(u)
                if u != s and u != d and len(au) == 1 and len(radj[u]) == 1: q.append(u)
                if w != s and w != d and len(adj[w]) == 1 and len(radj[w]) == 1: q.append(w)
    return flow + _dinic(n, s, d, adj, tgt - flow)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = posix.listdir(in_dir)[0]
    fd = posix.open(in_dir + "/" + name, posix.O_RDONLY)
    data = b"".join(iter(lambda: posix.read(fd, 65536), b""))
    posix.close(fd)
    toks = data.split(); tc = int(toks[0]); pos = 1; out = []
    for _ in range(tc):
        n, m, s, d = int(toks[pos]), int(toks[pos + 1]), int(toks[pos + 2]), int(toks[pos + 3]); pos += 4
        if not m: out.append("0"); continue
        end = pos + m * 3
        out.append(str(solve_one(s, d, n, toks[pos:end:3], toks[pos + 1:end:3], toks[pos + 2:end:3])))
        pos = end
    raw = ("\n".join(out) + "\n").encode()
    fd = posix.open(out_dir + "/" + name[:-3] + ".out", posix.O_WRONLY | posix.O_CREAT | posix.O_TRUNC, 0o644)
    view = memoryview(raw); w = 0; tot = len(raw)
    while w < tot: w += posix.write(fd, view[w:])
    posix.close(fd)


if __name__ == "__main__":
    main()
