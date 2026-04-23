import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import warnings
 
warnings.filterwarnings("ignore")

file = "MGNREGA_combined_data.csv"

BLUE   = "#185FA5"
GREEN  = "#1D9E75"
CORAL  = "#D85A30"
PURPLE = "#7F77DD"
PINK   = "#D4537E"
AMBER  = "#BA7517"
 
sns.set_theme(style="whitegrid", font_scale=0.95)



df = pd.read_csv(file)
 
print("=" * 60)
print("R18 — BASIC INFO")
print("=" * 60)
print(f"Shape          : {df.shape[0]} rows × {df.shape[1]} columns")
print(f"Districts      : {df['District'].nunique()}")
print(f"\nColumn dtypes:\n{df.dtypes.value_counts()}")
print(f"\nMissing values : {df.isnull().sum().sum()}")
print(f"\nDistricts:\n{', '.join(df['District'].tolist())}")


print("=" * 60)
print("Feature Engineering")
print("=" * 60)

MONTHS = ["April","May","June","July","August","September",
          "October","November","December","January","February","March"]
 
hh_cols   = [f"{m} Household"          for m in MONTHS]
proj_cols  = [f"{m} Projected Persondays" for m in MONTHS]
gen_cols   = [f"{m} Persondays Generated" for m in MONTHS]
 
df["Total_Household"]  = df[hh_cols].sum(axis=1)
df["Total_Projected"]  = df[proj_cols].sum(axis=1)
df["Total_Generated"]  = df[gen_cols].sum(axis=1)
df["Achievement_Pct"]  = (df["Total_Generated"] / df["Total_Projected"] * 100).round(2)
df["Total_Expenditure"]= df["Labour Expenditure On Cost Basis"] + df["Material Expenditure On Cost Basis"]
df["Labour_Pct"]       = (df["Labour Expenditure On Cost Basis"] / df["Total_Expenditure"] * 100).round(2)
df["JC_Issuance_Rate"] = (df["Number of Jobcards Issued"] / df["Number of Jobcards Applied for"] * 100).round(2)
df["Total_Reg_Workers"]= df["Registered Workers-SCs"] + df["Registered Workers-STs"] + df["Registered Workers-Others"]
df["SC_Pct"]           = (df["Registered Workers-SCs"] / df["Total_Reg_Workers"] * 100).round(2)
df["ST_Pct"]           = (df["Registered Workers-STs"] / df["Total_Reg_Workers"] * 100).round(2)
df["Total_Active"]     = df["Active Workers-SCs"] + df["Active Workers-STs"] + df["Active Workers-Others"]
df["Women_Active_Pct"] = (df["Active Workers-Women"] / df["Total_Active"] * 100).round(2)
 
SHORT = {
    "SARAIKELA KHARSAWAN": "SAR. KHARSAWAN",
    "EAST SINGHBUM":       "E. SINGHBUM",
    "WEST SINGHBHUM":      "W. SINGHBHUM",
}
df["Dist_Short"] = df["District"].replace(SHORT)

print(df.head(5))

print(df.columns)

print("=" * 60)
print("overall column analysis")
print("=" * 60)

key_cols = [
    "Total_Household", "Total_Projected", "Total_Generated",
    "Achievement_Pct", "JC_Issuance_Rate",
    "Labour Expenditure On Cost Basis", "Total_Expenditure",
    "Financial Year2024-2025 and Earlier-Work Completion Rate",
    "Status of Timely Payment FY:2024-2025_Timely FTO Generation within T+8 days %",
]
print(df[key_cols].describe().round(2).T.to_string())

def hbar(ax, data, col, color, xlabel, title, fmt="{:.1f}"):
    data = data.sort_values(col)
    bars = ax.barh(data["Dist_Short"], data[col], color=color, height=0.65)
    for bar, val in zip(bars, data[col]):
        ax.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height()/2,
                fmt.format(val), va="center", ha="left", fontsize=8)
    ax.set_xlabel(xlabel, fontsize=9)
    ax.set_title(title, fontsize=11, fontweight="bold", pad=8)
    ax.tick_params(axis="y", labelsize=8)
    ax.spines[["top","right"]].set_visible(False)
    

fig, ax = plt.subplots(figsize=(10, 8))
d = df.sort_values("Achievement_Pct")
colors = [GREEN if v >= 100 else CORAL for v in d["Achievement_Pct"]]
bars = ax.barh(d["Dist_Short"], d["Achievement_Pct"], color=colors, height=0.65)
ax.axvline(100, color="black", linestyle="--", linewidth=0.8, alpha=0.6)
for bar, val in zip(bars, d["Achievement_Pct"]):
    ax.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height()/2,
            f"{val:.1f}%", va="center", ha="left", fontsize=8)
ax.set_xlabel("Persondays achievement (%)", fontsize=10)
ax.set_title("Persondays Achievement vs Target — All Districts", fontsize=12, fontweight="bold")
ax.tick_params(axis="y", labelsize=8.5)
ax.spines[["top","right"]].set_visible(False)
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=GREEN, label="≥ 100% (target met)"),
                   Patch(color=CORAL, label="< 100% (below target)")],
          fontsize=9, loc="lower right")
plt.tight_layout()
plt.savefig("fig1_persondays_achievement.png", dpi=150)
plt.show()
plt.close()
print("\n[saved] fig1_persondays_achievement.png")


# ════════════════════════════════════════════════════════════════════════════
# FIG 2 — MONTHLY HOUSEHOLD DEMAND (state aggregate)
# ════════════════════════════════════════════════════════════════════════════
monthly_hh = df[hh_cols].sum() / 1e5   # in lakhs
month_labels = [m[:3] for m in MONTHS]
 
fig, ax = plt.subplots(figsize=(11, 4))
ax.fill_between(month_labels, monthly_hh, alpha=0.18, color=BLUE)
ax.plot(month_labels, monthly_hh, marker="o", color=BLUE, linewidth=2, markersize=6)
for x, y in zip(month_labels, monthly_hh):
    ax.annotate(f"{y:.1f}L", (x, y), textcoords="offset points",
                xytext=(0, 8), ha="center", fontsize=8.5)
ax.set_ylabel("Households (lakhs)", fontsize=10)
ax.set_title("Monthly MGNREGA Household Demand — State Total FY 2024-25", fontsize=11, fontweight="bold")
ax.spines[["top","right"]].set_visible(False)
plt.tight_layout()
plt.savefig("fig2_monthly_household_demand.png", dpi=150)
plt.show()
plt.close()
print("[saved] fig2_monthly_household_demand.png")
 
 
# ════════════════════════════════════════════════════════════════════════════
# FIG 3 — PROJECTED vs GENERATED PERSONDAYS (grouped bar, top 10 by scale)
# ════════════════════════════════════════════════════════════════════════════
d = df.sort_values("Total_Projected", ascending=True)
x = range(len(d))
w = 0.38
fig, ax = plt.subplots(figsize=(10, 9))
ax.barh([i - w/2 for i in x], d["Total_Projected"]/1e6, height=w, color=BLUE,  label="Projected", alpha=0.85)
ax.barh([i + w/2 for i in x], d["Total_Generated"]/1e6, height=w, color=GREEN, label="Generated",  alpha=0.85)
ax.set_yticks(list(x))
ax.set_yticklabels(d["Dist_Short"], fontsize=8.5)
ax.set_xlabel("Persondays (millions)", fontsize=10)
ax.set_title("Projected vs Generated Persondays by District", fontsize=11, fontweight="bold")
ax.legend(fontsize=9)
ax.spines[["top","right"]].set_visible(False)
plt.tight_layout()
plt.savefig("fig3_projected_vs_generated.png", dpi=150)
plt.show()
plt.close()
print("[saved] fig3_projected_vs_generated.png")
 
 
# ════════════════════════════════════════════════════════════════════════════
# FIG 4 — JOB CARD ISSUANCE RATE
# ════════════════════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(9, 8))
hbar(ax, df, "JC_Issuance_Rate", PURPLE,
     "Issuance rate (%)", "Job Card Issuance Rate by District", fmt="{:.1f}%")
ax.set_xlim(78, 107)
plt.tight_layout()
plt.savefig("fig4_jobcard_issuance.png", dpi=150)
plt.show()
plt.close()
print("[saved] fig4_jobcard_issuance.png")
 
 
# ════════════════════════════════════════════════════════════════════════════
# FIG 5 — WORKER COMPOSITION (stacked bar: SC / ST / Others)
# ════════════════════════════════════════════════════════════════════════════
d = df.sort_values("ST_Pct", ascending=True)
others_pct = (100 - d["SC_Pct"] - d["ST_Pct"]).clip(lower=0)
fig, ax = plt.subplots(figsize=(10, 8))
ax.barh(d["Dist_Short"], d["ST_Pct"],   color=GREEN,  label="ST",     height=0.65)
ax.barh(d["Dist_Short"], d["SC_Pct"],   color=PURPLE, label="SC",     height=0.65, left=d["ST_Pct"])
ax.barh(d["Dist_Short"], others_pct,    color=AMBER,  label="Others", height=0.65, left=d["ST_Pct"]+d["SC_Pct"])
ax.set_xlabel("Share of registered workers (%)", fontsize=10)
ax.set_title("Registered Worker Composition by Category", fontsize=11, fontweight="bold")
ax.legend(fontsize=9, loc="lower right")
ax.tick_params(axis="y", labelsize=8.5)
ax.spines[["top","right"]].set_visible(False)
plt.tight_layout()
plt.savefig("fig5_worker_composition.png", dpi=150)
plt.show()
plt.close()
print("[saved] fig5_worker_composition.png")
 
 
# ════════════════════════════════════════════════════════════════════════════
# FIG 6 — WOMEN ACTIVE WORKER %
# ════════════════════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(9, 8))
hbar(ax, df, "Women_Active_Pct", PINK,
     "Women active workers (%)", "Women Participation Among Active Workers", fmt="{:.1f}%")
ax.axvline(50, color="grey", linestyle="--", linewidth=0.8, alpha=0.7)
ax.set_xlim(40, 60)
plt.tight_layout()
plt.savefig("fig6_women_participation.png", dpi=150)
plt.show()
plt.close()
print("[saved] fig6_women_participation.png")
 
 
# ════════════════════════════════════════════════════════════════════════════
# FIG 7 — LABOUR vs MATERIAL EXPENDITURE (stacked)
# ════════════════════════════════════════════════════════════════════════════
d = df.sort_values("Total_Expenditure", ascending=True)
fig, ax = plt.subplots(figsize=(10, 8))
ax.barh(d["Dist_Short"], d["Labour Expenditure On Cost Basis"],  color=BLUE,  label="Labour",   height=0.65)
ax.barh(d["Dist_Short"], d["Material Expenditure On Cost Basis"], color=CORAL, label="Material", height=0.65,
        left=d["Labour Expenditure On Cost Basis"])
for i, (l, m) in enumerate(zip(d["Labour Expenditure On Cost Basis"], d["Material Expenditure On Cost Basis"])):
    ax.text(l + m + 100, i, f"₹{l+m:,.0f}Cr", va="center", fontsize=7.5)
ax.set_xlabel("Expenditure (₹ Crore)", fontsize=10)
ax.set_title("Labour vs Material Expenditure by District", fontsize=11, fontweight="bold")
ax.legend(fontsize=9)
ax.tick_params(axis="y", labelsize=8.5)
ax.spines[["top","right"]].set_visible(False)
plt.tight_layout()
plt.savefig("fig7_expenditure.png", dpi=150)
plt.show()
plt.close()
print("[saved] fig7_expenditure.png")
 
 
# ════════════════════════════════════════════════════════════════════════════
# FIG 8 — PAYMENT TIMELINESS (Timely FTO %)
# ════════════════════════════════════════════════════════════════════════════
col = "Status of Timely Payment FY:2024-2025_Timely FTO Generation within T+8 days %"
fig, ax = plt.subplots(figsize=(9, 8))
hbar(ax, df, col, GREEN, "Timely FTO generation (%)",
     "Payment Timeliness — Timely FTO Within T+8 Days", fmt="{:.2f}%")
ax.set_xlim(99.4, 100.2)
plt.tight_layout()
plt.savefig("fig8_payment_timeliness.png", dpi=150)
plt.show()
plt.close()
print("[saved] fig8_payment_timeliness.png")
 
 
# ════════════════════════════════════════════════════════════════════════════
# FIG 9 — AMRIT SAROVAR COMPLETION RATE
# ════════════════════════════════════════════════════════════════════════════
as_df = df[df["No. of Amrit Sarovar Works Identified (Marked)"] > 0].copy()
as_df["AS_Completion_Pct"] = (
    as_df["No. of Amrit Sarovar Works Completed"] /
    as_df["No. of Amrit Sarovar Works Identified (Marked)"] * 100
).round(1)
fig, ax = plt.subplots(figsize=(9, 6))
hbar(ax, as_df, "AS_Completion_Pct", AMBER,
     "Completion (%)", "Amrit Sarovar Works Completion Rate\n(only districts with identified works)", fmt="{:.1f}%")
ax.set_xlim(0, 120)
plt.tight_layout()
plt.savefig("fig9_amrit_sarovar.png", dpi=150)
plt.show()
plt.close()
print("[saved] fig9_amrit_sarovar.png")
 
 
# ════════════════════════════════════════════════════════════════════════════
# FIG 10 — CORRELATION HEATMAP
# ════════════════════════════════════════════════════════════════════════════
corr_cols = {
    "Achievement %":      "Achievement_Pct",
    "JC Issuance %":      "JC_Issuance_Rate",
    "Labour %":           "Labour_Pct",
    "Women Active %":     "Women_Active_Pct",
    "ST %":               "ST_Pct",
    "SC %":               "SC_Pct",
    "Work Completion %":  "Financial Year2024-2025 and Earlier-Work Completion Rate",
    "Total Expenditure":  "Total_Expenditure",
    "Total Households":   "Total_Household",
    "Timely FTO %":       "Status of Timely Payment FY:2024-2025_Timely FTO Generation within T+8 days %",
}
corr_df = df[[v for v in corr_cols.values()]].copy()
corr_df.columns = list(corr_cols.keys())
fig, ax = plt.subplots(figsize=(10, 8))
sns.heatmap(corr_df.corr(), annot=True, fmt=".2f", cmap="RdYlGn",
            center=0, square=True, linewidths=0.5, ax=ax,
            annot_kws={"size": 8})
ax.set_title("Correlation Heatmap — Key Metrics", fontsize=11, fontweight="bold")
plt.tight_layout()
plt.savefig("fig10_correlation_heatmap.png", dpi=150)
plt.show()
plt.close()
print("[saved] fig10_correlation_heatmap.png")
 
 
# ════════════════════════════════════════════════════════════════════════════
# FIG 11 — SCATTER: Total Households vs Persondays Achievement
# ════════════════════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(9, 6))
ax.scatter(df["Total_Household"]/1e3, df["Achievement_Pct"],
           color=BLUE, s=70, alpha=0.8, edgecolors="white", linewidth=0.5)
for _, row in df.iterrows():
    ax.annotate(row["Dist_Short"], (row["Total_Household"]/1e3, row["Achievement_Pct"]),
                fontsize=7, xytext=(4, 3), textcoords="offset points", color="#444")
ax.axhline(100, color="grey", linestyle="--", linewidth=0.8)
ax.set_xlabel("Total household demand (thousands)", fontsize=10)
ax.set_ylabel("Persondays achievement (%)", fontsize=10)
ax.set_title("Household Demand vs Persondays Achievement", fontsize=11, fontweight="bold")
ax.spines[["top","right"]].set_visible(False)
plt.tight_layout()
plt.savefig("fig11_scatter_demand_vs_achievement.png", dpi=150)
plt.show()
plt.close()
print("[saved] fig11_scatter_demand_vs_achievement.png")
 
