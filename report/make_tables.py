"""Tables of the final report, written from the saved result files. Run from the repository root: python report/make_tables.py"""
import json
import re
import pandas as pd

OUT = "report/tables/"
NAME = {"mean": "Mean", "date_mean": "Date mean", "ridge": "Ridge", "rf": "Random Forest", "cnn": "CNN ($30\\times30$)", "cnn_cell": "CNN-cell ($10\\times10$)"}
f2 = lambda v: f"{v:.2f}".replace("-0.00", "0.00").replace("-", "$-$")
runs = pd.read_csv("results/three_city_runs.csv")
OTHER = {"Ankara": "Konya", "Konya": "Ankara"}


def write(name, spec, head, rows):
    body = "\n".join(r if r.startswith("\\") else r + r" \\" for r in rows)
    open(f"{OUT}{name}.tex", "w").write(f"\\begin{{tabular}}{{@{{}}{spec}@{{}}}}\n\\toprule\n{head}\n\\midrule\n{body}\n\\bottomrule\n\\end{{tabular}}\n")


# Main comparison: 30 random splits and 10 splits by 4 km blocks
m = runs.groupby(["Split", "Test city", "Model", "Trained on"])[["RMSE", "R²"]].mean()
rows = []
for city in OTHER:
    for i, model in enumerate(["mean", "date_mean", "ridge", "rf"]):
        cells = []
        for split in ["random cell", "4 km blocks"]:
            own, other = m.loc[(split, city, model, city)], m.loc[(split, city, model, OTHER[city])]
            cells += [f2(own["RMSE"]), f2(other["RMSE"]), f2(other["RMSE"] - own["RMSE"]), f2(own["R²"]), f2(other["R²"])]
        rows.append(f"{city if i == 0 else ''} & {NAME[model]} & " + " & ".join(cells))
    if city == "Ankara":
        rows.append("\\midrule")
write("main", "llccccccccccc"[:12],
      "& & \\multicolumn{5}{c}{Random cells, 30 splits} & \\multicolumn{5}{c}{4\\,km blocks, 10 splits} \\\\\n\\cmidrule(lr){3-7}\\cmidrule(l){8-12}\n"
      "& & \\multicolumn{3}{c}{RMSE ($^\\circ$C)} & \\multicolumn{2}{c}{$R^2$} & \\multicolumn{3}{c}{RMSE ($^\\circ$C)} & \\multicolumn{2}{c}{$R^2$} \\\\\n"
      "Test city & Model & own & other & gap & own & other & own & other & gap & own & other \\\\", rows)

# CNN comparison on the 4 km block split; R² = 1 - RMSE² / Var(test LST) is taken from the notebook output
cnn = pd.read_csv("results/cnn_results.csv")
c = cnn.groupby(["test_city", "model", "setting"])[["rmse_all", "rmse_clean"]].agg(["mean", "std"])
nb = json.load(open("02_experiments.ipynb"))["cells"]
text = next("".join("".join(o.get("text", [])) + "".join(o.get("data", {}).get("text/plain", [])) + "\n" for o in x["outputs"]) for x in nb
            if x["cell_type"] == "code" and "CNN comparison: test R²" in "".join(x["source"]))
text = text[text.index("CNN comparison: test R²"):]
r2 = {}
for (city, setting), line in zip([("Ankara", "cross"), ("Ankara", "within"), ("Konya", "cross"), ("Konya", "within")],
                                 [l for l in text.splitlines() if re.search(r"(cross|within)\s+\d", l)][:4]):
    assert setting in line
    for model, v in zip(["ridge", "rf", "cnn", "cnn_cell"], re.findall(r"(\d\.\d+) ±", line)):
        r2[(city, setting, model)] = float(v)
rows = []
for model in ["ridge", "rf", "cnn", "cnn_cell"]:
    cells = []
    for city in OTHER:
        for s in ["within", "cross"]:
            v = c.loc[(city, model, s), "rmse_all"]; cells.append(f"{v['mean']:.2f} {{\\scriptsize$\\pm${v['std']:.2f}}}")
        cells += [f2(r2[(city, "within", model)]), f2(r2[(city, "cross", model)])]
    rows.append(f"{NAME[model]} & " + " & ".join(cells))
write("cnn", "lcccccccc", "& \\multicolumn{4}{c}{Tested on Ankara} & \\multicolumn{4}{c}{Tested on Konya} \\\\\n\\cmidrule(lr){2-5}\\cmidrule(l){6-9}\n"
      "& \\multicolumn{2}{c}{RMSE ($^\\circ$C)} & \\multicolumn{2}{c}{$R^2$} & \\multicolumn{2}{c}{RMSE ($^\\circ$C)} & \\multicolumn{2}{c}{$R^2$} \\\\\n"
      "Model & own & other & own & other & own & other & own & other \\\\", rows)

# Dataset 2 per season, 10 splits by location (summary table of 02_experiments.ipynb, checked against calibration_d2.csv)
d2 = pd.read_csv("results/calibration_d2.csv")
d2 = d2[d2["method"].eq("within") | (d2["method"].eq("none") & d2["k"].eq(1))].groupby(["season", "test_city", "model", "method"])["rmse"].mean()
MEAN_ROW = {("summer", "Ankara"): (3.694, 4.750), ("winter", "Ankara"): (2.454, 2.497), ("summer", "Konya"): (4.710, 5.610), ("winter", "Konya"): (2.424, 2.470)}
rows = []
for model in ["mean", "ridge", "rf"]:
    cells = []
    for season in ["winter", "summer"]:
        for city in OTHER:
            own, other = MEAN_ROW[(season, city)] if model == "mean" else (d2[(season, city, model, "within")], d2[(season, city, model, "none")])
            cells += [f2(own), f2(other), f2(other - own)]
    rows.append(f"{NAME[model]} & " + " & ".join(cells))
write("dataset2", "lcccccccccccc", "& \\multicolumn{6}{c}{Winter (same day)} & \\multicolumn{6}{c}{Summer (32 days apart)} \\\\\n\\cmidrule(lr){2-7}\\cmidrule(l){8-13}\n"
      "& \\multicolumn{3}{c}{Ankara} & \\multicolumn{3}{c}{Konya} & \\multicolumn{3}{c}{Ankara} & \\multicolumn{3}{c}{Konya} \\\\\n"
      "Model & own & other & gap & own & other & gap & own & other & gap & own & other & gap \\\\", rows)

# Samsun: every training city on every test city, 4 km blocks, before and after a date shift with 10 labelled cells
cal = pd.concat([pd.read_csv("results/calibration_samsun_blocks.csv"),
                 pd.read_csv("results/calibration_cnn.csv").query("model == 'cnn'"),
                 pd.read_csv("results/calibration_cnn_samsun.csv").query("model == 'cnn'")])
cal = cal[cal["method"].eq("date_shift") & cal["k"].eq(10)].groupby(["test_city", "model", "trained_on"])["rmse"].mean()
s = pd.read_csv("results/cnn_samsun_results.csv").groupby(["test_city", "model", "trained_on"])["rmse_all"].agg(["mean", "std"])
CITIES = ["Ankara", "Konya", "Samsun"]
rows = []
for city in CITIES:
    for i, model in enumerate(["ridge", "rf", "cnn"]):
        cells = []
        for t in CITIES:
            v = s.loc[(city, model, t)]
            mean = f"\\textbf{{{v['mean']:.2f}}}" if t == city else f"{v['mean']:.2f}"
            cells.append(f"{mean} {{\\scriptsize$\\pm${v['std']:.2f}}}")
        cells += ["--" if t == city else f2(cal[(city, model, t)]) for t in CITIES]
        rows.append(f"{city if i == 0 else ''} & {NAME[model]} & " + " & ".join(cells))
    if city != "Samsun":
        rows.append("\\midrule")
write("samsun", "llcccccc", "& & \\multicolumn{3}{c}{RMSE ($^\\circ$C), trained in} & \\multicolumn{3}{c}{after date shift, 10 cells} \\\\\n"
      "\\cmidrule(lr){3-5}\\cmidrule(l){6-8}\nTest city & Model & Ankara & Konya & Samsun & Ankara & Konya & Samsun \\\\", rows)
