"""Primary, secondary, sensitivity and negative-control estimates, then the mechanical decision rule. Bootstrap seed 20261215, 2,000 resamples, review clusters."""
import json, numpy as np, pandas as pd
E = pd.read_csv("results/eligible_analyses.csv")
OBS = pd.read_csv("results/observed_metafor.csv"); PM = pd.read_csv("results/perm_main.csv"); PC = pd.read_csv("results/perm_control.csv")
NB, BSEED = 2000, 20261215
reviews = sorted(E.review.unique()); ridx = {r: i for i, r in enumerate(reviews)}
rng = np.random.default_rng(BSEED)
COUNTS = np.stack([np.bincount(rng.integers(0, len(reviews), len(reviews)), minlength=len(reviews)) for _ in range(NB)]).astype(float)

def est(df, sig, e, label):
    """df rows = analyses in the set; sig = 0/1 observed significance, e = per-analysis benchmark proportion."""
    n = len(df)
    if n == 0: return dict(label=label, n_analyses=0)
    ri = df.review.map(ridx).to_numpy()
    sa = np.bincount(ri, weights=sig, minlength=len(reviews)); ea = np.bincount(ri, weights=e, minlength=len(reviews)); na = np.bincount(ri, minlength=len(reviews)).astype(float)
    O, Ee = sig.mean(), e.mean(); S, EE, N = COUNTS @ sa, COUNTS @ ea, COUNTS @ na
    ok = (EE > 0) & (N > 0); R = S[ok] / EE[ok]; D = 100 * (S[ok] / N[ok] - EE[ok] / N[ok])
    return dict(label=label, n_analyses=int(n), n_reviews=int(df.review.nunique()), O=float(O), E=float(Ee), R=float(O / Ee) if Ee > 0 else None,
                R_lo=float(np.percentile(R, 2.5)), R_hi=float(np.percentile(R, 97.5)), O_minus_E_pp=float(100 * (O - Ee)),
                diff_lo=float(np.percentile(D, 2.5)), diff_hi=float(np.percentile(D, 97.5)), boot_valid=int(ok.sum()))

def build(P, pcol, obs_p, obs_ok, sufE, thr, label_prefix=""):
    M = E.merge(P[["ma_id", "n_conv", "E05", "E01", "E05_fe", "E01_fe"]], on="ma_id").merge(obs_p, on="ma_id")
    M["sig"] = (M.p < thr).astype(float); M["e"] = M[sufE]
    M["perm_ok"] = M.n_conv >= 900
    return M

def primary_set(P, obs, p_col, ok_col):
    O = obs[["ma_id", p_col, ok_col]].rename(columns={p_col: "p", ok_col: "ok"})
    M = E.merge(P[["ma_id", "n_conv", "E05", "E01", "E05_fe", "E01_fe"]], on="ma_id").merge(O, on="ma_id")
    drop_obs = int((M.ok != 1).sum()); drop_perm = int(((M.ok == 1) & (M.n_conv < 900)).sum())
    return M[(M.ok == 1) & (M.n_conv >= 900)].copy(), drop_obs, drop_perm

OBSM = OBS.rename(columns={"conv": "ok"})
M, dobs, dperm = primary_set(PM, OBSM, "p_reml", "ok")
OBSM2 = OBS[["ma_id", "p_fe"]].copy(); M = M.merge(OBSM2, on="ma_id")
res = dict(dropped_observed_nonconvergence=dobs, dropped_permutation_lt90pct_converged=dperm, n_eligible=len(E))
def S(df, sig_p, thr, ecol, label): return est(df, (df[sig_p] < thr).astype(float).to_numpy(), df[ecol].to_numpy(), label)
res["primary"] = S(M, "p", .05, "E05", "primary REML Wald, p<0.05")
sec = {}
for dt in ("binary", "continuous", "giv"): sec[f"type_{dt}"] = S(M[M.dtype == dt], "p", .05, "E05", f"type {dt}")
sec["subgroups_2"] = S(M[M.nsub == 2], "p", .05, "E05", "2 subgroups"); sec["subgroups_3plus"] = S(M[M.nsub >= 3], "p", .05, "E05", "3+ subgroups")
sec["studies_lt10"] = S(M[M.k < 10], "p", .05, "E05", "k<10"); sec["studies_ge10"] = S(M[M.k >= 10], "p", .05, "E05", "k>=10")
res["secondary_strata"] = sec
sen = {}
sen["a_fixed_effect_Qbetween"] = S(M, "p_fe", .05, "E05_fe", "(a) FE Q-between p<0.05")
sen["b_p_lt_0.01"] = S(M, "p", .01, "E01", "(b) REML Wald p<0.01")
sen["c_k_ge4"] = S(M[M.k >= 4], "p", .05, "E05", "(c) k>=4")
one = M.sort_values(["review", "number", "group"]).groupby("review").head(1)
sen["d_one_per_review"] = S(one, "p", .05, "E05", "(d) one analysis per review (smallest analysis number)")
big = E.groupby("review").size(); keep = big[big <= 20].index
sen["e_excl_reviews_gt20"] = S(M[M.review.isin(keep)], "p", .05, "E05", "(e) excluding reviews with >20 eligible analyses")
res["sensitivity"] = sen
# negative control
C, cdobs, cdperm = primary_set(PC, PC.assign(ok=PC.obs_conv, p=PC.obs_p_reml), "p", "ok")
res["negative_control"] = S(C, "p", .05, "E05", "negative control"); res["negative_control"].update(dropped_observed=cdobs, dropped_perm=cdperm)
cc = res["negative_control"]
res["negative_control"]["ci_within_0.90_1.10"] = bool(cc["R_lo"] >= .90 and cc["R_hi"] <= 1.10)
res["negative_control"]["ci_overlaps_0.90_1.10"] = bool(cc["R_hi"] >= .90 and cc["R_lo"] <= 1.10)
res["negative_control"]["test_fails_control_literal"] = not res["negative_control"]["ci_overlaps_0.90_1.10"]   # "interval excludes 0.90 to 1.10"
p = res["primary"]
res["decision"] = "Excess" if p["R_lo"] > 1.10 else ("No excess" if (p["R_lo"] >= .90 and p["R_hi"] <= 1.10) else "Inconclusive")
res["software"] = dict(numpy=np.__version__)
json.dump(res, open("results/results.json", "w"), indent=1)
M[["ma_id", "review", "dtype", "k", "nsub", "p", "p_fe", "n_conv", "E05", "E01", "E05_fe"]].to_csv("results/per_analysis_results.csv", index=False)
print(json.dumps(res, indent=1))
