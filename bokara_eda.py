import pandas as pd
import numpy as np 
import matplotlib.pyplot as plt 
import matplotlib.ticker as mticker
import seaborn as sns 
import warnings 
warnings.filterwarnings("ignore")
sns.set_theme(style="whitegrid", font_scale=0.95)

BLUE   = "#1a6fb5"
TEAL   = "#1D9E75"
CORAL  = "#D85A30"
PURPLE = "#7F77DD"
AMBER  = "#BA7517"
PINK   = "#D4537E"
NAVY   = "#1a2e3d"
PALETTE = [BLUE, TEAL, CORAL, PURPLE, AMBER, PINK, "#2C9E4E", "#7A5C3E", "#E0A020"]
 
MONTHS    = ["April","May","June","July","August","September","October","November","December","January","Feburary","March"]
MONTH_ABR = ["Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec","Jan","Feb","Mar"]
HH_COLS   = [f"{m} Household"  for m in MONTHS]
PD_COLS   = [f"{m} Persondays" for m in MONTHS]

print("="*60)
# LOAD DATA
print("="*60)
df = pd.read_csv("Bokara_master_data.csv")
df["Total_Exp"]       = df["Labour Expenditure On Cost Basis-total"] + df["Material Expenditure On Cost Basis-total"]
df["Labour_Pct"]      = (df["Labour Expenditure On Cost Basis-total"] / df["Total_Exp"] * 100).round(2)
df["Total_Active"]    = df["Active Workers-SCs"] + df["Active Workers-STs"] + df["Active Workers-Others"]
df["SC_Pct"]          = (df["Active Workers-SCs"]  / df["Total_Active"] * 100).round(2)
df["ST_Pct"]          = (df["Active Workers-STs"]  / df["Total_Active"] * 100).round(2)
df["Women_Pct"]       = (df["Active Workers-Women"]/ df["Total_Active"] * 100).round(2)
df["Aadhaar_Pct"]     = (df["Aadhaar Seeded"]       / df["Total workers"]  * 100).round(2)
df["NPCI_Pct"]        = (df["Aadhaar NPCI Success"] / df["Aadhaar Seeded"] * 100).round(2)
df["Employment_Rate"] = (df["No. of Persons Employed"] / df["No. of Persons Registered"] * 100).round(2)
df["JC_Active_Rate"]  = (df["Total_Active"] / df["Number of Jobcards-issued"] * 100).round(2)
df["Total_HH"]        = df[HH_COLS].sum(axis=1)
df["Total_PD"]        = df[PD_COLS].sum(axis=1)
df["PD_per_HH"]       = (df["Total_PD"] / df["Total_HH"]).round(2)
df["Total_Bank"]      = df["Bankcommerical"] + df["Bank Cooperative and others"] + df["Bank RRB's"] + df["Post Office"]

raw = pd.read_csv("master_work.csv", header=None)
cols = ["SNo","Work_Type","Total_Works","GPs_Covered","HHs_Covered","Persondays","New_Works","Unit","Est_Outcome","Est_Cost_Lakhs"]
mw = raw.iloc[2:].copy(); mw.columns = cols
mw = mw[pd.to_numeric(mw["SNo"], errors="coerce").notna()].copy()
num_cols = ["Total_Works","GPs_Covered","HHs_Covered","Persondays","New_Works","Est_Outcome","Est_Cost_Lakhs"]
mw[num_cols] = mw[num_cols].apply(pd.to_numeric, errors="coerce").fillna(0)
mw["SNo"] = mw["SNo"].astype(int)
mw["Category"] = mw["Work_Type"].apply(lambda x:
    "Natural Resources"     if x in ["Water Conservation","Watershed management","Irrigation","Traditional water bodies","Afforestation","Land development"]
    else "Individual/Vulnerable" if x in ["Improving productivity of lands","Improving liveihoods through","Development of fallow/waste lands","Construction of house","Promotion of livestock","Promotion of fisheries"]
    else "SHG / NRLM"       if x in ["Agriculture productivity","Common work-sheds for livelihood activities of self-help groups"]
    else "Rural Infrastructure"
)
mw["Spillover_Works"]  = mw["Total_Works"] - mw["New_Works"]
mw["New_Work_Share"]   = (mw["New_Works"] / mw["Total_Works"] * 100).round(2)

# ════════════════════════════════════════════════════════════════════
# PRINT SUMMARIES
# ════════════════════════════════════════════════════════════════════
print("=" * 70)
print("FILE 1: Bokara_master_data.csv — Bokaro District Block-wise Data")
print("=" * 70)
print(f"  Shape        : {df.shape[0]} blocks × {df.shape[1]} columns")
print(f"  Missing vals : {df.isnull().sum().sum()}")
print(f"  Blocks       : {', '.join(df['Blocks'].tolist())}")


# ════════════════════════════════════════════════════════════════════
# HELPER
# ════════════════════════════════════════════════════════════════════
def save(fname):
    plt.tight_layout()
    plt.savefig(fname, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"[saved] {fname}")

def hbar(ax, data, col, color, xlabel, title, fmt="{:.1f}", xlim=None):
    d = data.sort_values(col)
    bars = ax.barh(d["Blocks"], d[col], color=color, height=0.65)
    for bar, val in zip(bars, d[col]):
        ax.text(bar.get_width() + (xlim[1]-xlim[0])*0.01 if xlim else bar.get_width()*0.01,
                bar.get_y() + bar.get_height()/2,
                fmt.format(val), va="center", ha="left", fontsize=8.5)
    ax.set_xlabel(xlabel, fontsize=9); ax.set_title(title, fontsize=10, fontweight="bold")
    ax.tick_params(axis="y", labelsize=8.5); ax.spines[["top","right"]].set_visible(False)
    if xlim: ax.set_xlim(xlim)

# ════════════════════════════════════════════════════════════════════
# FIG 1 — EXPENDITURE STACKED BAR
# ════════════════════════════════════════════════════════════════════
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
d = df.sort_values("Total_Exp", ascending=True)
axes[0].barh(d["Blocks"], d["Labour Expenditure On Cost Basis-total"], color=BLUE, label="Labour", height=0.65)
axes[0].barh(d["Blocks"], d["Material Expenditure On Cost Basis-total"], color=CORAL, label="Material", height=0.65,
             left=d["Labour Expenditure On Cost Basis-total"])
axes[0].set_xlabel("₹ Crore"); axes[0].set_title("Labour vs Material Expenditure", fontsize=10, fontweight="bold")
axes[0].legend(fontsize=9); axes[0].spines[["top","right"]].set_visible(False)
hbar(axes[1], df, "Labour_Pct", TEAL, "Labour Share (%)", "Labour Share % by Block", xlim=(75, 92))
axes[1].axvline(60, color="grey", linestyle="--", lw=0.8)
fig.suptitle("FILE 1 — Expenditure Analysis", fontsize=12, fontweight="bold", y=1.01)
save("fig1_expenditure.png")

# ════════════════════════════════════════════════════════════════════
# FIG 2 — WORKFORCE: EMPLOYMENT & JC ACTIVATION
# ════════════════════════════════════════════════════════════════════
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
hbar(axes[0], df, "Employment_Rate", PURPLE, "Employment Rate (%)", "Employment Rate by Block (%)", xlim=(5, 30))
d = df.sort_values("Number of Jobcards-issued", ascending=True)
w = 0.35; x = range(len(d))
axes[1].barh([i - w/2 for i in x], d["Number of Jobcards-issued"], height=w, color=BLUE, label="JC Issued")
axes[1].barh([i + w/2 for i in x], d["Total_Active"], height=w, color=TEAL, label="Active Workers")
axes[1].set_yticks(list(x)); axes[1].set_yticklabels(d["Blocks"], fontsize=8.5)
axes[1].set_xlabel("Count"); axes[1].set_title("Job Cards Issued vs Active Workers", fontsize=10, fontweight="bold")
axes[1].legend(fontsize=9); axes[1].spines[["top","right"]].set_visible(False)
fig.suptitle("FILE 1 — Workforce Overview", fontsize=12, fontweight="bold", y=1.01)
save("fig2_workforce.png")

# ════════════════════════════════════════════════════════════════════
# FIG 3 — WORKER CATEGORY COMPOSITION
# ════════════════════════════════════════════════════════════════════
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
d = df.sort_values("ST_Pct", ascending=True)
others_pct = (100 - d["SC_Pct"] - d["ST_Pct"]).clip(lower=0)
axes[0].barh(d["Blocks"], d["ST_Pct"],   color=TEAL,   label="ST",     height=0.65)
axes[0].barh(d["Blocks"], d["SC_Pct"],   color=PURPLE, label="SC",     height=0.65, left=d["ST_Pct"])
axes[0].barh(d["Blocks"], others_pct,    color=AMBER,  label="Others", height=0.65, left=d["ST_Pct"]+d["SC_Pct"])
axes[0].set_xlabel("% of Registered Workers"); axes[0].set_title("SC / ST / Others Composition", fontsize=10, fontweight="bold")
axes[0].legend(fontsize=9); axes[0].spines[["top","right"]].set_visible(False)
hbar(axes[1], df, "Women_Pct", PINK, "Women Active Workers (%)", "Women Participation Among Active Workers (%)", xlim=(50, 70))
axes[1].axvline(50, color="grey", linestyle="--", lw=0.8, label="50% mark")
axes[1].legend(fontsize=9)
fig.suptitle("FILE 1 — Worker Category & Gender Composition", fontsize=12, fontweight="bold", y=1.01)
save("fig3_worker_composition.png")

# ════════════════════════════════════════════════════════════════════
# FIG 4 — MONTHLY HOUSEHOLD DEMAND & PERSONDAYS (state aggregate)
# ════════════════════════════════════════════════════════════════════
hh_monthly = df[HH_COLS].sum().values
pd_monthly = df[PD_COLS].sum().values
fig, axes = plt.subplots(2, 1, figsize=(13, 8), sharex=True)
axes[0].fill_between(MONTH_ABR, hh_monthly, alpha=0.18, color=BLUE)
axes[0].plot(MONTH_ABR, hh_monthly, marker="o", color=BLUE, lw=2.2, ms=6, label="Households")
for i, (x, y) in enumerate(zip(MONTH_ABR, hh_monthly)):
    axes[0].annotate(f"{y/1000:.1f}K", (x, y), xytext=(0, 8), textcoords="offset points", ha="center", fontsize=8)
axes[0].set_ylabel("Household Count"); axes[0].set_title("Monthly Household Demand (Bokaro total)", fontsize=10, fontweight="bold")
axes[0].spines[["top","right"]].set_visible(False)
axes[1].fill_between(MONTH_ABR, pd_monthly, alpha=0.18, color=TEAL)
axes[1].plot(MONTH_ABR, pd_monthly, marker="s", color=TEAL, lw=2.2, ms=6, label="Persondays")
for i, (x, y) in enumerate(zip(MONTH_ABR, pd_monthly)):
    axes[1].annotate(f"{y/1000:.0f}K", (x, y), xytext=(0, 8), textcoords="offset points", ha="center", fontsize=8)
axes[1].set_ylabel("Persondays"); axes[1].set_title("Monthly Persondays Generated (Bokaro total)", fontsize=10, fontweight="bold")
axes[1].spines[["top","right"]].set_visible(False)
axes[1].set_xlabel("Month")
fig.suptitle("FILE 1 — Seasonal Demand & Employment Pattern", fontsize=12, fontweight="bold")
save("fig4_monthly_trends.png")

# ════════════════════════════════════════════════════════════════════
# FIG 5 — MONTHLY HEATMAP (persondays per block)
# ════════════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(14, 5))
heat = df[["Blocks"] + PD_COLS].set_index("Blocks")
heat.columns = MONTH_ABR
sns.heatmap(heat, annot=True, fmt=",d", cmap="YlOrRd", ax=ax,
            linewidths=0.4, linecolor="#eee", cbar_kws={"label": "Persondays"}, annot_kws={"size": 7.5})
ax.set_title("FILE 1 — Monthly Persondays by Block (Heatmap)", fontsize=11, fontweight="bold")
ax.set_xlabel(""); ax.set_ylabel("")
save("fig5_heatmap_persondays.png")

# ════════════════════════════════════════════════════════════════════
# FIG 6 — AADHAAR PIPELINE
# ════════════════════════════════════════════════════════════════════
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
d = df.sort_values("Aadhaar_Pct", ascending=True)
hbar(axes[0], d, "Aadhaar_Pct", BLUE, "Aadhaar Seeded (%)", "Aadhaar Coverage (% of Total Workers)", xlim=(55, 98))
hbar(axes[1], d, "NPCI_Pct", TEAL, "NPCI Success (%)", "NPCI Success (% of Aadhaar Seeded)", xlim=(70, 95))
fig.suptitle("FILE 1 — Aadhaar & NPCI Coverage", fontsize=12, fontweight="bold", y=1.01)
save("fig6_aadhaar_npci.png")

# ════════════════════════════════════════════════════════════════════
# FIG 7 — BANKING CHANNEL COMPOSITION
# ════════════════════════════════════════════════════════════════════
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
bank_totals = pd.DataFrame({
    "Channel": ["Commercial Banks","Cooperative & Others","RRBs","Post Office"],
    "Count":   [df["Bankcommerical"].sum(), df["Bank Cooperative and others"].sum(),
                df["Bank RRB's"].sum(), df["Post Office"].sum()]
})
wedge, texts, autotexts = axes[0].pie(bank_totals["Count"], labels=bank_totals["Channel"],
                                       autopct="%1.1f%%", colors=[BLUE, TEAL, AMBER, CORAL],
                                       startangle=90, wedgeprops=dict(width=0.55))
for at in autotexts: at.set_fontsize(9)
axes[0].set_title("Banking Channel Distribution (All Blocks)", fontsize=10, fontweight="bold")
d = df.copy()
w = 0.2; x = np.arange(len(d))
for i, (col, color, label) in enumerate([("Bankcommerical", BLUE, "Commercial"),
                                          ("Bank Cooperative and others", TEAL, "Cooperative"),
                                          ("Bank RRB's", AMBER, "RRBs"),
                                          ("Post Office", CORAL, "Post Office")]):
    axes[1].bar(x + i*w, d[col], width=w, color=color, label=label)
axes[1].set_xticks(x + 1.5*w); axes[1].set_xticklabels(d["Blocks"], rotation=30, ha="right", fontsize=8)
axes[1].set_title("Banking Channels by Block", fontsize=10, fontweight="bold")
axes[1].legend(fontsize=8); axes[1].set_ylabel("Account Count")
axes[1].spines[["top","right"]].set_visible(False)
fig.suptitle("FILE 1 — Banking Infrastructure", fontsize=12, fontweight="bold", y=1.01)
save("fig7_banking.png")

# ════════════════════════════════════════════════════════════════════
# FIG 8 — CORRELATION HEATMAP (Bokaro)
# ════════════════════════════════════════════════════════════════════
corr_cols = {
    "Total Exp":       "Total_Exp",
    "Labour %":        "Labour_Pct",
    "Employment %":    "Employment_Rate",
    "Aadhaar %":       "Aadhaar_Pct",
    "NPCI %":          "NPCI_Pct",
    "Women %":         "Women_Pct",
    "ST %":            "ST_Pct",
    "SC %":            "SC_Pct",
    "PD/HH":           "PD_per_HH",
    "JC Active %":     "JC_Active_Rate",
}
corr_df = df[[v for v in corr_cols.values()]].copy()
corr_df.columns = list(corr_cols.keys())
fig, ax = plt.subplots(figsize=(10, 8))
mask = np.triu(np.ones_like(corr_df.corr(), dtype=bool))
sns.heatmap(corr_df.corr(), annot=True, fmt=".2f", cmap="RdYlGn",
            center=0, square=True, linewidths=0.5, ax=ax,
            annot_kws={"size": 9}, mask=mask)
ax.set_title("FILE 1 — Correlation Heatmap (Bokaro Block Metrics)", fontsize=11, fontweight="bold")
save("fig8_bokaro_correlation.png")

# ════════════════════════════════════════════════════════════════════
# FIG 9 — MASTER WORK: TOTAL & NEW WORKS BY TYPE
# ════════════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(13, 9))
d = mw.sort_values("Total_Works", ascending=True)
ax.barh(d["Work_Type"], d["Total_Works"],  color=BLUE,  alpha=0.75, label="Total Works (Spillover+New)", height=0.65)
ax.barh(d["Work_Type"], d["New_Works"],    color=TEAL,  alpha=0.9,  label="New Works", height=0.65)
ax.set_xscale("log"); ax.set_xlabel("Number of Works (log scale)")
ax.set_title("FILE 2 — Total vs New Works by Work Type", fontsize=11, fontweight="bold")
ax.legend(fontsize=9); ax.tick_params(axis="y", labelsize=8.5)
ax.spines[["top","right"]].set_visible(False)
save("fig9_works_total_vs_new.png")

# ════════════════════════════════════════════════════════════════════
# FIG 10 — MASTER WORK: PERSONDAYS BY TYPE (horizontal bar)
# ════════════════════════════════════════════════════════════════════
cat_colors = {"Natural Resources": BLUE, "Individual/Vulnerable": TEAL,
              "SHG / NRLM": AMBER, "Rural Infrastructure": CORAL}
fig, ax = plt.subplots(figsize=(13, 8))
d = mw.sort_values("Persondays", ascending=True)
colors = [cat_colors[c] for c in d["Category"]]
bars = ax.barh(d["Work_Type"], d["Persondays"], color=colors, height=0.65)
for bar, val in zip(bars, d["Persondays"]):
    ax.text(bar.get_width()*1.01, bar.get_y()+bar.get_height()/2,
            f"{val/1e5:.1f}L", va="center", ha="left", fontsize=8)
ax.set_xlabel("Persondays"); ax.set_title("FILE 2 — Persondays Generated by Work Type", fontsize=11, fontweight="bold")
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=c, label=k) for k, c in cat_colors.items()], fontsize=9)
ax.tick_params(axis="y", labelsize=8.5); ax.spines[["top","right"]].set_visible(False)
save("fig10_persondays_by_work.png")

# ════════════════════════════════════════════════════════════════════
# FIG 11 — MASTER WORK: ESTIMATED COST (only types with cost > 0)
# ════════════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(11, 5))
d = mw[mw["Est_Cost_Lakhs"] > 0].sort_values("Est_Cost_Lakhs", ascending=True)
colors = [cat_colors[c] for c in d["Category"]]
bars = ax.barh(d["Work_Type"], d["Est_Cost_Lakhs"], color=colors, height=0.55)
for bar, val in zip(bars, d["Est_Cost_Lakhs"]):
    ax.text(bar.get_width()*1.01, bar.get_y()+bar.get_height()/2,
            f"₹{val:,.0f}L", va="center", ha="left", fontsize=8.5)
ax.set_xlabel("Estimated Cost (₹ Lakh)")
ax.set_title("FILE 2 — Estimated Cost by Work Type (types with cost data)", fontsize=11, fontweight="bold")
ax.legend(handles=[Patch(color=c, label=k) for k, c in cat_colors.items()], fontsize=9)
ax.tick_params(axis="y", labelsize=9); ax.spines[["top","right"]].set_visible(False)
save("fig11_estimated_cost.png")

# ════════════════════════════════════════════════════════════════════
# FIG 12 — MASTER WORK: CATEGORY AGGREGATES (4-panel)
# ════════════════════════════════════════════════════════════════════
cat_agg = mw.groupby("Category").agg(
    Total_Works=("Total_Works","sum"),
    New_Works=("New_Works","sum"),
    HHs=("HHs_Covered","sum"),
    Persondays=("Persondays","sum"),
    Est_Cost=("Est_Cost_Lakhs","sum"),
).reset_index()
cat_colors_list = [cat_colors[c] for c in cat_agg["Category"]]

fig, axes = plt.subplots(2, 2, figsize=(13, 9))
for ax_i, (col, title, ylbl) in zip(axes.flat, [
    ("Total_Works", "Total Works", "Works"),
    ("New_Works",   "New Works",   "Works"),
    ("HHs",         "HH Coverage", "Households"),
    ("Persondays",  "Persondays",  "Persondays"),
]):
    ax_i.bar(cat_agg["Category"], cat_agg[col], color=cat_colors_list, width=0.5)
    ax_i.set_title(title, fontsize=10, fontweight="bold")
    ax_i.set_ylabel(ylbl, fontsize=9)
    ax_i.tick_params(axis="x", labelsize=8, rotation=12)
    ax_i.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x/1e6:.1f}M" if x>=1e6 else f"{x/1e3:.0f}K"))
    ax_i.spines[["top","right"]].set_visible(False)
fig.suptitle("FILE 2 — Work Category Aggregates", fontsize=12, fontweight="bold")
save("fig12_category_aggregates.png")

# ════════════════════════════════════════════════════════════════════
# FIG 13 — MASTER WORK: SPILLOVER RATIO
# ════════════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(13, 8))
d = mw.sort_values("New_Work_Share", ascending=True)
ax.barh(d["Work_Type"], d["New_Work_Share"],   color=TEAL,  label="New Works %",      height=0.65)
ax.barh(d["Work_Type"], 100 - d["New_Work_Share"], color=CORAL, label="Spillover Works %", height=0.65,
        left=d["New_Work_Share"])
ax.axvline(50, color="grey", linestyle="--", lw=0.8)
ax.set_xlabel("% of Total Works"); ax.set_title("FILE 2 — New vs Spillover Work Share by Type", fontsize=11, fontweight="bold")
ax.legend(fontsize=9); ax.tick_params(axis="y", labelsize=8.5); ax.spines[["top","right"]].set_visible(False)
save("fig13_spillover_analysis.png")

# ════════════════════════════════════════════════════════════════════
# FIG 14 — SCATTER: New Works vs Persondays (master work)
# ════════════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(11, 7))
for cat, color in cat_colors.items():
    d = mw[mw["Category"] == cat]
    ax.scatter(d["New_Works"], d["Persondays"], color=color, label=cat, s=80, alpha=0.85, edgecolors="white", lw=0.5)
    for _, row in d.iterrows():
        short = row["Work_Type"][:22] + ("…" if len(row["Work_Type"]) > 22 else "")
        ax.annotate(short, (row["New_Works"], row["Persondays"]), fontsize=7,
                    xytext=(5, 3), textcoords="offset points", color="#444")
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlabel("New Works (log)", fontsize=10); ax.set_ylabel("Persondays (log)", fontsize=10)
ax.set_title("FILE 2 — New Works vs Persondays Generated (log-log)", fontsize=11, fontweight="bold")
ax.legend(fontsize=9); ax.spines[["top","right"]].set_visible(False)
save("fig14_scatter_works_vs_persondays.png")

