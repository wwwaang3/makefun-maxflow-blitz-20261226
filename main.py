import os
import posix


def _dinic(s, d, adj, limit):
    flow = 0
    while flow < limit:
        level = {s: 0}
        q = [s]
        qh = 0
        found = False
        while qh < len(q):
            u = q[qh]
            qh += 1
            lu = level[u] + 1
            au = adj.get(u)
            if not au:
                continue
            for v, c in au.items():
                if c > 0 and v not in level:
                    level[v] = lu
                    if v == d:
                        found = True
                        break
                    q.append(v)
            if found:
                break
        if not found:
            break
        lt = level[d]
        iters = {}
        st_u = [s]
        st_f = [limit - flow]
        while st_u:
            u = st_u[-1]
            if u == d:
                pushed = st_f[-1]
                flow += pushed
                for k in range(1, len(st_u)):
                    pu = st_u[k - 1]
                    pv = st_u[k]
                    au = adj[pu]
                    nc = au[pv] - pushed
                    if nc:
                        au[pv] = nc
                    else:
                        del au[pv]
                    av = adj.get(pv)
                    if av is None:
                        adj[pv] = {pu: pushed}
                    else:
                        av[pu] = av.get(pu, 0) + pushed
                    st_f[k] -= pushed
                while len(st_u) > 1 and st_f[-1] == 0:
                    st_u.pop()
                    st_f.pop()
                if flow >= limit:
                    return flow
                continue
            lu = level.get(u, -2) + 1
            if lu < 0:
                st_u.pop()
                st_f.pop()
                continue
            it = iters.get(u)
            if it is None:
                au = adj.get(u)
                if not au:
                    del level[u]
                    st_u.pop()
                    st_f.pop()
                    continue
                it = [v for v in au if level.get(v, -1) == lu and (lu < lt or v == d)]
                iters[u] = it
            au = adj[u]
            advanced = False
            while it:
                v = it[-1]
                c = au.get(v, 0)
                if c > 0 and level.get(v, -1) == lu:
                    st_u.append(v)
                    f = st_f[-1]
                    st_f.append(c if c < f else f)
                    advanced = True
                    break
                it.pop()
            if not advanced:
                del level[u]
                st_u.pop()
                st_f.pop()
                if st_u:
                    pit = iters.get(st_u[-1])
                    if pit and pit[-1] == u:
                        pit.pop()
    return flow


def _solve_one(sb, db, n, us, vs, cs):
    to_int = int
    s_out = {}
    d_in = {}
    out_s = in_d = base_flow = n_edges = 0
    adj = {}
    hi_adj = hi_radj = None
    for u, v, cb in zip(us, vs, cs):
        if cb == b"0" or u == v or v == sb or u == db:
            continue
        n_edges += 1
        if u == sb:
            c = 1 if cb == b"1" else to_int(cb)
            if v == db:
                base_flow += c
            else:
                out_s += c
                s_out[v] = s_out.get(v, 0) + c
                if c >= 1000000:
                    if hi_adj is None:
                        hi_adj, hi_radj = {}, {}
                    la = hi_adj.get(u)
                    if la is None:
                        hi_adj[u] = [v]
                    else:
                        la.append(v)
                    lr = hi_radj.get(v)
                    if lr is None:
                        hi_radj[v] = [u]
                    else:
                        lr.append(u)
        elif v == db:
            c = 1 if cb == b"1" else to_int(cb)
            in_d += c
            d_in[u] = d_in.get(u, 0) + c
            if c >= 1000000:
                if hi_adj is None:
                    hi_adj, hi_radj = {}, {}
                la = hi_adj.get(u)
                if la is None:
                    hi_adj[u] = [v]
                else:
                    la.append(v)
                lr = hi_radj.get(v)
                if lr is None:
                    hi_radj[v] = [u]
                else:
                    lr.append(u)
        elif len(cb) >= 7 and cb[0] != 48:
            if hi_adj is None:
                hi_adj, hi_radj = {}, {}
            la = hi_adj.get(u)
            if la is None:
                hi_adj[u] = [v]
            else:
                la.append(v)
            lr = hi_radj.get(v)
            if lr is None:
                hi_radj[v] = [u]
            else:
                lr.append(u)
        else:
            c = 1 if cb == b"1" else to_int(cb)
            au = adj.get(u)
            if au is None:
                adj[u] = {v: c}
            else:
                au[v] = au.get(v, 0) + c

    if out_s == 0 or in_d == 0:
        return base_flow
    limit = out_s if out_s < in_d else in_d

    if hi_adj is not None:
        if out_s >= 1000000 and in_d >= 1000000:
            rs = {sb}
            q = [sb]
            hit_d = False
            for x in q:
                lx = hi_adj.get(x)
                if lx:
                    for y in lx:
                        if y == db:
                            hit_d = True
                            break
                        if y not in rs:
                            rs.add(y)
                            q.append(y)
                    if hit_d:
                        break
            if not hit_d:
                rd = {db}
                q = [db]
                disjoint = True
                for x in q:
                    lx = hi_radj.get(x)
                    if lx:
                        for y in lx:
                            if y in rs:
                                disjoint = False
                                break
                            if y not in rd:
                                rd.add(y)
                                q.append(y)
                        if not disjoint:
                            break
                if disjoint:
                    cut_s = 0
                    ok = True
                    for v, c in s_out.items():
                        if v not in rs:
                            if v not in rd or c >= 1000000:
                                ok = False
                                break
                            cut_s += c
                    if ok:
                        for u, c in d_in.items():
                            if u in rs:
                                if c >= 1000000:
                                    ok = False
                                    break
                                cut_s += c
                    if ok and cut_s < 1000000:
                        for u in rs:
                            au = adj.get(u)
                            if au:
                                for v, c in au.items():
                                    if v not in rs:
                                        if v not in rd:
                                            ok = False
                                            break
                                        cut_s += c
                                        if cut_s >= 1000000:
                                            ok = False
                                            break
                                if not ok:
                                    break
                    if ok and cut_s < 1000000:
                        return base_flow + cut_s
        # Fallback: insert all high-cap internal edges into adj
        for u, v, cb in zip(us, vs, cs):
            if len(cb) >= 7 and cb[0] != 48 and u != v and u != sb and v != db and v != sb and u != db:
                c = to_int(cb)
                au = adj.get(u)
                if au is None:
                    adj[u] = {v: c}
                else:
                    au[v] = au.get(v, 0) + c

    # Fast 2-hop drain
    flow = base_flow
    rem_s = s_out
    rem_d = d_in
    f2_used = {}
    keys = list(rem_s) if len(rem_s) <= len(rem_d) else list(rem_d)
    for w in keys:
        sw = rem_s.get(w)
        if sw:
            dw = rem_d.get(w)
            if dw:
                p = sw if sw < dw else dw
                flow += p
                f2_used[w] = p
                if sw > p:
                    rem_s[w] = sw - p
                else:
                    del rem_s[w]
                if dw > p:
                    rem_d[w] = dw - p
                else:
                    del rem_d[w]
    target = base_flow + limit
    if flow == target:
        return flow

    # Fast 3-hop drain on adj[u]
    if rem_s and rem_d:
        ad = None
        for u in list(rem_s):
            au = adj.get(u)
            if not au:
                continue
            su = rem_s[u]
            pushed_u = 0
            del_vs = None
            for v, c in au.items():
                dv = rem_d.get(v)
                if dv:
                    p = su if su < dv else dv
                    if c < p:
                        p = c
                    if p:
                        su -= p
                        pushed_u += p
                        flow += p
                        if c == p:
                            if del_vs is None:
                                del_vs = [v]
                            else:
                                del_vs.append(v)
                        else:
                            au[v] = c - p
                        av = adj.get(v)
                        if av is None:
                            adj[v] = {u: p}
                        else:
                            av[u] = av.get(u, 0) + p
                        if ad is None:
                            ad = adj.get(db)
                            if ad is None:
                                ad = {}
                                adj[db] = ad
                        ad[v] = ad.get(v, 0) + p
                        if dv > p:
                            rem_d[v] = dv - p
                        else:
                            del rem_d[v]
                        if flow == target:
                            return flow
                        if su == 0:
                            break
            if pushed_u:
                if del_vs:
                    for v in del_vs:
                        del au[v]
                au[sb] = au.get(sb, 0) + pushed_u
                if su:
                    rem_s[u] = su
                else:
                    del rem_s[u]
    if flow == target:
        return flow

    if rem_s:
        adj[sb] = rem_s
    for u, c in rem_d.items():
        au = adj.get(u)
        if au is None:
            adj[u] = {db: c}
        else:
            au[db] = au.get(db, 0) + c
    if f2_used:
        ad = adj.get(db)
        if ad is None:
            ad = {}
            adj[db] = ad
        for w, p in f2_used.items():
            ad[w] = ad.get(w, 0) + p
            aw = adj.get(w)
            if aw is None:
                adj[w] = {sb: p}
            else:
                aw[sb] = aw.get(sb, 0) + p

    # Series-parallel deg(in=1, out=1) peel on sparse graphs
    if n_edges <= 4 * n and n >= 8:
        radj = {}
        for u, au in adj.items():
            for v in au:
                rv = radj.get(v)
                if rv is None:
                    radj[v] = {u}
                else:
                    rv.add(u)
        q = [v for v in adj if v != sb and v != db and len(adj[v]) == 1 and len(radj.get(v, ())) == 1]
        while q:
            v = q.pop()
            if v == sb or v == db:
                continue
            av = adj.get(v)
            rv = radj.get(v)
            if not av or not rv or len(av) != 1 or len(rv) != 1:
                continue
            w, c2 = next(iter(av.items()))
            u = next(iter(rv))
            if u == w or u == v or w == v:
                continue
            au = adj.get(u)
            if not au or v not in au:
                continue
            c1 = au.pop(v)
            rw = radj.get(w)
            if rw:
                rw.discard(v)
            del adj[v]
            del radj[v]
            if not (u == db or w == sb):
                cn = c1 if c1 < c2 else c2
                au[w] = au.get(w, 0) + cn
                if rw is None:
                    radj[w] = {u}
                else:
                    rw.add(u)
                if u != sb and u != db and len(au) == 1 and len(radj.get(u, ())) == 1:
                    q.append(u)
                aw = adj.get(w)
                if w != sb and w != db and aw and len(aw) == 1 and len(radj.get(w, ())) == 1:
                    q.append(w)

    return flow + _dinic(sb, db, adj, target - flow)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = posix.listdir(in_dir)[0]
    fd = posix.open(in_dir + "/" + name, posix.O_RDONLY)
    chunks = []
    while True:
        b = posix.read(fd, 65536)
        if not b:
            break
        chunks.append(b)
    posix.close(fd)
    data = chunks[0] if len(chunks) == 1 else b"".join(chunks)

    toks = data.split()
    tc = int(toks[0])
    pos = 1
    out = []
    for _ in range(tc):
        n = int(toks[pos])
        m = int(toks[pos + 1])
        sb = toks[pos + 2]
        db = toks[pos + 3]
        pos += 4
        if m == 0:
            out.append("0")
            continue
        end = pos + m * 3
        out.append(str(_solve_one(sb, db, n, toks[pos:end:3], toks[pos + 1:end:3], toks[pos + 2:end:3])))
        pos = end
    raw = ("\n".join(out) + "\n").encode()
    fd = posix.open(out_dir + "/" + name[:-3] + ".out", posix.O_WRONLY | posix.O_CREAT | posix.O_TRUNC, 0o644)
    view = memoryview(raw)
    w = 0
    tot = len(raw)
    while w < tot:
        w += posix.write(fd, view[w:])
    posix.close(fd)


if __name__ == "__main__":
    main()
