import numpy as np, pandas as pd, sys; sys.path.insert(0, __file__.rsplit("\\",1)[0].rsplit("/",1)[0] + "/code")
from elig import assess, latest_versions
def binary(rows):  # (study, subgroup, a, n1, c, n2)
    return pd.DataFrame(rows, columns=["Study","Subgroup","Experimental.cases","Experimental.N","Control.cases","Control.N"]).assign(Mean=np.nan)
# toy 1: eligible binary, 2 subgroups x 2 studies, one zero cell
t1 = binary([("s1","A",5,50,10,50),("s2","A",0,40,4,40),("s3","B",8,60,9,60),("s4","B",7,30,7,35),("s5","B",3,20,4,20)])
r = assess(t1,"binary"); assert r["status"]=="eligible" and r["nsub"]==2 and r["measure"]=="OR", r
# zero-cell correction applied only to s2 (0 events): check against hand value
a,b,c,d_=0.5,40.5,4.5,36.5; assert abs(r["yi"][1]-np.log(a*d_/(b*c)))<1e-12 and abs(r["vi"][1]-(1/a+1/b+1/c+1/d_))<1e-12
assert abs(r["yi"][0]-np.log((5*40)/(45*10)))<1e-12
# toy 2: participant-level split (same study label in two subgroups) -> rule 4; single subgroup -> rule 1; only one subgroup with >=2 studies -> rule 2
t2 = binary([("s1","A",5,50,10,50),("s1","B",2,30,3,30),("s2","A",4,50,9,50),("s2","B",6,40,5,40)])
assert assess(t2,"binary")["rule"]==4
t3 = binary([("s1","",5,50,10,50),("s2","",4,50,9,50)]).assign(Subgroup=np.nan)
assert assess(t3,"binary")["rule"]==1
t4 = binary([("s1","A",5,50,10,50),("s2","A",4,50,9,50),("s3","B",3,50,9,50)])
assert assess(t4,"binary")["rule"]==2
# rule 3: a study with missing data is dropped; leaving <2 per subgroup -> rule 2; GIV without Mean -> rule 3
t5 = binary([("s1","A",5,50,10,50),("s2","A",np.nan,50,9,50),("s3","B",3,50,9,50),("s4","B",3,50,9,50)])
assert assess(t5,"binary")["rule"]==2
g = pd.DataFrame({"Study":list("abcd"),"Subgroup":list("AABB"),"GIV.Mean":[.1,.2,.3,.4],"GIV.SE":[.1,.1,.1,.1],"Mean":np.nan})
assert assess(g,"giv")["rule"]==3
g["Mean"]=np.exp(g["GIV.Mean"]); r=assess(g,"giv"); assert r["status"]=="eligible" and r["measure"]=="expGIV"
assert latest_versions(["CD1_pub2_data","CD1_pub4_data","CD2_pub1_data"])=={"CD1_pub4_data","CD2_pub1_data"}
print("toy eligibility tests passed: 3 hand-built toy analyses (t1 eligible+hand-computed zero-cell, t2 rule4, t3 rule1) plus rule 2/3/5 checks")
