import sys, numpy as np, pandas as pd
SCR = sys.argv[1]
E = pd.read_csv("results/eligible_analyses.csv").sort_values("ma_id").reset_index(drop=True)
raw = pd.read_csv(SCR + "/raw.csv", usecols=["review", "review_doi"], keep_default_na=False, na_values=[""]).dropna().drop_duplicates("review")
rng = np.random.default_rng(20261212); parts = []
for dt, n in (("binary", 14), ("continuous", 14), ("giv", 12)):
    sub = E[E.dtype == dt]; parts.append(sub.iloc[np.sort(rng.choice(len(sub), n, replace=False))])
S = pd.concat(parts).merge(raw, on="review", how="left")
S["comparison_no"] = S.group; S["outcome_no"] = S.number
out = S[["ma_id", "review", "review_doi", "comparison_no", "outcome_no", "dtype"]].rename(columns={"dtype": "data_type"})
out.insert(0, "check_no", range(1, len(out) + 1))
for c in ("cochrane_library_subgroup_test_p_or_text", "I2_subgroup_if_shown", "could_not_find_analysis_Y_N", "notes"): out[c] = ""
out.to_csv("results/HUMAN_CHECK_SHEET.csv", index=False, encoding="utf-8")
print(out.data_type.value_counts().to_dict(), "missing doi:", int(out.review_doi.isna().sum()))
