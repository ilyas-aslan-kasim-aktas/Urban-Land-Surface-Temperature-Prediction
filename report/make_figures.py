"""Figures of the final report. Run from the repository root: python report/make_figures.py

Reads the saved results (CSV files) and the Landsat rasters. Only the partial dependence figure trains
models: Ridge and Random Forest for seed 42, with the same code as 02_experiments.ipynb.
"""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import rasterio
from matplotlib.colors import LinearSegmentedColormap, ListedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from pyproj import Transformer

OUT = "report/figures/"
CITY = {"Ankara": "#257de0", "Konya": "#f47230", "Samsun": "#00b894"}
INK, MUTED, GRID = "#191919", "#666666", "#e7e7e7"
DIVERGING = LinearSegmentedColormap.from_list("div", ["#0e3d7e", "#338ced", "#efefef", "#ec4647", "#8c1c1d"])
MODEL_NAMES = ["mean", "date_mean", "ridge", "rf"]
LABEL = {"mean": "Mean", "date_mean": "Date mean", "ridge": "Ridge", "rf": "RF", "cnn": "CNN", "cnn_cell": "CNN-cell"}
plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"], "mathtext.fontset": "stix",
    "font.size": 8, "axes.titlesize": 8, "axes.labelsize": 8, "xtick.labelsize": 7, "ytick.labelsize": 7,
    "legend.fontsize": 7, "axes.edgecolor": "#c2c2c2", "axes.linewidth": 0.6, "grid.color": GRID, "grid.linewidth": 0.5,
    "axes.grid": True, "axes.axisbelow": True, "axes.spines.top": False, "axes.spines.right": False,
    "xtick.color": MUTED, "ytick.color": MUTED, "text.color": INK, "axes.labelcolor": INK,
    "legend.frameon": False, "pdf.fonttype": 42, "savefig.dpi": 250})


def save(fig, name):
    fig.savefig(f"{OUT}{name}.pdf", bbox_inches="tight", pad_inches=0.02)
    fig.savefig(f"{PREVIEW}/{name}.png", bbox_inches="tight", pad_inches=0.02, dpi=170) if PREVIEW else None
    plt.close(fig)


PREVIEW = False
frames = {c: pd.read_csv(f"data/processed/{c.lower()}_all_dates.csv").query("valid_fraction >= 0.95").reset_index(drop=True) for c in CITY}
DATE_MAP = {"2024-06-15": "2024-06-21", "2024-08-02": "2024-07-31", "2024-08-10": "2024-08-16",
            "2025-06-26": "2025-06-24", "2025-07-20": "2025-07-10", "2025-08-13": "2025-08-11"}


# 1. Study areas: LST of one scene per city
def fig_maps():
    scenes = {"Ankara": "20240816", "Konya": "20240816", "Samsun": "20240810"}
    fig, axes = plt.subplots(1, 3, figsize=(5.5, 1.85), layout="constrained")
    for ax, (city, day) in zip(axes, scenes.items()):
        with rasterio.open(f"data/LST_Level2/{city.lower()}_{day}_level2_raw.tif") as src:
            st, qa, sat = (src.read(b).astype(float) for b in (6, 7, 8))
            ext = [0, src.width * 0.03, 0, src.height * 0.03]
            bad = (st == src.nodata) | ((qa.astype(int) & 191) != 0) | (sat != 0)
        lst = np.where(bad, np.nan, st * 0.00341802 + 149 - 273.15)
        im = ax.imshow(lst, cmap="inferno", vmin=25, vmax=50, extent=ext, interpolation="nearest")
        ax.set_title(f"{city}, {day[:4]}-{day[4:6]}-{day[6:]}"); ax.grid(False)
        ax.set_xticks([]); ax.set_yticks([]); ax.spines[:].set_visible(False)
        ax.plot([0, 5], [0.2, 0.2], color=INK, lw=1.5, clip_on=False); ax.text(0, 0.7, "5 km", fontsize=6.5, va="bottom")
    fig.colorbar(im, ax=axes, shrink=0.85, label="LST (°C)", extend="both", pad=0.01)
    save(fig, "study_areas")


# 2. Input of the CNN: one 30 x 30 patch and the architecture
def fig_cnn():
    df = frames["Ankara"]
    row = df[df["date"] == "2024-08-16"].sort_values("ndvi").iloc[-120]
    with rasterio.open("data/LST_Level2/ankara_20240816_level2_raw.tif") as src:
        d, tr = src.read(), src.transform
    b, r, n, s1, s2 = (d[i].astype(float) * 0.0000275 - 0.2 for i in range(5))
    chan = {"NDVI": (n - r) / (n + r), "NDBI": (s1 - n) / (s1 + n),
            "albedo": 0.356 * b + 0.130 * r + 0.373 * n + 0.085 * s1 + 0.072 * s2 - 0.0018}
    x, y = Transformer.from_crs(4326, 32636, always_xy=True).transform(row["longitude"], row["latitude"])
    x0, y0 = round((x - 150) / 300) * 300, round((y - 150) / 300) * 300
    c, rr = int(round((x0 - tr.c) / 30)) - 10, int(round((tr.f - (y0 + 300)) / 30)) - 10
    fig = plt.figure(figsize=(5.5, 1.25))
    for i, (k, a) in enumerate(chan.items()):
        ax = fig.add_axes([0.0 + i * 0.105, 0.17, 0.098, 0.43]); p = a[rr:rr + 30, c:c + 30]
        ax.imshow(p, cmap="Greys_r", interpolation="nearest"); ax.set_title(k, fontsize=7, pad=2)
        ax.add_patch(plt.Rectangle((9.5, 9.5), 10, 10, fill=False, ec="#f47230", lw=1.2))
        ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
    ax = fig.add_axes([0.0, 0, 1, 1]); ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    ax.text(0.155, 0.04, "+ valid-pixel mask, 4 × 30 × 30", ha="center", fontsize=7, color=MUTED)
    boxes = [("Conv 3×3, 16\nReLU", 0.415), ("Conv 3×3, 32\nReLU, max-pool 2", 0.54), ("Conv 3×3, 32\nReLU", 0.665), ("Average pool\nto 3 × 3", 0.775), ("Dense 32\ndropout 0.3", 0.893)]
    for (t, xc) in boxes:
        ax.text(xc, 0.4, t, ha="center", va="center", fontsize=6.3, bbox=dict(boxstyle="round,pad=0.35", fc="#eef4fc", ec="#84b9f3", lw=0.7))
    arrow = dict(arrowstyle="-|>", color=MUTED, lw=0.7, shrinkA=0, shrinkB=0, mutation_scale=6)
    for a, bb in [(0.318, 0.364), (0.4665, 0.4785), (0.6025, 0.6145), (0.7165, 0.7275), (0.8235, 0.8435), (0.9425, 0.962)]:
        ax.annotate("", (bb, 0.4), (a, 0.4), arrowprops=arrow)
    ax.text(0.982, 0.4, "LST", ha="center", va="center", fontsize=7.5, fontweight="bold")
    ax.text(0.893, 0.9, "date (one-hot, 6)", ha="center", va="center", fontsize=6.5, color=MUTED)
    ax.annotate("", (0.893, 0.565), (0.893, 0.83), arrowprops=arrow)
    save(fig, "cnn")


# 3. Dataset 1: within-city and cross-city RMSE, 30 random splits
def fig_box():
    d = pd.read_csv("results/three_city_runs.csv")
    d = d[(d["Split"] == "random cell") & (d["Trained on"] != "Samsun")]
    fig, axes = plt.subplots(1, 2, figsize=(5.5, 1.75), sharey=True, layout="constrained")
    for ax, city in zip(axes, ["Ankara", "Konya"]):
        for j, train in enumerate(["Ankara", "Konya"]):
            data = [d[(d["Test city"] == city) & (d["Model"] == m) & (d["Trained on"] == train)]["RMSE"] for m in MODEL_NAMES]
            bp = ax.boxplot(data, positions=np.arange(4) + (j - 0.5) * 0.34, widths=0.26, patch_artist=True,
                            medianprops=dict(color=INK, lw=0.9), flierprops=dict(marker=".", ms=2.5, mec=MUTED),
                            whiskerprops=dict(color=MUTED, lw=0.7), capprops=dict(color=MUTED, lw=0.7))
            for b in bp["boxes"]:
                b.set(facecolor=CITY[train], edgecolor="white", lw=0.4)
        ax.set_xticks(range(4), [LABEL[m] for m in MODEL_NAMES]); ax.set_title(f"Tested on {city}"); ax.grid(axis="x", visible=False)
    axes[0].set_ylabel("Test RMSE (°C)")
    axes[1].legend(handles=[Patch(fc=CITY[c], label=f"trained on {c}") for c in ["Ankara", "Konya"]], loc="upper right")
    save(fig, "main_boxplot")


# 4. Partial dependence, seed 42 (models trained with the code of 02_experiments.ipynb)
def fig_pdp():
    cells = json.load(open("02_experiments.ipynb"))["cells"]

    def code_cell(marker):
        """Source of the one code cell of 02_experiments.ipynb that contains marker (cells are found by content, not by position)."""
        hits = ["".join(c["source"]) for c in cells if c["cell_type"] == "code" and marker in "".join(c["source"])]
        assert len(hits) == 1, f"{marker!r} found in {len(hits)} cells of 02_experiments.ipynb"
        return hits[0]

    ns = {"display": lambda *a: None}
    exec("\n".join(code_cell(m) for m in ["from sklearn.ensemble import RandomForestRegressor",   # imports
                                          "def split_train_val_test(", "def make_model("])
         + '\nNUMERIC_FEATURES=["ndvi","ndbi","albedo"]\nCAT_FEATURES=["date"]\n', ns)
    F, T = ["ndvi", "ndbi", "albedo", "date"], "lst_c"
    parts = {c: ns["split_train_val_test"](frames[c], random_state=42) for c in ["Ankara", "Konya"]}
    models = {(m, c): ns["tune_model"](m, tr, va, F, T)[0] for m in ["ridge", "rf"] for c, (tr, va, _) in parts.items()}
    ref = pd.concat([p[2] for p in parts.values()]); pooled = pd.concat([frames["Ankara"], frames["Konya"]])
    fig, axes = plt.subplots(1, 3, figsize=(5.5, 1.75), sharey=True, layout="constrained")
    for ax, f, name in zip(axes, F, ["NDVI", "NDBI", "Albedo"]):
        grid = np.linspace(*np.percentile(pooled[f], [1, 99]), 30)
        for (m, c), model in models.items():
            curve = [model.predict(ref[F].assign(**{f: v})).mean() for v in grid]
            ax.plot(grid, curve, color=CITY[c], ls="--" if m == "ridge" else "-", lw=1.4)
        ax.set_xlabel(name)
    axes[0].set_ylabel("Mean predicted LST (°C)")
    axes[0].legend(handles=[Line2D([], [], color=CITY[c], ls=ls, lw=1.4, label=f"{m}, {c}") for m, ls in [("Ridge", "--"), ("RF", "-")]
                            for c in ["Ankara", "Konya"]], loc="upper left", handlelength=2.2, borderaxespad=0.1, labelspacing=0.2)
    lo, hi = axes[0].get_ylim(); axes[0].set_ylim(lo, hi + 2.2)
    save(fig, "partial_dependence")


# 5. Where the transferred models are wrong: mean residual per cell (10 seeds, six dates)
def fig_residuals():
    p = pd.read_csv("results/cnn_predictions.csv.gz")
    p = p[p["trained_on"] != p["city"]].groupby(["model", "city", "grid_id", "date"])["pred"].mean().reset_index()
    fig, axes = plt.subplots(2, 4, figsize=(5.5, 2.95), layout="constrained")
    for i, city in enumerate(["Ankara", "Konya"]):
        obs = frames[city]; other = "Konya" if city == "Ankara" else "Ankara"
        g = obs.groupby("grid_id")[["longitude", "latitude", "lst_c"]].mean()
        anom = g["lst_c"] - g["lst_c"].mean()
        ims = [axes[i, 0].scatter(g["longitude"], g["latitude"], c=anom, s=2.2, cmap=DIVERGING, vmin=-6, vmax=6, lw=0)]
        axes[i, 0].set_title(f"{city}: observed" if i == 0 else f"{city}: observed")
        for ax, m in zip(axes[i, 1:], ["ridge", "rf", "cnn"]):
            q = p[(p["model"] == m) & (p["city"] == city)].merge(obs, on=["grid_id", "date"])
            q["res"] = q["lst_c"] - q["pred"]
            h = q.groupby("grid_id")[["longitude", "latitude", "res"]].mean()
            ax.scatter(h["longitude"], h["latitude"], c=h["res"], s=2.2, cmap=DIVERGING, vmin=-6, vmax=6, lw=0)
            ax.set_title(f"{LABEL[m]} from {other}")
        for ax in axes[i]:
            ax.set_xticks([]); ax.set_yticks([]); ax.grid(False); ax.spines[:].set_visible(False)
            ax.set_aspect(1 / np.cos(np.radians(g["latitude"].mean())))
    fig.colorbar(ims[0], ax=axes, shrink=0.6, label="°C", extend="both", pad=0.01)
    save(fig, "residual_maps")


# 6. Recalibration with k labelled cells of the target city
def fig_calibration():
    d1 = pd.read_csv("results/calibration_d1_blocks.csv"); d2 = pd.read_csv("results/calibration_d2.csv"); d2 = d2[d2["season"] == "summer"]
    fig, axes = plt.subplots(1, 4, figsize=(5.5, 1.65), layout="constrained")
    K = [1, 5, 10, 20, 50, 100]
    for ax, (d, city, method, title) in zip(axes, [(d2, "Ankara", "shift", "Dataset 2, summer\nKonya → Ankara"), (d2, "Konya", "shift", "Dataset 2, summer\nAnkara → Konya"),
                                                   (d1, "Ankara", "date_shift", "Dataset 1\nKonya → Ankara"), (d1, "Konya", "date_shift", "Dataset 1\nAnkara → Konya")]):
        for m, col in [("ridge", "#257de0"), ("rf", "#f47230")]:
            g = d[(d["model"] == m) & (d["test_city"] == city)].groupby(["method", "k"])["rmse"].mean()
            ax.plot(K, g[method].reindex(K), "-o", color=col, ms=2.8, lw=1.3)
            ax.axhline(g["none"].iloc[0], color=col, ls=":", lw=1); ax.axhline(g["within"].iloc[0], color=col, ls="--", lw=0.8)
        loc = d[(d["model"] == "ridge") & (d["test_city"] == city) & (d["method"] == "local")].groupby("k")["rmse"].mean().reindex(K).dropna()
        ax.plot(loc.index, loc, "-s", color=MUTED, ms=2.5, lw=1)
        ax.set_xscale("log"); ax.set_xticks([1, 10, 100], ["1", "10", "100"]); ax.minorticks_off(); ax.set_title(title, fontsize=7.5)
    axes[0].set_ylabel("Test RMSE (°C)"); fig.supxlabel("Labelled cells or pixels of the target city, $k$", fontsize=8)
    h = [Line2D([], [], color="#257de0", marker="o", ms=2.8, label="Ridge, corrected"), Line2D([], [], color="#f47230", marker="o", ms=2.8, label="RF, corrected"),
         Line2D([], [], color=MUTED, marker="s", ms=2.5, label="local Ridge"), Line2D([], [], color=MUTED, ls=":", label="uncorrected"), Line2D([], [], color=MUTED, ls="--", lw=0.8, label="own city")]
    fig.legend(handles=h, loc="outside upper center", ncols=5, columnspacing=1.2, handlelength=1.8)
    save(fig, "calibration")


# 7. Samsun: temperature level per date, and the gap before and after removing it
def fig_samsun():
    fig, axes = plt.subplots(1, 2, figsize=(5.5, 1.75), layout="constrained", width_ratios=[1, 1.35])
    ax = axes[0]
    for c, df in frames.items():
        m = (df["date"].map(DATE_MAP) if c == "Samsun" else df["date"]).to_frame("date").assign(y=df["lst_c"]).groupby("date")["y"].mean()
        ax.plot(range(6), m, "-o", color=CITY[c], ms=3, lw=1.4, label=c)
    ax.set_xticks(range(6), [f"{x[8:]}/{x[5:7]}\n{x[:4]}" for x in m.index], fontsize=6); ax.set_ylabel("Mean LST (°C)"); ax.legend(loc="upper left", borderaxespad=0.1, labelspacing=0.2)
    ax.set_ylim(35, 52)
    d = pd.read_csv("results/three_city_runs.csv"); d = d[d["Split"] == "random cell"]
    key = ["seed", "Model", "Test city"]; own = d[d["Trained on"] == d["Test city"]]
    g = d.merge(own[key + ["RMSE", "RMSE without date bias"]], on=key, suffixes=("", " own")); g = g[g["Trained on"] != g["Test city"]]
    g["gap"] = g["RMSE"] - g["RMSE own"]; g["gap2"] = g["RMSE without date bias"] - g["RMSE without date bias own"]
    ax = axes[1]; pairs = [("Ankara", "Konya"), ("Konya", "Ankara"), ("Ankara", "Samsun"), ("Konya", "Samsun"), ("Samsun", "Ankara"), ("Samsun", "Konya")]
    for i, (a, b) in enumerate(pairs):
        for m, off, col, light in [("ridge", -0.2, "#257de0", "#b6d5f8"), ("rf", 0.2, "#f47230", "#fbd0b8")]:
            q = g[(g["Trained on"] == a) & (g["Test city"] == b) & (g["Model"] == m)]
            ax.bar(i + off, q["gap"].mean(), 0.36, color=light); ax.bar(i + off, q["gap2"].mean(), 0.36, color=col)
    ax.set_xticks(range(6), [f"{a[0]} → {b[0]}" for a, b in pairs]); ax.grid(axis="x", visible=False); ax.set_ylabel("Cross-city gap (°C)")
    ax.legend(handles=[Patch(fc="#b6d5f8", label="Ridge, total"), Patch(fc="#257de0", label="Ridge, date levels removed"), Patch(fc="#fbd0b8", label="RF, total"),
                       Patch(fc="#f47230", label="RF, date levels removed")], ncols=2, loc="upper center", columnspacing=0.8, handlelength=1.1, borderaxespad=0.1, fontsize=6.5)
    ax.set_ylim(0, 4.3)
    save(fig, "samsun")


if __name__ == "__main__":
    import sys
    PREVIEW = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--preview=")), False)
    todo = [a for a in sys.argv[1:] if not a.startswith("--preview=")] or ["maps", "cnn", "box", "pdp", "residuals", "calibration", "samsun"]
    for name in todo:
        globals()[f"fig_{name}"]()
