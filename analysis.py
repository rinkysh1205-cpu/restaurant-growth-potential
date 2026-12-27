import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans

df = pd.read_csv("data/original_dataset.csv")
num = df.select_dtypes(include=np.number).columns
df[num] = df[num].replace([np.inf,-np.inf],np.nan)
df[num] = df[num].fillna(df[num].median())

df["TotalDeliveryOrders"] = df[["UberEatsOrders","DoorDashOrders","SelfDeliveryOrders"]].sum(axis=1)
df["AggregatorOrders"] = df[["UberEatsOrders","DoorDashOrders"]].sum(axis=1)
df["AggregatorDependence"] = np.where(df["TotalDeliveryOrders"]>0,df["AggregatorOrders"]/df["TotalDeliveryOrders"],0)
df["TotalNetProfit"] = df[["InStoreNetProfit","UberEatsNetProfit","DoorDashNetProfit","SelfDeliveryNetProfit"]].sum(axis=1)
df["TotalRevenue"] = df[["InStoreRevenue","UberEatsRevenue","DoorDashRevenue","SelfDeliveryRevenue"]].sum(axis=1)
df["NetMarginProxy"] = np.where(df["TotalRevenue"]>0,df["TotalNetProfit"]/df["TotalRevenue"],0)
df["CostBurden"] = df["COGSRate"] + df["OPEXRate"]
df["RevenueQualityProxy"] = df["AOV"] * df["NetMarginProxy"]

def pct(s,higher=True):
    x=s.rank(pct=True)
    return (x if higher else 1-x)*100

df["ScaleScore"] = pct(df["MonthlyOrders"]*df["GrowthFactor"])
df["CostDisciplineScore"] = pct(df["CostBurden"],False)
df["AggregatorIndependenceScore"] = pct(df["AggregatorDependence"],False)
df["ProfitabilityScore"] = pct(df["NetMarginProxy"])
df["RevenueQualityScore"] = pct(df["RevenueQualityProxy"])
df["GrowthPotentialScore"] = (0.25*df["ScaleScore"]+0.20*df["CostDisciplineScore"]+0.15*df["AggregatorIndependenceScore"]+0.25*df["ProfitabilityScore"]+0.15*df["RevenueQualityScore"]).round(1)

features=["ScaleScore","CostDisciplineScore","AggregatorIndependenceScore","ProfitabilityScore","RevenueQualityScore"]
X=df[features].fillna(df[features].median())
df["Cluster"]=KMeans(n_clusters=5,random_state=42,n_init=20).fit_predict(StandardScaler().fit_transform(X))
order=df.groupby("Cluster")["GrowthPotentialScore"].mean().sort_values(ascending=False).index
mapping={v:f"Cluster {i+1}" for i,v in enumerate(order)}
df["ClusterLabel"]=df["Cluster"].map(mapping)
q1,q2=df["GrowthPotentialScore"].quantile([.35,.70])
median_margin=df["NetMarginProxy"].median()
def rec(r):
    if r.GrowthPotentialScore>=q2 and r.NetMarginProxy>median_margin: return "Selective scale"
    if r.CostDisciplineScore<40 or r.AggregatorIndependenceScore<35: return "Rebalance channels"
    if r.GrowthPotentialScore>=q1: return "Optimize"
    return "Hold-stabilize"
df["StrategicRecommendation"]=df.apply(rec,axis=1)
df.to_csv("data/processed_dataset.csv",index=False)
df.to_csv("outputs/restaurant_growth_scored.csv",index=False)
print("Saved scored data for",len(df),"restaurants.")
