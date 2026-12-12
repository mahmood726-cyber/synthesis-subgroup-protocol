import sys, json, pickle, numpy as np
SCR = sys.argv[1]; sys.path.insert(0, "code")
elig = pickle.load(open(SCR + "/elig.pkl", "rb"))
rng = np.random.default_rng(1)
val_ids = set(rng.choice(len(elig), 300, replace=False).tolist())   # validation sample, seed 1
rows = []
for i, e in enumerate(sorted(elig, key=lambda e: e["ma_id"])):
    pass
elig.sort(key=lambda e: e["ma_id"])
pickle.dump(elig, open(SCR + "/elig_sorted.pkl", "wb"))
val_ids = sorted(np.random.default_rng(1).choice(len(elig), 300, replace=False).tolist())
out = []; prng = np.random.default_rng(1)
for i, e in enumerate(elig):
    d = dict(ma_id=e["ma_id"], yi=e["yi"].tolist(), vi=e["vi"].tolist(), sub=[str(s) for s in e["sub"]])
    if i in val_ids: d["sub_perm"] = [str(s) for s in prng.permutation(e["sub"])]
    out.append(d)
json.dump(out, open(SCR + "/for_metafor.json", "w"))
print(len(out), "analyses exported;", len(val_ids), "in validation sample (seed 1, index into ma_id-sorted eligible list)")
