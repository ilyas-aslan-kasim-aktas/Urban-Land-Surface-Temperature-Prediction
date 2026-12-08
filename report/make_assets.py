"""Runs the project notebook's code and exports LaTeX tables + figures for the progress report.

Usage (from the repository root):
    python report/make_assets.py . report
"""
import json, sys, os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np, pandas as pd

repo, out = sys.argv[1], sys.argv[2]
os.chdir(repo)
os.makedirs(f"{out}/figures", exist_ok=True); os.makedirs(f"{out}/tables", exist_ok=True)
nb = json.load(open("example.ipynb"))
g = {"display": lambda *a, **k: None, "print": lambda *a, **k: None}
for c in nb["cells"]:
    if c["cell_type"] != "code": continue
    src = "".join(c["source"])
    if "display(ankara.head())" in src:
        src = "ankara = pd.read_csv('ankara_all_dates.csv'); konya = pd.read_csv('konya_all_dates.csv')"
    exec(src, g)
    plt.close("all")

def write(name, s):
    open(f"{out}/tables/{name}.tex", "w").write(s); print("wrote", name)

# ---------- Table 1: data summary ----------
A, K, d2 = g["ankara"], g["konya"], g["dataset2"]
rows = []
for city, df in [("Ankara", A), ("Konya", K)]:
    rows.append(f"1 (2024--25) & {city} & 6 (summer) & {df['grid_id'].nunique()} cells & {len(df):,} \\\\")
for city in ["Ankara", "Konya"]:
    df = d2[d2["city"] == city]
    rows.append(f"2 (2021) & {city} & 2 (win., sum.) & {df['grid_id'].nunique():,} pixels & {len(df):,} \\\\")
write("tab_data", r"""\begin{table}[!htb]
\caption{Datasets used in this study (after filtering). Scene dates are given in the text.}
\label{tab:data}
\vskip 0.05in
\centering\small
\setlength{\tabcolsep}{4pt}
\begin{tabular}{lllrr}
\toprule
Dataset & City & Scenes & Spatial units & Rows \\
\midrule
""" + "\n".join(rows) + r"""
\bottomrule
\end{tabular}
\end{table}
""")

# ---------- Table 2: main dataset within vs cross (30 seeds) + Wilcoxon ----------
sr, wt = g["seed_results"], g["wilcoxon_table"]
def ms(col): return f"{sr[col].mean():.2f} $\\pm$ {sr[col].std():.2f}"
lines = []
for city, within, cross, gap in [("Ankara", "Ankara_within", "Konya->Ankara", "gap_Ankara_test"),
                                 ("Konya", "Konya_within", "Ankara->Konya", "gap_Konya_test")]:
    p = float(wt.loc[wt["Test city"] == city, "Wilcoxon p-value"].iloc[0])
    ptxt = "$<0.001$" if p < 0.001 else f"{p:.2f}"
    lo, hi = np.percentile(sr[gap], [2.5, 97.5])
    lines.append(f"{city} & {ms(within)} & {ms(cross)} & +{sr[gap].mean():.2f} [{lo:.2f}, {hi:.2f}] & {(sr[gap]>0).mean()*100:.0f}\\% & {ptxt} \\\\")
n_seeds = len(sr)
write("tab_main_cross", r"""\begin{table}[!htb]
\caption{Dataset~1: within-city vs.\ cross-city Ridge on the \emph{same} test cells, over """ + str(n_seeds) + r""" random grouped splits (mean $\pm$ std of RMSE, $^\circ$C). Gap = cross $-$ within, with the 2.5--97.5 percentile range over splits. $p$: one-sided paired Wilcoxon test on per-cell errors (seed 42).}
\label{tab:main}
\vskip 0.05in
\centering
\resizebox{\columnwidth}{!}{%
\begin{tabular}{lccccc}
\toprule
Test & Within & Cross & Gap & Cross & Wilcoxon \\
city & RMSE & RMSE & [2.5, 97.5\%] & worse & $p$ \\
\midrule
""" + "\n".join(lines) + r"""
\bottomrule
\end{tabular}}
\end{table}
""")

# ---------- Table 3: 2021 per season (10 seeds) + bias (seed 42) ----------
ss, ct = g["seed_summary_2021"], g["cross_table_2021"]
lines = []
for (city, season), r in ss.iterrows():
    row42 = ct[(ct["Test city"] == city) & (ct["Season"] == season) & (ct["Land use"] == "all")].iloc[0]
    label = f"{city}, {season}" + ("$^\\dagger$" if season == "winter" else "")
    lines.append(f"{label} & {r['within_RMSE']:.2f} & {r['cross_RMSE']:.2f} & +{r['mean_gap']:.2f} & {row42['Within R²']:.2f} / {row42['Cross R²']:.2f} & {row42['Cross bias']:+.2f} \\\\")
n2 = len(g["seed_table_2021"]["seed"].unique())
write("tab_2021_cross", r"""\begin{table}[!htb]
\caption{Dataset~2: within-city vs.\ cross-city seasonal Ridge models on the same test pixels. RMSE and gap are means over """ + str(n2) + r""" splits; R$^2$ (within / cross) and cross-city bias (observed $-$ predicted, $^\circ$C) are for seed 42. $^\dagger$Both cities imaged on the same day (winter); summer scenes were acquired on different days.}
\label{tab:2021}
\vskip 0.05in
\centering
\resizebox{\columnwidth}{!}{%
\begin{tabular}{lccccc}
\toprule
Test city, & Within & Cross & Gap & R$^2$ & Cross \\
season & RMSE & RMSE & & (w / c) & bias \\
\midrule
""" + "\n".join(lines) + r"""
\bottomrule
\end{tabular}}
\end{table}
""")

# ---------- Table 4: urban - rural ----------
ut = g["uhi_table_2021"]
lines = [f"{r['Test city']} & {r['Season']} & {r['Observed urban − rural (°C)']:+.2f} & {r['Within-city model (°C)']:+.2f} & {r['Cross-city model (°C)']:+.2f} \\\\" for _, r in ut.iterrows()]
write("tab_2021_uhi", r"""\begin{table}[!htb]
\caption{Urban $-$ rural mean LST difference ($^\circ$C) on the Dataset~2 test pixels: observed vs.\ predicted by the within-city and cross-city models (seed 42).}
\label{tab:uhi}
\vskip 0.05in
\centering\small
\begin{tabular}{llccc}
\toprule
City & Season & Observed & Within & Cross \\
\midrule
""" + "\n".join(lines) + r"""
\bottomrule
\end{tabular}
\end{table}
""")

# ---------- Figures ----------
plt.rcParams.update({"font.size": 9})
res, ba = g["results"], g["best_alpha"]
fig, ax = plt.subplots(figsize=(3.3, 2.3))
ax.plot(res["alpha"], res["train_rmse"], label="Train")
ax.plot(res["alpha"], res["val_rmse"], label="Validation")
ax.axvline(ba, color="r", ls="--", lw=1, label=f"best $\\alpha$ = {ba:.2f}")
ax.set_xscale("log"); ax.set_xlabel(r"$\alpha$"); ax.set_ylabel("RMSE (°C)")
ax.legend(fontsize=7); ax.grid(alpha=0.3); fig.tight_layout()
fig.savefig(f"{out}/figures/alpha_curve_ankara.pdf"); plt.close(fig); print("wrote alpha_curve_ankara.pdf")

fig, axes = plt.subplots(1, 2, figsize=(3.3, 2.4), sharey=True)
for ax, city, w, c in [(axes[0], "Ankara test", "Ankara_within", "Konya->Ankara"),
                       (axes[1], "Konya test", "Konya_within", "Ankara->Konya")]:
    ax.boxplot([sr[w], sr[c]], widths=0.5)
    ax.set_xticks([1, 2], ["Within", "Cross"]); ax.set_title(city, fontsize=9); ax.grid(alpha=0.3)
axes[0].set_ylabel("RMSE (°C)"); fig.tight_layout()
fig.savefig(f"{out}/figures/seed_boxplot_main.pdf"); plt.close(fig); print("wrote seed_boxplot_main.pdf")

# ---------- Table 5: main dataset, single split (seed 42) ----------
ra, rk = g["results_ankara_model"], g["results_konya_model"]
def row(label, r):
    return f"{label} & {r['RMSE']:.2f} & {r['MAE']:.2f} & {r['R²']:.2f} \\\\"
lines = []
for name, r in zip(["Train", "Validation", "Test", "Konya (all data)"], ra.to_dict("records")):
    lines.append(row(name, r))
lines.append(r"\midrule")
lines.append(r"\multicolumn{4}{l}{\emph{Trained on Konya}} \\")
for name, r in zip(["Train", "Validation", "Test", "Ankara (all data)"], rk.to_dict("records")):
    lines.append(row(name, r))
write("tab_main_single", r"""\begin{table}[!htb]
\caption{Dataset~1, single split (seed 42): Ridge trained on one city and evaluated on its own train / validation / test sets and on all data of the other city. Best $\alpha$: """ + f"{g['best_alpha']:.2f}" + r""" (Ankara), """ + f"{g['best_alpha_konya']:.3f}" + r""" (Konya).}
\label{tab:single}
\vskip 0.05in
\centering\small
\begin{tabular}{lccc}
\toprule
Evaluated on & RMSE & MAE & R$^2$ \\
\midrule
\multicolumn{4}{l}{\emph{Trained on Ankara}} \\
""" + "\n".join(lines) + r"""
\bottomrule
\end{tabular}
\end{table}
""")

# ---------- Table 6: 2021 pooled vs seasonal (seed 42) ----------
st = g["seasonal_table_2021"]
lines = []
for city in ["Ankara", "Konya"]:
    for season in ["summer", "winter"]:
        pooled = st[st["Name"] == f"{city} | {season} | pooled model"].iloc[0]
        sep = st[st["Name"] == f"{city} | {season} | seasonal model"].iloc[0]
        lines.append(f"{city}, {season} & {pooled['RMSE']:.2f} & {sep['RMSE']:.2f} & {pooled['R²']:.2f} & {sep['R²']:.2f} \\\\")
write("tab_2021_seasonal", r"""\begin{table}[!htb]
\caption{Dataset~2, within-city test results (seed 42): one pooled model for both seasons vs.\ a separate model per season, evaluated on the same test pixels of each season.}
\label{tab:seasonal}
\vskip 0.05in
\centering\small
\setlength{\tabcolsep}{4pt}
\begin{tabular}{lcccc}
\toprule
 & \multicolumn{2}{c}{RMSE ($^\circ$C)} & \multicolumn{2}{c}{R$^2$} \\
City, season & Pooled & Seasonal & Pooled & Seasonal \\
\midrule
""" + "\n".join(lines) + r"""
\bottomrule
\end{tabular}
\end{table}
""")

# ---------- Table 7: 2021 cross-city by land use (seed 42) ----------
lu = ct[ct["Land use"] != "all"]
lines = []
for _, r in lu.iterrows():
    lines.append(f"{r['Test city']}, {r['Season']}, {r['Land use']} & {int(r['n'])} & {r['Within RMSE']:.2f} & {r['Cross RMSE']:.2f} & {r['Within bias']:+.2f} & {r['Cross bias']:+.2f} \\\\")
write("tab_2021_landuse", r"""\begin{table}[!htb]
\caption{Dataset~2: within-city vs.\ cross-city results separately for urban and rural test pixels (seed 42). Bias = observed $-$ predicted ($^\circ$C).}
\label{tab:landuse}
\vskip 0.05in
\centering
\resizebox{\columnwidth}{!}{%
\begin{tabular}{lccccc}
\toprule
Test city, season, & $n$ & Within & Cross & Within & Cross \\
land use & & RMSE & RMSE & bias & bias \\
\midrule
""" + "\n".join(lines) + r"""
\bottomrule
\end{tabular}}
\end{table}
""")

# numbers for the text (printed for checking)
print("best alpha Ankara main:", round(ba, 3), "| Konya main:", round(g["best_alpha_konya"], 3))
print(g["same_test_table"].round(3).to_string())
