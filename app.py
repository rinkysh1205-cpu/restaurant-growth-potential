import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title="Restaurant Growth Potential", page_icon="📊", layout="wide")
st.title("Restaurant Growth Potential & Strategic Classification")
st.caption("SkyCity Auckland Restaurants & Bars | Decision-support dashboard")

DATA = Path(__file__).resolve().parents[1] / "data" / "processed_dataset.csv"
df = pd.read_csv(DATA)

with st.sidebar:
    st.header("Filters")
    regions = st.multiselect("Subregion", sorted(df["Subregion"].dropna().unique()), default=sorted(df["Subregion"].dropna().unique()))
    cuisines = st.multiselect("Cuisine", sorted(df["CuisineType"].dropna().unique()), default=sorted(df["CuisineType"].dropna().unique()))
    segments = st.multiselect("Segment", sorted(df["Segment"].dropna().unique()), default=sorted(df["Segment"].dropna().unique()))
    recs = st.multiselect("Recommendation", sorted(df["StrategicRecommendation"].unique()), default=sorted(df["StrategicRecommendation"].unique()))

f = df[df["Subregion"].isin(regions) & df["CuisineType"].isin(cuisines) & df["Segment"].isin(segments) & df["StrategicRecommendation"].isin(recs)]
if f.empty:
    st.warning("No restaurants match the selected filters.")
    st.stop()

a,b,c,d = st.columns(4)
a.metric("Restaurants", f"{len(f):,}")
b.metric("Average growth score", f"{f['GrowthPotentialScore'].mean():.1f}/100")
c.metric("Average monthly orders", f"{f['MonthlyOrders'].mean():,.0f}")
d.metric("Average net margin proxy", f"{f['NetMarginProxy'].mean():.1%}")

st.subheader("Restaurant cluster overview")
g1,g2 = st.columns(2)
with g1:
    fig=px.scatter(f, x="ScaleScore", y="ProfitabilityScore", color="ClusterLabel",
                   hover_name="RestaurantName", hover_data=["Subregion","CuisineType","GrowthPotentialScore","StrategicRecommendation"],
                   title="Scale vs profitability")
    st.plotly_chart(fig,use_container_width=True)
with g2:
    counts=f["ClusterLabel"].value_counts().rename_axis("Cluster").reset_index(name="Restaurants")
    st.plotly_chart(px.bar(counts,x="Cluster",y="Restaurants",title="Restaurants by cluster"),use_container_width=True)

st.subheader("Strategic recommendations")
rc=f["StrategicRecommendation"].value_counts().rename_axis("Recommendation").reset_index(name="Restaurants")
st.plotly_chart(px.bar(rc,x="Recommendation",y="Restaurants",title="Recommendation distribution"),use_container_width=True)

st.subheader("Compare restaurants")
choices=f["RestaurantName"].dropna().sort_values().unique().tolist()
selected=st.multiselect("Choose restaurants to compare",choices,default=choices[:min(3,len(choices))])
if selected:
    comp=f[f["RestaurantName"].isin(selected)]
    metrics=["GrowthPotentialScore","ScaleScore","CostDisciplineScore","AggregatorIndependenceScore","ProfitabilityScore","RevenueQualityScore"]
    long=comp.melt(id_vars=["RestaurantName"],value_vars=metrics,var_name="KPI",value_name="Score")
    st.plotly_chart(px.bar(long,x="KPI",y="Score",color="RestaurantName",barmode="group",title="KPI score comparison"),use_container_width=True)

st.subheader("Restaurant-level drill-down")
name=st.selectbox("Select a restaurant",f["RestaurantName"].dropna().sort_values().unique())
r=f[f["RestaurantName"]==name].iloc[0]
st.write(f"**Recommendation:** {r['StrategicRecommendation']} | **Cluster:** {r['ClusterLabel']} | **Growth score:** {r['GrowthPotentialScore']:.1f}/100")
driver=pd.DataFrame({"KPI":["Scale","Cost discipline","Aggregator independence","Profitability","Revenue quality"],
                     "Score":[r["ScaleScore"],r["CostDisciplineScore"],r["AggregatorIndependenceScore"],r["ProfitabilityScore"],r["RevenueQualityScore"]]})
st.plotly_chart(px.bar_polar(driver,r="Score",theta="KPI",range_r=[0,100],title="Growth score drivers"),use_container_width=True)
st.dataframe(f[["RestaurantID","RestaurantName","CuisineType","Segment","Subregion","MonthlyOrders","GrowthPotentialScore","ClusterLabel","StrategicRecommendation"]],use_container_width=True)
st.download_button("Download filtered results",f.to_csv(index=False).encode("utf-8"),"filtered_restaurant_results.csv","text/csv")

with st.expander("Methodology and limitations"):
    st.markdown("""
    - Scale = MonthlyOrders × GrowthFactor.
    - Cost discipline rewards lower COGSRate + OPEXRate.
    - Aggregator dependence is Uber Eats + DoorDash orders divided by all delivery orders.
    - Profitability proxy = total net profit / total revenue; this is not a time-series consistency measure.
    - Revenue quality proxy = AOV × profitability proxy.
    - Scores are percentile ranks; weighted score uses 25/20/15/25/15 percent weights.
    - Five K-Means clusters are a project design choice.
    - No latitude/longitude is available, so this dashboard does not show exact map pins.
    - Delivery radius alone does not measure unmet demand.
    """)
