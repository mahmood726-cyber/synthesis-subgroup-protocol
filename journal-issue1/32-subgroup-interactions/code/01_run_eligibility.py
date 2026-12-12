import sys, json, pickle, hashlib, collections
import pandas as pd
sys.path.insert(0, "code"); from elig import assess, latest_versions
import os
P = os.environ.get("FAULT_TABLE", "../21-loader-fault/results/true_analyses_fault_flags.csv")  # hash-checked below; run from the study folder
SCR = sys.argv[1]
assert hashlib.sha256(open(P, "rb").read()).hexdigest() == "81b9d9d2c3076fbb4d09120d0e2f2e7303458bb4638e26aa6792656e72984a14"
A = pd.read_csv(P)
raw = pd.read_csv(SCR + "/raw.csv", low_memory=False, keep_default_na=False, na_values=[""])
latest = latest_versions(sorted(A.review.unique()))
cnt = collections.OrderedDict(analyses_total=len(A), reviews_total=A.review.nunique())
cnt["distinct_cd_numbers"] = len({r.split("_")[0] for r in A.review.unique()})
grp = {k: v for k, v in raw.groupby(["review", "Analysis.group", "Analysis.number"])}
excl = collections.Counter(); elig = []; meas = collections.Counter()
for r in A.itertuples():
    if r.review not in latest: excl["rule5_not_latest_version"] += 1; continue
    d = grp[(r.review, r.group, r.number)]
    a = assess(d, r.fixed_type)
    if a["status"] == "eligible":
        a.update(ma_id=r.ma_id, review=r.review, dtype=r.fixed_type, number=int(r.number), group=int(r.group)); elig.append(a); meas[(r.fixed_type, a["measure"])] += 1
    else:
        excl[f"rule{a['rule']}"] += 1
cnt.update({"excluded_" + k: v for k, v in sorted(excl.items())})
cnt["eligible_analyses"] = len(elig); cnt["eligible_reviews"] = len({e["review"] for e in elig})
cnt["eligible_by_type"] = dict(collections.Counter(e["dtype"] for e in elig))
cnt["eligible_by_measure"] = {f"{k[0]}:{k[1]}": v for k, v in meas.items()}
cnt["order_note"] = "sequential: rule 5, then 1, 3, 2, 4; each analysis counted at first failing rule"
json.dump(cnt, open("results/eligibility_counts.json", "w"), indent=1)
pickle.dump(elig, open(SCR + "/elig.pkl", "wb"))
pd.DataFrame([dict(ma_id=e["ma_id"], review=e["review"], group=e["group"], number=e["number"], dtype=e["dtype"], measure=e["measure"],
                   k=len(e["yi"]), nsub=e["nsub"]) for e in elig]).to_csv("results/eligible_analyses.csv", index=False)
print(json.dumps(cnt, indent=1))
