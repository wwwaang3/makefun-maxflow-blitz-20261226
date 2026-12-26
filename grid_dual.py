def grid_dual(n, s_out, d_in, adj, base_flow):
    # Strictly verify an exact R x C 4-neighbor grid (R >= 2, C >= 2)
    # with S feeding one side and D fed by the opposite side.
    # Integer vertex IDs (0..n-1). Returns exact base_flow + directed Hassin dual
    # shortest path (TOP -> BOT), or None on any mismatch.
    rs = len(s_out)
    if rs < 2 or len(d_in) != rs:
        return None
    s_set = set(s_out)
    d_set = set(d_in)
    if not s_set.isdisjoint(d_set):
        return None

    undir = [None] * n
    n_active = 0
    for u in range(n):
        au = adj[u]
        if not au:
            continue
        su = undir[u]
        if su is None:
            su = set()
            undir[u] = su
            n_active += 1
        for v in au:
            su.add(v)
            sv = undir[v]
            if sv is None:
                undir[v] = {u}
                n_active += 1
            else:
                sv.add(u)

    ends = []
    for v in s_set:
        nv = undir[v]
        if not nv:
            return None
        ds = len(nv & s_set)
        dt = len(nv)
        if ds == 1 and dt == 2:
            ends.append(v)
        elif not (ds == 2 and dt == 3):
            return None
    if len(ends) != 2:
        return None

    col0 = [ends[0]]
    seen = {ends[0]}
    prev, cur = -1, ends[0]
    for _ in range(rs - 1):
        ns = [v for v in (undir[cur] & s_set) if v != prev]
        if len(ns) != 1 or ns[0] in seen:
            return None
        prev, cur = cur, ns[0]
        col0.append(cur)
        seen.add(cur)
    if cur != ends[1]:
        return None

    grid = [col0]
    c = 0
    while True:
        cc = grid[c]
        pc = grid[c - 1] if c > 0 else None
        if cc[0] in d_set:
            if set(cc) != d_set or len(seen) != n_active:
                return None
            for r in range(rs):
                exp = {pc[r]}
                if r > 0:
                    exp.add(cc[r - 1])
                if r + 1 < rs:
                    exp.add(cc[r + 1])
                if undir[cc[r]] != exp:
                    return None
            break
        if not d_set.isdisjoint(cc):
            return None
        nc_col = []
        for r in range(rs):
            exp = {pc[r]} if pc is not None else set()
            if r > 0:
                exp.add(cc[r - 1])
            if r + 1 < rs:
                exp.add(cc[r + 1])
            rem = undir[cc[r]] - exp
            if len(rem) != 1:
                return None
            w = next(iter(rem))
            if w in seen:
                return None
            seen.add(w)
            nc_col.append(w)
        for r in range(rs):
            exp = {nc_col[r]}
            if pc is not None:
                exp.add(pc[r])
            if r > 0:
                exp.add(cc[r - 1])
            if r + 1 < rs:
                exp.add(cc[r + 1])
            if undir[cc[r]] != exp:
                return None
        grid.append(nc_col)
        c += 1

    nc = c + 1
    if nc < 2:
        return None
    ws = nc + 1
    nf = 2 + (rs - 1) * ws
    if nf >= 4096:
        return None

    dual = [[] for _ in range(nf)]
    for r in range(rs):
        ft = 0 if r == 0 else 2 + (r - 1) * ws
        fb = 1 if r + 1 == rs else 2 + r * ws
        dual[ft].append((fb, s_out[grid[0][r]]))
        dual[ft if ft < 2 else ft + nc].append((fb if fb < 2 else fb + nc, d_in[grid[nc - 1][r]]))
    for fc in range(1, nc):
        gl, gr = grid[fc - 1], grid[fc]
        for r in range(rs):
            u, v = gl[r], gr[r]
            ft = 0 if r == 0 else 2 + (r - 1) * ws + fc
            fb = 1 if r + 1 == rs else 2 + r * ws + fc
            dual[ft].append((fb, adj[u].get(v, 0)))
            dual[fb].append((ft, adj[v].get(u, 0)))
    for fc in range(nc):
        col = grid[fc]
        for r in range(rs - 1):
            u, v = col[r], col[r + 1]
            fw = 2 + r * ws + fc
            fe = fw + 1
            dual[fe].append((fw, adj[u].get(v, 0)))
            dual[fw].append((fe, adj[v].get(u, 0)))

    dist = [1 << 62] * nf
    dist[0] = 0
    heap = [0]
    while heap:
        item = heap[0]
        last = heap.pop()
        if heap:
            heap[0] = last
            hl, i = len(heap), 0
            while True:
                l = (i << 1) + 1
                if l >= hl:
                    break
                ri = l + 1
                sm = ri if ri < hl and heap[ri] < heap[l] else l
                if last <= heap[sm]:
                    break
                heap[i] = heap[sm]
                i = sm
            heap[i] = last
        du, u = item >> 12, item & 4095
        if du != dist[u]:
            continue
        if u == 1:
            return base_flow + du
        for v, w in dual[u]:
            nd = du + w
            if nd < dist[v]:
                dist[v] = nd
                val = (nd << 12) | v
                j = len(heap)
                heap.append(val)
                while j:
                    p = (j - 1) >> 1
                    pv = heap[p]
                    if val >= pv:
                        break
                    heap[j] = pv
                    j = p
                heap[j] = val
    return base_flow
