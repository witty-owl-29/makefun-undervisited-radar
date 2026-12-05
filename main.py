# Undervisited Radar: ranks under-visited games by breakout probability
# (gradient-boosted trees over trend/projection features; list length
# maximises expected DCG). Usage: main.py <in> <out> or /input -> /output.
import glob, json, os, sys
from bisect import bisect_left
from math import exp, isfinite, log, log1p, log2, sqrt
from statistics import median

F0 = -3.5023
TREES = [[31,.15,[25,1.24,[13,1.82,-.08,.02],[18,-.02,-.02,.25]],[6,.9,[11,.33,.08,1.03],-.03]],[26,-.05,[29,6.64,[13,1.81,-.08,.05],[1,5.49,.21,-.01]],[7,-.28,-.03,[32,-2.12,.05,.65]]],[17,-.16,[25,1.31,[13,1.82,-.08,.02],[20,.37,.18,-.04]],[7,-.3,-.04,[21,.43,-.03,.38]]],[17,-.16,[22,.5,[11,1.17,-.08,.03],[29,5.73,-.03,.19]],[7,-.3,-.04,[21,.43,-.03,.27]]],[17,-.16,[22,.5,[27,2.36,-.08,-.01],[18,-.02,-.03,.17]],[13,.72,[4,.25,-.05,.06],[28,0,-.03,.24]]],[17,-.16,[29,6.83,[13,1.82,-.08,.04],[5,.73,-.04,.18]],[8,.52,-.03,[21,.43,-.03,.18]]],[26,-.05,[29,6.64,[18,0,-.09,-.02],[0,6.32,.16,-.02]],[5,.5,.18,[18,.02,-.04,.08]]],[17,-.16,[10,.11,[11,.45,-.02,.15],[9,.19,-.02,-.09]],[11,.45,[16,-.29,-.04,.08],[5,.65,.17,0]]],[16,-1.44,[29,6.83,[13,1.81,-.08,.03],[20,.42,.15,-.04]],[7,-.3,-.06,[24,6.85,.14,-.02]]],[15,-2.55,[18,.14,[5,.18,-.02,-.09],[24,4.45,-.07,.06]],[7,-.43,-.08,[11,.45,0,.14]]],[21,.37,[9,.1,[19,0,.05,-.03],-.08],[7,-.43,-.08,[18,-.17,-.07,.11]]],[26,.36,[13,1.18,[24,6.21,-.08,-.01],[8,.48,-.06,.07]],[5,.5,.13,.02]],[21,.37,[20,.26,[2,-.01,-.07,.1],-.08],[7,-.43,-.07,[18,-.17,-.06,.09]]],[8,.48,[9,.17,[3,.01,-.04,.07],-.09],[11,.45,[30,.95,-.07,.04],[18,-.02,-.02,.11]]],[21,.37,[20,.26,[2,-.01,-.06,.1],-.08],[7,-.43,-.07,[11,.45,-.01,.09]]],[18,0,[1,6.57,[23,.55,-.09,.02],[18,-.17,-.04,.07]],[14,4.1,[12,2.86,.01,.11],-.07]]]
W = [1 / log2(i + 2) for i in range(10)]
WC = [0.0]
for _w in W:
    WC.append(WC[-1] + _w)

def clip(x, a, b):
    return a if x < a else (b if x > b else x)

def num(x, default=0.0):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return default
    return v if isfinite(v) else default

def slope(d, lo=0, hi=None, l1=False):
    pts = [(i, log1p(d[i]) if l1 else log(d[i]))
           for i in range(lo, len(d) if hi is None else hi) if l1 or d[i] > 0]
    n = len(pts)
    if n < 2:
        return 0.0
    mx = sum(p[0] for p in pts) / n
    my = sum(p[1] for p in pts) / n
    den = sum((p[0] - mx) ** 2 for p in pts)
    return sum((p[0] - mx) * (p[1] - my) for p in pts) / den if den > 0 else 0.0

def theil(d):
    pts = [(i, log(d[i])) for i in range(len(d)) if d[i] > 0]
    ss = [(pts[j][1] - pts[i][1]) / (pts[j][0] - pts[i][0])
          for i in range(len(pts)) for j in range(i + 1, len(pts))]
    return (median(ss) if ss else 0.0), len(pts)

def proj(lvl, r0, drift, hl):
    lam = 0.5 ** (1.0 / hl)
    return lvl * sum(exp((t + 1) * drift + (r0 - drift) * (1 - lam ** (t + 1)) / (1 - lam))
                     for t in range(30))

def pct(sl, val):
    return bisect_left(sl, val) / max(1, len(sl))

def prob_of(f):
    z = F0
    for t in TREES:
        nd = t
        while isinstance(nd, list):
            nd = nd[2] if f[nd[0]] <= nd[1] else nd[3]
        z += nd
    return 1.0 / (1.0 + exp(-clip(z, -30, 30)))

def choose_k(ps):
    # Expected DCG for each list length k under independent breakouts.
    # D = Poisson-binomial dist of total breakouts; for pick i, the dist
    # of breakouts among the other games is D with Bernoulli(ps[i])
    # deconvolved out, giving E[score(k)] = sum_i W[i]*ps[i]*E[1/WC[..]].
    dist = [1.0]
    for p in ps:
        nd = [0.0] * (min(45, len(dist)) + 1)
        for i, pr in enumerate(dist):
            nd[i] += pr * (1 - p)
            if i + 1 < len(nd):
                nd[i + 1] += pr * p
        dist = nd
    best_k = 0
    best = dist[0]
    for k in range(1, 11):
        if k > len(ps):
            break
        tot = 0.0
        for i in range(k):
            p = ps[i]
            dm = [0.0] * len(dist)
            dm[0] = dist[0] / (1 - p)
            for h in range(1, len(dist)):
                dm[h] = (dist[h] - dm[h - 1] * p) / (1 - p)
            tot += W[i] * p * sum(dm[b] / WC[max(k, min(b + 1, 10))]
                                  for b in range(len(dm)))
        if tot > best:
            best = tot
            best_k = k
    return best_k

def rank_snapshot(data):
    games = []
    seen = set()
    raw = data.get("games") if isinstance(data, dict) else None
    if isinstance(raw, list):
        for g in raw:
            if not isinstance(g, dict):
                continue
            gid = g.get("id")
            if not isinstance(gid, str) or not gid or gid in seen:
                continue
            seen.add(gid)
            d = g.get("daily_visits")
            d = [max(0.0, num(x)) for x in d] if isinstance(d, list) else []
            games.append((gid, max(0.0, num(g.get("visits"))),
                          max(0.0, num(g.get("favorites"))),
                          max(0.0, num(g.get("avg_session_min"))),
                          num(g.get("days_since_release"), 14), d or [0.0]))
    est = [g for g in games if g[1] >= 25000]
    drift = median([slope(g[5], l1=True) for g in est]) if est else 0.0
    elig = [g for g in games if g[1] < 25000]
    if not elig:
        return []
    pps = []
    for g in elig:
        d = g[5]
        ts, na = theil(d)
        m3 = sum(d[-3:]) / min(3, len(d))
        lvl = max(median(d[-5:]), 0.4 * m3)
        need = max(1.0, 100000 - g[1])
        w = na / (na + 4.0)
        tss = ts * w + 0.03 * (1 - w)
        pc = lambda r, h: log((proj(lvl, r, drift, h) + 1) / need)
        r0s = clip(tss, -0.05, 0.35)
        pps.append((ts, na, tss, m3, lvl, need, pc(r0s, 12), pc(r0s, 10000)))
    if len(elig) < 8:
        # Percentile features are meaningless for a handful of games;
        # fall back to the raw growth projection.
        cand = sorted(((g[0], pp[7]) for g, pp in zip(elig, pps) if pp[7] > 0),
                      key=lambda t: -t[1])
        return [c[0] for c in cand[:10]]
    tss_l = sorted(pp[0] for pp in pps)
    m3s_l = sorted(sum(g[5][-3:]) for g in elig)
    favs_l = sorted(g[2] / max(1.0, g[1]) for g in elig)
    sesss_l = sorted(g[3] for g in elig)
    pcs_l = sorted(pp[6] for pp in pps)
    scored = []
    for g, pp in zip(elig, pps):
        gid, v, fav, sess, age, d = g
        ts, na, tss, m3, lvl, need, pc12s, pc60 = pp
        n = len(d)
        av = [x for x in d if x > 0]
        base = max(median(d[:max(1, n - 3)]) if n > 3 else median(d), 1.0)
        mj = max([log(d[i] / d[i - 1]) for i in range(1, n)
                  if d[i] > 0 and d[i - 1] > 0] + [0.0])
        tp = sum(1 for i in range(1, n) if d[i] > 0 and d[i - 1] > 0)
        inc = sum(1 for i in range(1, n) if d[i] > d[i - 1] > 0)
        mu = sum(av) / len(av) if av else 0.0
        cv = sqrt(sum((x - mu) ** 2 for x in av) / len(av)) / mu if mu > 0 else 0.0
        favr = fav / max(1.0, v)
        r0 = clip(ts, -0.05, 0.35)
        stayz = pct(favs_l, favr) + pct(sesss_l, sess)
        young = age <= 4
        lm3 = log1p(m3)
        lsess = log1p(sess)
        hl = 4 + 14 * min(1.0, max(0.0, (favr * 10 + lsess / 2) / 2))
        pc = lambda r, h: log((proj(lvl, r, drift, h) + 1) / need)
        C = lambda x: clip(x, -0.6, 0.6)
        f = [
            lm3, log1p(lvl), C(slope(d)), C(slope(d, 0, max(0, n - 3))),
            sum(1 for x in d if x > 2.5 * base) / 14.0,
            sum(sorted(d)[-2:]) / sum(d) if sum(d) > 0 else 0.0, clip(mj, 0, 4),
            clip(log((d[-1] + 1) / (max(d) + 1)), -3, 0),
            inc / tp if tp else 0.5, clip(cv, 0, 3), len(av) / 14.0,
            favr * 10, lsess, stayz, log1p(age), log((m3 * 30 + 30) / need),
            pc(r0, 5), pc(r0, 30), drift * 10, C(ts - drift),
            pct(tss_l, ts), pct(m3s_l, m3), age == 1,
            C(slope(d, l1=True)), log1p(mu) if av else 0.0,
            young * stayz, pc(r0, hl), favr * 10 * lsess,
            young * drift * 10, young * (lm3 + stayz),
            pct(pcs_l, pc12s), pc60,
            pc(clip(tss - 0.35 / sqrt(max(1, na)), -0.05, 0.35), 12),
        ]
        scored.append((gid, prob_of(f)))
    scored.sort(key=lambda t: -t[1])
    ps_raw = [p for _, p in scored]
    if drift <= -0.016 and sum(ps_raw) < 3.6 and ps_raw[0] < 0.65:
        return []
    ps = [min(0.95, p) for p in ps_raw]
    return [scored[i][0] for i in range(choose_k(ps))]

def process(in_path, out_path):
    ranked = []
    try:
        with open(in_path, encoding="utf-8") as fh:
            ranked = rank_snapshot(json.load(fh))
    except Exception:
        ranked = []
    with open(out_path, "w") as fh:
        json.dump({"ranked": ranked}, fh)

if __name__ == "__main__":
    argv = sys.argv
    if len(argv) >= 3:
        process(argv[1], argv[2])
    else:
        for path in sorted(glob.glob("/input/*.in")):
            os.makedirs("/output", exist_ok=True)
            stem = os.path.splitext(os.path.basename(path))[0]
            process(path, os.path.join("/output", stem + ".out"))
