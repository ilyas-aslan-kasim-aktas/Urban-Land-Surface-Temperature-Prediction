# Cross-City Generalization of Machine Learning Models for Urban Land Surface Temperature Prediction

Kasım Aktaş, İlyas Aslan · AID202 Foundations of Machine Learning, Hacettepe University, Fall 2026 (Project 18)

How well does a model that predicts land surface temperature (LST) from Landsat 8/9 NDVI, NDBI and albedo in one city work in another city it has never seen? We train models in Ankara and test them in Konya, and the other way round, and add Samsun as a third city with a different (humid) climate. Within-city and cross-city errors are always compared on the same test cells. We also measure how much of the loss a few labelled cells from the target city can recover.

**Main findings** (test RMSE in °C; details and all numbers in the notebooks):

- **Every model is worse in the other city, in 30 of 30 random splits.** Ridge loses +0.58 (Ankara test) and +0.36 (Konya test). Random Forest loses about twice as much (+0.96 / +0.88).
- **Flexible models win at home and lose most abroad.** Random Forest beats Ridge within a city, but not between Ankara and Konya (into Samsun it is better). Tuning (block cross-validation, a wider grid) does not change this.
- **A small CNN on 30 × 30 pixel patches is best within a city.** Within-city RMSE is 1.49 / 1.66 / 1.58 (Ankara / Konya / Samsun) against Ridge's 1.96 / 2.02 / 2.07 (4 km blocks, 10 seeds). Its transfer depends on the direction: between Ankara and Konya it is best into Ankara and worse than Ridge into Konya; from Samsun to Ankara and Konya Ridge transfers best. A light tuning changed its errors by at most 0.01 °C.
- **The acquisition date matters.** Scenes taken on the same day transfer almost for free. Summer scenes a month apart cost about 1 °C, mostly as a constant shift.
- **Transfer to a different climate costs far more.** Between Samsun and the other two cities Ridge and Random Forest lose 2.0–3.1 °C, against 0.4–1.0 °C between Ankara and Konya (30 random splits). A single constant shift explains little of this, but 60–92 % of the loss disappears when the mean error of every date is removed: the date levels of Samsun move against those of Ankara and Konya (correlation −0.7). That part mixes weather, acquisition date (2–10 days apart) and climate, which this data cannot separate.
- **Recalibration helps when the error is a shift, and with Samsun the shift depends on the date.** With 10 labelled target-city cells, a separate shift per date (`date_shift`) removes 58–91 % of the gap in the four directions with Samsun (4 km blocks), against 4–77 % between Ankara and Konya; a single shift and a linear correction hardly help. After this calibration the models end up close to each other (for example 2.10–2.17 °C for all four models from Samsun to Ankara). Into Samsun, a Ridge trained on 20 Samsun cells alone is still better than any calibrated transferred model. On Dataset 2 in summer, 10–20 labelled pixels remove 71–93 % of the gap of Ridge (43–70 % for Random Forest). A single labelled cell is not enough: between Ankara and Konya it makes the error larger in more than half of the cases (about two thirds with 4 km blocks).

Final report: [report/AID202_P18_Final_Report.pdf](report/AID202_P18_Final_Report.pdf) (LaTeX source and figures in `report/`)

## Repository structure

```
01_preprocessing.ipynb   Step 1: Landsat rasters -> 300 m cell data (Dataset 1 and Samsun)
02_experiments.ipynb     Step 2: all main experiments
03_calibration.ipynb     Step 3: recalibration with k labelled target-city cells
data/                    input data
gee/                     Google Earth Engine export scripts
results/                 saved results written by the notebooks
report/                  final report (LaTeX), its figures, tables and the scripts that draw them
docs/                    progress report and final presentation
```

| Path | Content |
|---|---|
| `01_preprocessing.ipynb` | Builds Dataset 1 and the Samsun data from the Landsat rasters: QA masking, scaling, NDVI / NDBI / albedo, 300 m grid, cell means → `data/processed/` |
| `02_experiments.ipynb` | Baselines, Ridge, Random Forest, both datasets, spatial block splits, block CV, why Random Forest transfers worse, the CNN and its tuning, R² tables, the third city Samsun (cell-mean models and CNN), report figures |
| `03_calibration.ipynb` | Recalibration of the cross-city models: Dataset 1 (random split and 4 km blocks), Dataset 2 per season, saved CNN predictions, Samsun (Ridge / Random Forest and CNN) |
| `data/LST_Level2/` | Landsat 8/9 Collection 2 Level-2 rasters: 6 summer dates × 3 cities. Bands SR_B2, B4, B5, B6, B7, ST_B10, QA_PIXEL, QA_RADSAT; 30 m, EPSG:32636 (Samsun: EPSG:32637) |
| `data/processed/` | **Dataset 1** (`ankara_all_dates.csv`, `konya_all_dates.csv`): 300 m cells, 1,000 per city (250 per quadrant within 12 km of the centre), six dates. **Third city** (`samsun_all_dates.csv`): same format; 1,000 cells drawn at random from the land cells with valid data, because about 40 % of the 12 km circle is sea |
| `data/Ankara_Konya_urban_rural_L8_2021.csv` | **Dataset 2**: 30 m pixels labelled urban / rural, one winter and one summer scene per city (2021), prepared with Google Earth Engine |
| `data/legacy/` | Earlier GEE export (500 random cells per city), used **only** for the progress report; not used by the notebooks |
| `gee/landsat_l2_ankara_konya_2024_2025.js` | Google Earth Engine script that exported the Ankara and Konya rasters in `data/LST_Level2/` (raw band values, no processing) |
| `gee/landsat_l2_samsun_2024_2025.js` | The same export for the Samsun rasters |
| `gee/landsat_l2_urban_rural_2021.js` | Google Earth Engine script for Dataset 2 (urban / rural pixels, 2021); a later version than the one behind the CSV: it also exports `group_id` and quality-control columns, and its sample size may differ |
| `results/cnn_results.csv`, `results/cnn_predictions.csv.gz` | Ridge, Random Forest and the two CNNs, Ankara and Konya, 4 km blocks, 10 seeds: test RMSE and per-row predictions |
| `results/cnn_tuning.csv`, `results/cnn_tuned_results.csv`, `results/cnn_tuned_predictions.csv.gz` | CNN tuning on the validation blocks and the 10-seed evaluation of the chosen setting |
| `results/three_city_runs.csv` | Baselines, Ridge and Random Forest trained in each of the three cities and tested in all of them, random and 4 km block splits |
| `results/cnn_samsun_results.csv`, `results/cnn_samsun_predictions.csv.gz` | Ridge, Random Forest and the two CNNs in all three cities, 4 km blocks, 10 seeds |
| `results/calibration_*.csv` | Calibration results: `d1` (random split), `d1_blocks`, `d2`, `cnn`, `samsun`, `samsun_blocks`, `cnn_samsun` |
| `report/` | `main.tex` and its style files, `figures/`, `tables/`, the compiled PDF, and `make_figures.py` / `make_tables.py`, which draw the figures and tables from `results/` (run from the repository root). Compile `main.tex` with XeLaTeX or Tectonic (pdfLaTeX can break lines differently and change the page count); the figures need the Times New Roman font |
| `docs/` | Progress report (`P18_progress_report.pdf`) and the final presentation (`presentation/`) |
| `requirements.txt` | Python packages with the exact versions used |

## Setup

The notebooks were run with Python 3.14.10 on CPU (no GPU needed).

```bash
pip install -r requirements.txt
```

For a smaller CPU-only PyTorch build, see the comment in `requirements.txt`.

## Reproducing the results

Run the notebooks from the repository root, in this order. All splits and models use fixed seeds.

| Notebook | What it writes | Run time (12-core CPU) |
|---|---|---|
| `01_preprocessing.ipynb` | `data/processed/*.csv` | about 2 minutes |
| `02_experiments.ipynb` | `results/cnn_*`, `results/three_city_runs.csv` | about 1 h with the saved results; if everything is recomputed, add about 3.7 h (CNN), 3.5 h (CNN tuning), 2.5 h (Samsun CNN) and under 1 h (three cities) |
| `03_calibration.ipynb` | `results/calibration_*.csv` | a few minutes with the saved results; about 3 h if everything is recomputed |

### Saved results and reproducibility

The long runs are saved in `results/` and reused: `RUN_CNN`, `RUN_CNN_TUNING`, `RUN_CNN_SAMSUN` and the three-city run in `02_experiments.ipynb`, and `RUN_CALIBRATION` in `03_calibration.ipynb`. Before they train anything, these cells read their results file and only compute the seeds that are missing; with the files in this repository they retrain nothing. To recompute a part from scratch, delete (or move away) its results file and run the notebook again. All other sections (baselines, Ridge and Random Forest on both datasets, block splits, block CV, the analyses of the errors) are always computed from scratch.

Every saved result was written by the code in the notebooks; nothing was edited by hand. Reproducibility was checked as follows:

- CNN seeds 0–4 were trained a second time from scratch and gave the same RMSE (differences ≤ 1e-15 °C).
- The Samsun CNN run trains the Ankara and Konya models again; they reproduce `results/cnn_results.csv` exactly.
- `03_calibration.ipynb` first recomputes uncalibrated results of `02_experiments.ipynb`, and its three-city run reproduces the two-city calibration files exactly for Ankara ↔ Konya.
- Ridge agrees exactly between all runs. **Random Forest can differ by up to about 0.01 °C between runs**: in a few tunings two settings (`max_depth` None and 20) have exactly the same validation RMSE, because the trees fitted on the training part never reach depth 20. Which one is chosen then depends on rounding at the level of 1e-15 in the parallel computation, and after the refit on train + validation the two give slightly different models. The checks in the notebooks allow for this.

`03_calibration.ipynb` copies the few helper functions it needs from `02_experiments.ipynb`.

Running `01_preprocessing.ipynb` again gives exactly the same cell values (NDVI, NDBI, albedo, LST, `valid_fraction`). Only `longitude` / `latitude` can differ in the last digit (about 1e-14°), depending on the PROJ version behind `pyproj`; this is below a millimetre and leaves the spatial blocks unchanged.

## Where each result comes from

| Result | Notebook, section |
|---|---|
| Within- vs cross-city drop, 30 seeds, Wilcoxon test | `02_experiments.ipynb`, *Proving the cross-city performance drop* |
| Baselines vs Ridge vs Random Forest | `02_experiments.ipynb`, *Model comparison: baselines vs. Ridge vs. Random Forest* |
| Dataset 2: seasonal models, cross-city shift, urban / rural | `02_experiments.ipynb`, *Second dataset …*, *Cross-city generalization on the 2021 dataset*, *Model comparison on Dataset 2* |
| Spatial block split (2 km, 4 km) | `02_experiments.ipynb`, *Spatial block split* |
| Validation split vs block cross-validation | `02_experiments.ipynb`, *Hyperparameter selection …* |
| Why Random Forest transfers worse; wider RF grid | `02_experiments.ipynb`, *Why does Random Forest transfer worse than Ridge?*, *Is the weaker transfer of Random Forest a tuning problem?* |
| CNN on raster patches, patch-overlap control | `02_experiments.ipynb`, *A simple CNN on raster patches* |
| CNN tuning | `02_experiments.ipynb`, *Tuning the CNN* |
| R² of every experiment | `02_experiments.ipynb`, *R² for every experiment* |
| Transfer to and from Samsun (cell-mean models) | `02_experiments.ipynb`, *Third city: Samsun* |
| Transfer to and from Samsun (CNN) | `02_experiments.ipynb`, *CNN with the third city Samsun* |
| Report figures | `02_experiments.ipynb`, *Figures for the final report*; `report/make_figures.py` |
| Recalibration, Ankara and Konya | `03_calibration.ipynb`, *Dataset 1: …* (random split, 4 km blocks, CNN), *Dataset 2: calibration per season* |
| Recalibration with Samsun | `03_calibration.ipynb`, *Third city: Samsun*, *Samsun: calibrating the CNN* |

Tables and figures of the final report:

| In the report | Content | Source |
|---|---|---|
| Table 1 | Datasets | `data/processed/`, `data/Ankara_Konya_urban_rural_L8_2021.csv` |
| Table 2, Figure 3 | Baselines, Ridge and Random Forest, Ankara and Konya | `results/three_city_runs.csv` |
| Table 3 | CNN comparison | `results/cnn_results.csv`; R² from `02_experiments.ipynb`, *R² for every experiment* |
| Table 4 | Dataset 2 per season | `results/calibration_d2.csv`; Mean row from `02_experiments.ipynb`, *Model comparison on Dataset 2* |
| Table 5 | Three cities with the CNN, before and after `date_shift` | `results/cnn_samsun_results.csv`, `calibration_samsun_blocks.csv`, `calibration_cnn.csv`, `calibration_cnn_samsun.csv` |
| Figures 1, 2 | CNN input and architecture, study areas | `data/LST_Level2/`, `data/processed/` |
| Figure 4 | Partial dependence (seed 42) | `02_experiments.ipynb`, *Why does Random Forest transfer worse than Ridge?* |
| Figure 5 | Error maps | `results/cnn_predictions.csv.gz` |
| Figure 6 | Recalibration | `results/calibration_d1_blocks.csv`, `results/calibration_d2.csv` |
| Figure 7 | Samsun: date levels and gap | `data/processed/`, `results/three_city_runs.csv` |

## Data

Landsat 8/9 Collection 2 Level-2 data are provided by the U.S. Geological Survey and were accessed through Google Earth Engine (Gorelick et al., 2017). Landsat data are in the public domain; the files in `data/` are exports and products of these data. Dataset 1 dates: 2024-06-21, 2024-07-31, 2024-08-16, 2025-06-24, 2025-07-10, 2025-08-11 (the same dates in both cities). Samsun dates (path 175, row 31): 2024-06-15, 2024-08-02, 2024-08-10, 2025-06-26, 2025-07-20, 2025-08-13. Dataset 2 dates: winter 2021-02-05 (both cities), summer 2021-07-31 (Ankara) and 2021-06-29 (Konya).

## Licence

The code is released under the MIT Licence (see `LICENSE`).
