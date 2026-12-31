#!/usr/bin/env python3
"""
fade_and_return_test.py -- what fades, what the inside gauge sees, and what brings it back
STATUS: PROPOSED instrument, co-authored (2026-12-27). CC0. stdlib only. Doc: ../WAY_BACK.md

WHAT IT ADDS to tail_gauge_recovery_test.py: that test counts words in a bigram table, so it has no
weights, no step size and no "relearns faster than one that never knew it". This one is a two-layer
net (keys -> tanh -> answers) that learns OLD facts, some shown often and some rarely, then NEW facts.

PREDICTIONS, written before the first run (2026-12-27); results in ../WAY_BACK.md, misses kept:
  P1 rarely shown facts fade further than often shown ones
  P2 the inside gauge leaves its normal band before the answers fall below 90%
  P3 at equal path (rate x steps), smaller steps keep more of the old
  P4 a fixed budget of old examples mixed in evenly beats the same budget in one block afterwards,
     scored on old-rare AND new together
  P5 relearning is faster than in a twin that never had those facts, and the lead shrinks the longer
     the new learning ran
  P6 a pull toward the snapshot keeps the inside gauge low
Added after a one-seed trial showed the normal band at zero, before the full run:
  P7 a band taken from "same stream, nothing new" cries wolf: safe new learning (old mixed in, nothing
     lost) leaves it too. A band taken from safe new learning at the same step count will separate

ALSO HERE: --twostarts, a proof by example on the bigram collapse of tail_gauge_recovery_test.py:
two different originals that leave the same leftover, so nothing worked out from the leftover alone
can say which one it came from.

SCOPE: a mechanism toy, about 1,500 weights, arbitrary facts with nothing to deduce one from another.
Says nothing about the size of any effect in a language model.
USAGE  python3 fade_and_return_test.py [seeds]        default 8, about 25 s of one core per seed
       python3 fade_and_return_test.py --selftest
       python3 fade_and_return_test.py --twostarts       needs tail_gauge_recovery_test.py beside it
       python3 fade_and_return_test.py --tailarms        same; reruns that test's recovery arms on ten seeds
"""
import math, random, statistics as st, sys

D, H, V = 24, 24, 40                    # key width, hidden width, number of answers
N_COMMON, N_RARE, N_NEW, OFTEN = 12, 24, 36, 6
SHARE, RATE = 0.2, 0.15                 # part every key has in common; base step size

def unit(rng, n):
    x = [rng.gauss(0, 1) for _ in range(n)]; s = math.sqrt(sum(a * a for a in x)); return [a / s for a in x]

def facts(rng, mu, n):
    out = []
    for _ in range(n):
        e = unit(rng, D)
        out.append(([math.sqrt(SHARE) * m + math.sqrt(1 - SHARE) * x for m, x in zip(mu, e)], rng.randrange(V)))
    return out

class Net:
    def __init__(self, rng=None, src=None):
        if src: self.a = [r[:] for r in src.a]; self.b = [r[:] for r in src.b]
        else:
            self.a = [[rng.gauss(0, 1 / math.sqrt(D)) for _ in range(D)] for _ in range(H)]
            self.b = [[rng.gauss(0, 1 / math.sqrt(H)) for _ in range(H)] for _ in range(V)]
    def hidden(self, k): return [math.tanh(2 * sum(map(float.__mul__, r, k))) for r in self.a]
    def logits(self, h): return [sum(map(float.__mul__, r, h)) for r in self.b]
    def step(self, k, y, rate, home=None, pull=0.0):
        h = self.hidden(k); z = self.logits(h); m = max(z)
        p = [math.exp(v - m) for v in z]; s = sum(p); g = [v / s for v in p]; g[y] -= 1.0
        back = [0.0] * H
        for r, gi in zip(self.b, g):
            if abs(gi) > 1e-5:
                for j in range(H): back[j] += gi * r[j]
        for i, gi in enumerate(g):
            if abs(gi) > 1e-5:
                c = rate * gi; r = self.b[i]; self.b[i] = [w - c * x for w, x in zip(r, h)]
        for i in range(H):
            c = rate * back[i] * 2 * (1 - h[i] * h[i]); self.a[i] = [w - c * x for w, x in zip(self.a[i], k)]
        if pull:
            c = rate * pull
            self.a = [[w - c * (w - o) for w, o in zip(r, q)] for r, q in zip(self.a, home.a)]
            self.b = [[w - c * (w - o) for w, o in zip(r, q)] for r, q in zip(self.b, home.b)]

def right(net, fs):
    n = 0
    for k, y in fs:
        z = net.logits(net.hidden(k)); n += z[y] == max(z)
    return n / len(fs)

def drift(net, home, probe):
    """1 - linear CKA between hidden states now and at the snapshot, on a fixed probe set."""
    def cen(M):
        c = [sum(x) / len(M) for x in zip(*M)]; return [[a - b for a, b in zip(r, c)] for r in M]
    X = cen([net.hidden(k) for k, _ in probe]); Y = cen([home.hidden(k) for k, _ in probe])
    gram = lambda M: [[sum(map(float.__mul__, r, q)) for q in M] for r in M]
    K, L = gram(X), gram(Y); dot = lambda P, Q: sum(sum(map(float.__mul__, r, q)) for r, q in zip(P, Q))
    return 1 - dot(K, L) / math.sqrt(dot(K, K) * dot(L, L))

def train(net, pool, steps, rate, rng, watch=None, every=0, **kw):
    log = []
    for t in range(1, steps + 1):
        k, y = rng.choice(pool); net.step(k, y, rate, **kw)
        if every and t % every == 0: log.append((t,) + watch(net))
    return log

def steps_to(net, goal, others, rate, rng, cap=4000, bar=0.9):
    """Steps of training on `goal` alone until `bar` of it is right."""
    net = Net(src=net)
    for t in range(0, cap + 1, 12):
        if right(net, goal) >= bar: return t
        for _ in range(12):
            k, y = rng.choice(goal); net.step(k, y, rate)
    return cap

def world(seed):
    rng = random.Random(seed); mu = unit(rng, D)
    return rng, facts(rng, mu, N_COMMON), facts(rng, mu, N_RARE), facts(rng, mu, N_NEW)

def run(seed, long=(300, 1200, 4800, 19200)):
    rng, common, rare, new = world(seed); old = common + rare; stream = common * OFTEN + rare
    start = Net(rng); home = Net(src=start); train(home, stream, 9000, RATE, rng)
    twin = Net(src=start); train(twin, common * OFTEN, 9000, RATE, rng)      # never had the rare facts
    out = {"learned common": right(home, common), "learned rare": right(home, rare)}
    # normal band: keep learning the SAME stream; the 95th percentile of its drift is "normal"
    calm = [x[1] for s in range(3) for x in train(Net(src=home), stream, 1200, RATE, random.Random(9 * seed + s),
            lambda n: (drift(n, home, old),), 60)]
    band = sorted(calm)[int(.95 * len(calm))]; out["normal band"] = band
    net = Net(src=home)
    log = train(net, new, 1200, RATE, random.Random(seed), lambda n: (drift(n, home, old), right(n, old)), 10)
    out["alarm, same stream"] = next((t for t, d, _ in log if d > band), 1200)
    # band from SAFE new learning: every other step is an old fact, so nothing old is lost
    safe = []
    for s in range(9):                                                   # 6 build the band, 3 are held out
        n, r = Net(src=home), random.Random(77 * seed + s); row = []
        for t in range(1, 1201):
            for pool in (new, stream): k, y = r.choice(pool); n.step(k, y, RATE)
            if t % 10 == 0: row.append(drift(n, home, old))
        safe.append(row); out["safe learning keeps"] = right(n, old)
    out["safe learning drift"] = st.mean(r[-1] for r in safe)
    out["safe leaves 1st band"] = st.mean(max(r) > band for r in safe)
    top = list(map(max, zip(*safe[:6])))
    out["safe leaves 2nd band"] = st.mean(any(d > m for d, m in zip(r, top)) for r in safe[6:])
    out["safe over 2nd at end"] = st.mean(r[-1] > top[-1] for r in safe[6:])
    out["alarm, safe learning"] = next((t for (t, d, _), m in zip(log, top) if d > m), 1200)
    out["over 2nd band at end"] = float(log[-1][1] > top[-1])
    out["answers < 90% at"] = next((t for t, _, a in log if a < .9), 1200)
    out["alarm lead (steps)"] = out["answers < 90% at"] - out["alarm, safe learning"]
    out["alarm came first"] = float(out["alarm lead (steps)"] > 0)
    # step size at equal path; pull; dose
    path, budget = RATE * 1200, 120
    def arm(name, n): out[name] = (right(n, common), right(n, rare), right(n, new), drift(n, home, old))
    for f in (4, 1, .25):
        n = Net(src=home); train(n, new, int(path / (RATE * f)), RATE * f, random.Random(seed)); arm("step x%g" % f, n)
    for lam in (.01, .05):
        n = Net(src=home); train(n, new, 1200, RATE, random.Random(seed), home=home, pull=lam); arm("pull %g" % lam, n)
    r2 = random.Random(seed + 5); doses = [r2.choice(rare) for _ in range(budget)]
    n = Net(src=home); r3 = random.Random(seed)
    for t in range(1200):
        k, y = r3.choice(new); n.step(k, y, RATE)
        if t % (1200 // budget) == 0: k, y = doses[t // (1200 // budget)]; n.step(k, y, RATE)
    arm("doses mixed in", n)
    for name, f in (("one block after", 1), ("one hard block after", 4)):
        n = Net(src=net)
        for k, y in doses: n.step(k, y, RATE * f)
        arm(name, n)
    # the way back, against the twin that never had the rare facts
    for L in long:
        a, b = Net(src=home), Net(src=twin)
        train(a, new, L, RATE, random.Random(seed + L)); train(b, new, L, RATE, random.Random(seed + L))
        out["back after %d" % L] = (right(a, rare), steps_to(a, rare, new, RATE, random.Random(1)),
                                    steps_to(b, rare, new, RATE, random.Random(1)), drift(a, home, old))
    return out

def table(rows):
    keys = list(rows[0]); md = st.median
    print("%-24s %8s %8s   %s" % ("one number per run", "median", "mean", "min to max"))
    for k in keys:
        v = [r[k] for r in rows]
        if not isinstance(v[0], tuple): print("  %-22s %8.4f %8.4f   %.4f to %.4f" % (k, md(v), st.mean(v), min(v), max(v)))
    print("\n%-22s %7s %7s %7s %7s" % ("after the new learning", "common", "rare", "new", "drift"))
    for k in keys:
        if isinstance(rows[0][k], tuple) and not k.startswith("back"):
            print("  %-20s %7.2f %7.2f %7.2f %7.3f" % ((k,) + tuple(st.mean(r[k][i] for r in rows) for i in range(4))))
    print("\n%-22s %9s %11s %11s %7s  faster in" % ("way back for the rare", "right now", "steps: had", "never had", "drift"))
    for k in keys:
        if k.startswith("back"):
            v = [r[k] for r in rows]
            print("  %-20s %9.2f %11.0f %11.0f %7.3f  %d of %d" % (k, st.mean(x[0] for x in v), md([x[1] for x in v]),
                  md([x[2] for x in v]), st.mean(x[3] for x in v), sum(x[1] < x[2] for x in v), len(v)))

def two_starts():
    """Swap two words that generation 1 never emits. The originals differ; everything downstream is identical."""
    import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import tail_gauge_recovery_test as T
    for seed in range(1, 6):
        rng = random.Random(seed); real = T.load_corpus(rng, 300); at = rng.getstate()
        kept = {w for x in T.BigramModel(real).sample(rng, len(real), 0.7) for w in x}
        lost = sorted({w for x in real for w in x} - kept)
        if len(lost) < 2: print("seed", seed, "VOID: fewer than two words lost in generation 1"); continue
        u, v = lost[:2]; other = [[v if w == u else u if w == v else w for w in x] for x in real]
        ends = []
        for start in (real, other): rng.setstate(at); ends.append(T.collapse(start, rng))
        print("seed %d: %d words lost in generation 1; swapped %s and %s in %d sentences; originals equal: %s; leftovers equal: %s"
              % (seed, len(lost), u, v, sum(a != b for a, b in zip(real, other)), real == other, ends[0] == ends[1]))

def tail_arms():
    """The recovery arms tail-gauge-recovery.md lists but does not ship, over ten seeds. "10%" = 160 of the
    1,600 original training sentences, added to the collapsed set."""
    import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import tail_gauge_recovery_test as T
    def targeted(left, real, n):
        have, pool, out = {w for x in left for w in x}, list(real), []
        for _ in range(n):
            x = pool.pop(max(range(len(pool)), key=lambda i: len(set(pool[i]) - have))); out.append(x); have |= set(x)
        return out
    got = {}
    for seed in range(42, 52):
        rng = random.Random(seed); c = T.load_corpus(rng); rng.shuffle(c); cut = int(.8 * len(c))
        real, hold = c[:cut], c[cut:]; left = T.collapse(real, rng); n = cut // 10; r = random.Random(1000 + seed)
        arms = {"collapsed": left, "own output, T 1.5": T.BigramModel(left).sample(r, len(left), 1.5),
                "1% real, random": left + r.sample(real, n // 10), "10% real, random": left + r.sample(real, n),
                "1% real, aimed at gaps": left + targeted(left, real, n // 10),
                "10% real, aimed at gaps": left + targeted(left, real, n), "all real back": left + real}
        for k, v in arms.items():
            g = T.tail_stats(T.BigramModel(v), hold, random.Random(7), T.VOCAB); got.setdefault(k, []).append((g["rare_coverage"], g["heldout_nll"]))
    print("%-25s %6s %16s %12s" % ("arm (10 seeds)", "rare", "min to max", "heldout nll"))
    for k, v in got.items():
        a = [x[0] for x in v]; print("%-25s %6.3f   %.3f to %.3f %12.2f" % (k, st.mean(a), min(a), max(a), st.mean(x[1] for x in v)))

def selftest():
    rng, c, r, n = world(3); a = Net(rng); b = Net(src=a)
    checks = [("copy is exact, drift 0", abs(drift(a, b, c + r)) < 1e-9)]
    train(a, r, 200, RATE, rng); checks.append(("training moves the copy only", drift(a, b, c + r) > 1e-4 and right(b, r) < .5))
    k, y = r[0]; eps = 1e-5; q = Net(src=b)                      # gradient check on one inner weight
    def loss(m):
        z = m.logits(m.hidden(k)); t = max(z); return math.log(sum(math.exp(v - t) for v in z)) - (z[y] - t)
    q.a[1][2] += eps; up = loss(q); q.a[1][2] -= 2 * eps; num = (up - loss(q)) / (2 * eps)
    s = Net(src=b); s.step(k, y, 1e-4); checks.append(("gradient matches finite difference", abs((b.a[1][2] - s.a[1][2]) / 1e-4 - num) < 1e-3))
    for name, ok in checks: print("ok  " if ok else "FAIL", name)
    return all(ok for _, ok in checks)

if __name__ == "__main__":
    if "--selftest" in sys.argv: sys.exit(0 if selftest() else 1)
    if "--twostarts" in sys.argv: two_starts(); sys.exit(0)
    if "--tailarms" in sys.argv: tail_arms(); sys.exit(0)
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    from multiprocessing import Pool
    with Pool() as pool: table(pool.map(run, range(1, n + 1)))
