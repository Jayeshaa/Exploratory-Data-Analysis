import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# -------------------------
# PAGE CONFIG
# -------------------------
st.set_page_config(page_title="MGNREGA Dashboard", layout="wide")

st.title("📊 MGNREGA Dashboard — Bokaro Analysis")

# -------------------------
# LOAD DATA
# -------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("Bokara_master_data.csv")

    MONTHS = ["April","May","June","July","August","September","October","November","December","January","Feburary","March"]
    HH_COLS = [f"{m} Household" for m in MONTHS]
    PD_COLS = [f"{m} Persondays" for m in MONTHS]

    df["Total_Exp"] = df["Labour Expenditure On Cost Basis-total"] + df["Material Expenditure On Cost Basis-total"]
    df["Labour_Pct"] = (df["Labour Expenditure On Cost Basis-total"] / df["Total_Exp"] * 100)

    df["Total_Active"] = df["Active Workers-SCs"] + df["Active Workers-STs"] + df["Active Workers-Others"]

    df["Women_Pct"] = (df["Active Workers-Women"] / df["Total_Active"] * 100)

    df["Employment_Rate"] = (df["No. of Persons Employed"] / df["No. of Persons Registered"] * 100)

    df["Total_HH"] = df[HH_COLS].sum(axis=1)
    df["Total_PD"] = df[PD_COLS].sum(axis=1)

    return df, MONTHS, HH_COLS, PD_COLS

df, MONTHS, HH_COLS, PD_COLS = load_data()

# -------------------------
# SIDEBAR FILTER
# -------------------------
st.sidebar.header("Filters")

blocks = st.sidebar.multiselect(
    "Select Blocks",
    options=df["Blocks"].unique(),
    default=df["Blocks"].unique()
)

df_filtered = df[df["Blocks"].isin(blocks)]

# -------------------------
# KPI SECTION
# -------------------------
st.subheader("📌 Key Metrics")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Expenditure", f"{df_filtered['Total_Exp'].sum():,.0f}")
col2.metric("Avg Labour %", f"{df_filtered['Labour_Pct'].mean():.1f}%")
col3.metric("Employment Rate", f"{df_filtered['Employment_Rate'].mean():.1f}%")
col4.metric("Women Participation", f"{df_filtered['Women_Pct'].mean():.1f}%")

# -------------------------
# EXPENDITURE CHART
# -------------------------
st.subheader("💰 Expenditure Analysis")

fig, ax = plt.subplots()
d = df_filtered.sort_values("Total_Exp")

ax.barh(d["Blocks"], d["Labour Expenditure On Cost Basis-total"], label="Labour")
ax.barh(d["Blocks"], d["Material Expenditure On Cost Basis-total"],
        left=d["Labour Expenditure On Cost Basis-total"], label="Material")

ax.legend()
st.pyplot(fig)

# -------------------------
# EMPLOYMENT RATE
# -------------------------
st.subheader("👷 Employment Rate")

fig, ax = plt.subplots()
d = df_filtered.sort_values("Employment_Rate")

ax.barh(d["Blocks"], d["Employment_Rate"])
st.pyplot(fig)

# -------------------------
# WOMEN PARTICIPATION
# -------------------------
st.subheader("👩 Women Participation")

fig, ax = plt.subplots()
d = df_filtered.sort_values("Women_Pct")

ax.barh(d["Blocks"], d["Women_Pct"])
st.pyplot(fig)

# -------------------------
# MONTHLY TRENDS
# -------------------------
st.subheader("📈 Monthly Trends")

hh_monthly = df_filtered[HH_COLS].sum()
pd_monthly = df_filtered[PD_COLS].sum()

fig, ax = plt.subplots()
ax.plot(MONTHS, hh_monthly, marker="o", label="Households")
ax.plot(MONTHS, pd_monthly, marker="s", label="Persondays")
ax.legend()
plt.xticks(rotation=45)

st.pyplot(fig)

# -------------------------
# HEATMAP
# -------------------------
st.subheader("🔥 Persondays Heatmap")

heat = df_filtered.set_index("Blocks")[PD_COLS]

fig, ax = plt.subplots(figsize=(10,5))
sns.heatmap(heat, cmap="YlOrRd", ax=ax)

st.pyplot(fig)

# -------------------------
# CORRELATION
# -------------------------
st.subheader("📊 Correlation Heatmap")

corr = df_filtered.select_dtypes(include=np.number).corr()

fig, ax = plt.subplots(figsize=(10,6))
sns.heatmap(corr, cmap="coolwarm", ax=ax)

st.pyplot(fig)