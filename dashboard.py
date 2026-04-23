import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(layout="wide")

# Load Data
df = pd.read_csv("MGNREGA_combined_data.csv")

# -------------------------
# Feature Engineering
# -------------------------
MONTHS = ["April","May","June","July","August","September",
          "October","November","December","January","February","March"]

hh_cols   = [f"{m} Household" for m in MONTHS]
proj_cols = [f"{m} Projected Persondays" for m in MONTHS]
gen_cols  = [f"{m} Persondays Generated" for m in MONTHS]

df["Total_Household"] = df[hh_cols].sum(axis=1)
df["Total_Projected"] = df[proj_cols].sum(axis=1)
df["Total_Generated"] = df[gen_cols].sum(axis=1)
df["Achievement_Pct"] = (df["Total_Generated"] / df["Total_Projected"] * 100)

df["Total_Expenditure"] = df["Labour Expenditure On Cost Basis"] + df["Material Expenditure On Cost Basis"]

df["Women_Active_Pct"] = (
    df["Active Workers-Women"] /
    (df["Active Workers-SCs"] + df["Active Workers-STs"] + df["Active Workers-Others"]) * 100
)

# -------------------------
# Sidebar Filter
# -------------------------
st.sidebar.title("Filters")
district = st.sidebar.multiselect("Select District", df["District"].unique(), default=df["District"].unique())

filtered_df = df[df["District"].isin(district)]

# -------------------------
# KPI Section
# -------------------------
st.title("📊 MGNREGA Dashboard")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Households", f"{filtered_df['Total_Household'].sum():,.0f}")
col2.metric("Total Generated", f"{filtered_df['Total_Generated'].sum():,.0f}")
col3.metric("Achievement %", f"{filtered_df['Achievement_Pct'].mean():.2f}%")
col4.metric("Total Expenditure", f"₹{filtered_df['Total_Expenditure'].sum():,.0f} Cr")

# -------------------------
# Persondays Achievement
# -------------------------
st.subheader("Persondays Achievement by District")
fig = px.bar(filtered_df.sort_values("Achievement_Pct"),
             x="Achievement_Pct",
             y="District",
             orientation="h",
             color="Achievement_Pct",
             color_continuous_scale="RdYlGn")

st.plotly_chart(fig, use_container_width=True)

# -------------------------
# Monthly Demand
# -------------------------
st.subheader("Monthly Household Demand")
monthly = filtered_df[hh_cols].sum()
fig = px.line(x=MONTHS, y=monthly, markers=True)
st.plotly_chart(fig, use_container_width=True)

# -------------------------
# Projected vs Generated
# -------------------------
st.subheader("Projected vs Generated Persondays")

fig = px.bar(filtered_df,
             x="District",
             y=["Total_Projected", "Total_Generated"],
             barmode="group")

st.plotly_chart(fig, use_container_width=True)

# -------------------------
# Women Participation
# -------------------------
st.subheader("Women Participation")

fig = px.bar(filtered_df,
             x="District",
             y="Women_Active_Pct",
             color="Women_Active_Pct")

st.plotly_chart(fig, use_container_width=True)

# -------------------------
# Expenditure
# -------------------------
st.subheader("Labour vs Material Expenditure")

fig = px.bar(filtered_df,
             x="District",
             y=["Labour Expenditure On Cost Basis",
                "Material Expenditure On Cost Basis"],
             barmode="stack")

st.plotly_chart(fig, use_container_width=True)

# -------------------------
# Correlation Heatmap
# -------------------------
st.subheader("Correlation Heatmap")

corr = filtered_df[[
    "Achievement_Pct",
    "Total_Expenditure",
    "Total_Household",
    "Women_Active_Pct"
]].corr()

fig = px.imshow(corr, text_auto=True, color_continuous_scale="RdYlGn")
st.plotly_chart(fig, use_container_width=True)

# -------------------------
# Scatter Plot
# -------------------------
st.subheader("Demand vs Achievement")

fig = px.scatter(filtered_df,
                 x="Total_Household",
                 y="Achievement_Pct",
                 text="District",
                 size="Total_Expenditure")

st.plotly_chart(fig, use_container_width=True)