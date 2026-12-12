import sys, pickle, json, numpy as np, pandas as pd
sys.path.insert(0, "code"); from fast import test_p
SCR = sys.argv[1]
elig = {e["ma_id"]: e for e in pickle.load(open(SCR + "/elig_sorted.pkl", "rb"))}
ids = sorted(elig); prng = np.random.default_rng(1)
val = sorted(np.random.default_rng(1).choice(len(ids), 300, replace=False).tolist())
perm = {}
for i, mid in enumerate(ids):                      # replicate the exact permutation draw order used in the export
    if i in val: perm[mid] = prng.permutation(elig[mid]["sub"])
res = {}
for tag in ["val_metafor", "val_metafor_tight"]:
    M = pd.read_csv(f"{SCR}/{tag}.csv"); rows = []
    for r in M.itertuples():
        e = elig[r.ma_id]; out = {}
        for nm, lab, pr, pf, cv in (("obs", e["sub"], r.p_reml, r.p_fe, r.conv), ("perm", perm[r.ma_id], r.pp_reml, r.pp_fe, r.pp_conv)):
            _, uniq = pd.factorize(lab); codes = pd.factorize(lab)[0][None, :]
            p, pfe, conv, tau2 = test_p(e["yi"], e["vi"], codes)
            out[nm] = dict(reml=abs(p[0] - pr) if cv == 1 else np.nan, fe=abs(pfe[0] - pf), conv_mf=int(cv), conv_fast=int(conv[0]),
                           sig_reml_disagree=int(cv == 1 and (p[0] < .05) != (pr < .05)))
        rows.append(dict(ma_id=r.ma_id, **{f"{n}_{k}": v for n, d in out.items() for k, v in d.items()}))
    R = pd.DataFrame(rows)
    res[tag] = dict(n=len(R),
        max_abs_p_diff_reml_obs=float(R.obs_reml.max()), max_abs_p_diff_reml_perm=float(R.perm_reml.max()),
        max_abs_p_diff_fe_obs=float(R.obs_fe.max()), max_abs_p_diff_fe_perm=float(R.perm_fe.max()),
        n_reml_diff_gt_1e6=int(((R.obs_reml > 1e-6) | (R.perm_reml > 1e-6)).sum()),
        conv_mismatch=int(((R.obs_conv_mf != R.obs_conv_fast) | (R.perm_conv_mf != R.perm_conv_fast)).sum()),
        sig05_disagreements=int(R.obs_sig_reml_disagree.sum() + R.perm_sig_reml_disagree.sum()))
    R.to_csv(f"results/validation_{tag}.csv", index=False)
json.dump(res, open("results/validation_fast_vs_metafor.json", "w"), indent=1); print(json.dumps(res, indent=1))
