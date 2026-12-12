"""Eligibility + study-effect computation (PROTOCOL section 4-5). Pure functions; no outcome statistic is computed here."""
import numpy as np, pandas as pd, re

TOL_REL, TOL_ABS = 1e-4, 1e-6

def _f(d, c):
    if c not in d.columns: return np.full(len(d), np.nan)
    return pd.to_numeric(d[c], errors="coerce").to_numpy(float)

def candidates(d, typ):
    """name -> (yi, vi) on the analysis scale (log for ratios) and natural-scale estimate for matching Cochrane 'Mean'."""
    c = {}
    with np.errstate(all="ignore"):
        if typ == "binary":
            a, n1, cc, n2 = _f(d, "Experimental.cases"), _f(d, "Experimental.N"), _f(d, "Control.cases"), _f(d, "Control.N")
            b, dd = n1 - a, n2 - cc
            zero = (a == 0) | (b == 0) | (cc == 0) | (dd == 0)
            k = np.where(zero, 0.5, 0.0)          # 0.5 only in studies with >=1 zero cell
            A, B, C, D = a + k, b + k, cc + k, dd + k
            lor, vor = np.log(A * D / (B * C)), 1 / A + 1 / B + 1 / C + 1 / D
            lrr, vrr = np.log((A / (A + B)) / (C / (C + D))), 1 / A - 1 / (A + B) + 1 / C - 1 / (C + D)
            oe, var = _f(d, "O.E"), _f(d, "Variance")
            c["OR"] = (lor, vor, np.exp(lor)); c["RR"] = (lrr, vrr, np.exp(lrr))
            c["PetoOR"] = (oe / var, 1 / var, np.exp(oe / var))
            c["RD"] = (None, None, a / n1 - cc / n2)
        elif typ == "continuous":
            m1, s1, n1 = _f(d, "Experimental.mean"), _f(d, "Experimental.SD"), _f(d, "Experimental.N")
            m2, s2, n2 = _f(d, "Control.mean"), _f(d, "Control.SD"), _f(d, "Control.N")
            md = m1 - m2; vmd = s1 ** 2 / n1 + s2 ** 2 / n2
            sp = np.sqrt(((n1 - 1) * s1 ** 2 + (n2 - 1) * s2 ** 2) / (n1 + n2 - 2))
            J = 1 - 3 / (4 * (n1 + n2 - 2) - 1); g = md / sp * J
            vg = (n1 + n2) / (n1 * n2) + g ** 2 / (2 * (n1 + n2))
            c["MD"] = (md, vmd, md); c["SMD"] = (g, vg, g)
        else:
            g, se = _f(d, "GIV.Mean"), _f(d, "GIV.SE")
            c["GIV"] = (g, se ** 2, g); c["expGIV"] = (g, se ** 2, np.exp(g))
    return c

def _match(est, mean):
    ok = np.isfinite(est) & np.isfinite(mean)
    return ok & (np.abs(est - mean) <= TOL_ABS + TOL_REL * np.abs(mean))

def choose_measure(d, typ):
    """Measure = the candidate that reproduces the stored Cochrane Mean for most rows; defaults when no Mean is stored:
    binary -> OR, continuous -> MD, giv -> unidentifiable (None)."""
    cand = candidates(d, typ); mean = _f(d, "Mean")
    best, nbest = None, 0
    if np.isfinite(mean).any():
        for name, (_, _, nat) in cand.items():
            n = int(_match(nat, mean).sum())
            if n > nbest: best, nbest = name, n
    if best is None:
        best = {"binary": "OR", "continuous": "MD", "giv": None}[typ]
    return best, cand

RATIO = {"OR", "RR", "PetoOR", "expGIV"}; DIFF = {"MD", "SMD", "GIV"}

def assess(d, typ):
    """Return dict(status, rule, yi, vi, sub, study, measure, nsub). rule = first failing eligibility rule (1,3,2,4) or 0 if eligible.
    d: rows of ONE analysis (all rows)."""
    out = dict(status="excluded", rule=None, measure=None)
    sub = d["Subgroup"].astype("object").where(d["Subgroup"].notna(), None)
    lab = sub.dropna().astype(str).str.strip(); lab = lab[lab != ""]
    # Rule 1: >= 2 labelled subgroups (blank-labelled rows in a mixed analysis are not in any subgroup)
    if lab.nunique() < 2:
        out["rule"] = 1; return out
    keep = sub.notna() & (sub.astype(str).str.strip() != "")
    d = d[keep.to_numpy()].reset_index(drop=True); sub = d["Subgroup"].astype(str).str.strip()
    # Rule 3: ratio-scale or mean-difference measure, usable estimate and SE per study
    meas, cand = choose_measure(d, typ)
    out["measure"] = meas
    if meas is None or meas == "RD" or meas not in (RATIO | DIFF):
        out["rule"] = 3; return out
    yi, vi, _ = cand[meas]
    ok = np.isfinite(yi) & np.isfinite(vi) & (vi > 0)
    d, yi, vi, sub = d[ok].reset_index(drop=True), yi[ok], vi[ok], sub[ok].reset_index(drop=True)
    if len(d) == 0:
        out["rule"] = 3; return out
    study = d["Study"].astype(str).str.strip()
    # Rule 2: >= 2 subgroups each with >= 2 studies (rows)
    cnt = sub.value_counts()
    if (cnt >= 2).sum() < 2:
        out["rule"] = 2; return out
    # Rule 4: no study label in more than one subgroup
    if (pd.DataFrame({"s": study, "g": sub}).groupby("s")["g"].nunique() > 1).any():
        out["rule"] = 4; return out
    out.update(status="eligible", rule=0, yi=yi, vi=vi, sub=sub.to_numpy(), study=study.to_numpy(), nsub=int(sub.nunique()))
    return out

def latest_versions(review_ids):
    """Rule 5: for each CD number keep the highest pubN."""
    best = {}
    for r in review_ids:
        m = re.match(r"(CD\d+)(?:_pub(\d+))?", r); cd, p = m.group(1), int(m.group(2) or 0)
        if cd not in best or p > best[cd][0]: best[cd] = (p, r)
    return {v[1] for v in best.values()}
