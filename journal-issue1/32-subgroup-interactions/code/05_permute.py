"""Permutation benchmark (1,000 random relabellings per analysis; seed 20261211) for the real data and the negative control.
Per-analysis RNG: SeedSequence([20261211, stream, index-in-ma_id-sorted-list]); stream 0 = main, stream 1 = control relabelling,
control pair reassignment uses default_rng([20261211, 2])."""
import sys, pickle, time, json, numpy as np, pandas as pd
sys.path.insert(0, "code"); from fast import test_p
SCR = sys.argv[1]; NPERM = 1000; SEED = 20261211
elig = pickle.load(open(SCR + "/elig_sorted.pkl", "rb"))
def codes_of(lab): return pd.factorize(lab)[0]
def relabel(c, rng, n):
    return np.take_along_axis(np.tile(c, (n, 1)), np.argsort(rng.random((n, len(c))), axis=1), axis=1)
def run(items, stream, tag):
    rows = []; t0 = time.time()
    for i, e in enumerate(items):
        c = codes_of(e["sub"]); rng = np.random.default_rng(np.random.SeedSequence([SEED, stream, i]))
        po, pfo, co, _ = test_p(e["yi"], e["vi"], c[None, :])
        pp, pfp, cp, _ = test_p(e["yi"], e["vi"], relabel(c, rng, NPERM))
        nc = int(cp.sum())
        rows.append(dict(ma_id=e["ma_id"], obs_p_reml=po[0], obs_p_fe=pfo[0], obs_conv=int(co[0]), n_conv=nc,
            E05=(pp[cp] < .05).mean() if nc else np.nan, E01=(pp[cp] < .01).mean() if nc else np.nan,
            E05_fe=(pfp < .05).mean(), E01_fe=(pfp < .01).mean()))
        if i % 50 == 0: open(SCR + f"/progress_{tag}.txt", "w").write(f"{tag} {i+1}/{len(items)} {time.time()-t0:.0f}s\n")
    open(SCR + f"/progress_{tag}.txt", "w").write(f"{tag} DONE {len(items)} {time.time()-t0:.0f}s\n")
    return pd.DataFrame(rows)
if sys.argv[2] == "main":
    run(elig, 0, "main").to_csv("results/perm_main.csv", index=False)
else:
    ctrl = [dict(e) for e in elig]; crng = np.random.default_rng([SEED, 2])
    for dt in ("binary", "continuous", "giv"):
        idx = [j for j, e in enumerate(ctrl) if e["dtype"] == dt]
        Y = np.concatenate([ctrl[j]["yi"] for j in idx]); V = np.concatenate([ctrl[j]["vi"] for j in idx])
        p = crng.permutation(len(Y)); pos = 0
        for j in idx:
            k = len(ctrl[j]["yi"]); ctrl[j]["yi"] = Y[p[pos:pos + k]]; ctrl[j]["vi"] = V[p[pos:pos + k]]; pos += k
    run(ctrl, 1, "control").to_csv("results/perm_control.csv", index=False)
