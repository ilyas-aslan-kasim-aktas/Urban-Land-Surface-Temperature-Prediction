# Cross-City Generalization of Machine Learning Models for Urban Land Surface Temperature Prediction

Kasım Aktaş, İlyas Aslan · AID202 Foundations of Machine Learning, Hacettepe University, Fall 2026 (Project 18)

> **Draft.** Sections marked *TODO* are still open (final report link, licence).

How well does a model that predicts land surface temperature (LST) from Landsat 8/9 NDVI, NDBI and albedo in one city work in another city it has never seen? We train models in Ankara and test them in Konya, and the other way round. Within-city and cross-city errors are always compared on the same test cells. We also measure how much of the loss a few labelled cells from the target city can recover.

**Main findings** (test RMSE in °C; details and all numbers in the notebooks):

- **Every model is worse in the other city, in 30 of 30 random splits.** Ridge loses +0.58 (Ankara test) and +0.36 (Konya test). Random Forest loses about twice as much (+0.96 / +0.88).
- **Flexible models win at home and lose most abroad.** Random Forest beats Ridge within a city but not across cities. Tuning (block cross-validation, a wider grid) does not change this.
- **A small CNN on 30 × 30 pixel patches is best within a city.** Within-city RMSE is 1.49 / 1.66 against Ridge's 1.96 / 2.02 (4 km blocks, 10 seeds). Its transfer depends on the direction: best into Ankara, worse than Ridge into Konya. A light tuning changed its errors by at most 0.01 °C.
- **The acquisition date matters.** Scenes taken on the same day transfer almost for free. Summer scenes a month apart cost about 1 °C, mostly as a constant shift.
- **Recalibration helps when the error is a shift.** On Dataset 2 in summer, 10–20 labelled pixels of the target city remove 71–93 % of the cross-city gap of Ridge (43–70 % for Random Forest). For flexible models most of the error is a wrong pattern rather than a shift, so a calibration helps them much less. A single labelled cell almost always makes things worse.
- **Transfer to a different climate costs far more.** Samsun (humid Black Sea coast) was added as a third city. Between Samsun and the other two cities Ridge and Random Forest lose 2.0–3.1 °C, against 0.4–1.0 °C between Ankara and Konya (30 random splits). 60–92 % of this loss disappears when the mean error of every date is removed. That part mixes weather, acquisition date (2–10 days apart) and climate, which this data cannot separate. What remains is smaller for Ridge (0.2–0.8 °C) than for Random Forest (0.3–1.2 °C) in all four directions. In raw RMSE, however, Random Forest is better than Ridge when the test city is Samsun.

Final report: *TODO: link*

## Repository structure

| Path | Content |
|---|---|
| `ksm_landsat_preprocessing.ipynb` | **Step 1.** Builds Dataset 1 and the Samsun data from the Landsat rasters: QA masking, scaling, NDVI / NDBI / albedo, 300 m grid, cell means → `processed/` |
| `example.ipynb` | **Step 2.** All main experiments: baselines, Ridge, Random Forest, both datasets, spatial block splits, block CV, the CNN and its tuning, the third city Samsun |
| `calibration.ipynb` | **Step 3.** Recalibration of the cross-city models with *k* labelled target-city cells (Dataset 1, Dataset 2, saved CNN predictions) |
| `LST_Level2/` | Landsat 8/9 Collection 2 Level-2 rasters: 6 summer dates × 3 cities. Bands SR_B2, B4, B5, B6, B7, ST_B10, QA_PIXEL, QA_RADSAT; 30 m, EPSG:32636 (Samsun: EPSG:32637) |
| `kasim_google_earth_engine_code.md` | Google Earth Engine script that exported the Ankara and Konya rasters in `LST_Level2/` (raw band values, no processing) |
| `samsun_google_earth_engine_code.js` | The same export for the Samsun rasters |
| `processed/` | **Dataset 1**: 300 m cells, 1,000 per city (250 per quadrant within 12 km of the centre), six dates |
| `processed/samsun_all_dates.csv` | **Third city**: same format as Dataset 1. 1,000 cells drawn at random from the land cells with valid data, because about 40 % of the 12 km circle is sea |
| `Ankara_Konya_urban_rural_L8_2021.csv` | **Dataset 2**: 30 m pixels labelled urban / rural, one winter and one summer scene per city (2021), prepared with Google Earth Engine |
| `ankara_all_dates.csv`, `konya_all_dates.csv` | Earlier GEE export (500 random cells per city) used **only** for the progress report; not used by the notebooks |
| `cnn_results.csv`, `cnn_predictions.csv.gz` | CNN, Ridge and RF on the 4 km block split, 10 seeds: test RMSE and per-row predictions (written by `example.ipynb`) |
| `cnn_tuning.csv`, `cnn_tuned_results.csv`, `cnn_tuned_predictions.csv.gz` | CNN tuning on the validation blocks and the 10-seed evaluation of the chosen setting |
| `calibration_d1.csv`, `calibration_d1_blocks.csv`, `calibration_d2.csv`, `calibration_cnn.csv` | Calibration results (written by `calibration.ipynb`) |
| `three_city_runs.csv` | Every model trained in each of the three cities and tested in all of them, random and 4 km block splits (written by `example.ipynb`) |
| `requirements.txt` | Python packages |

## Setup

The notebooks were run with Python 3.14 on CPU (no GPU needed).

```bash
pip install -r requirements.txt
```

For a smaller CPU-only PyTorch build, see the comment in `requirements.txt`.

## Reproducing the results

Run the notebooks from the repository root, in this order. All splits and models use fixed seeds.

| Notebook | What it writes | Run time (12-core CPU) |
|---|---|---|
| `ksm_landsat_preprocessing.ipynb` | `processed/ankara_all_dates.csv`, `processed/konya_all_dates.csv`, `processed/samsun_all_dates.csv` | short |
| `example.ipynb` | `cnn_*.csv`, `cnn_*_predictions.csv.gz`, `three_city_runs.csv` | about 2 h with the saved CNN results; about 3.7 h plus 3.5 h for the CNN tuning if everything is retrained |
| `calibration.ipynb` | `calibration_*.csv` | about 3 min with the saved results; about 1.5 h if everything is recomputed |

**Saved results are reused.** The long runs check what is already saved before they train anything: `RUN_CNN`, `RUN_CNN_TUNING` (in `example.ipynb`) and `RUN_CALIBRATION` (in `calibration.ipynb`). They only train or compute the seeds that are missing from their CSV files. With the files in this repository, running a notebook again retrains nothing in these sections. Delete a results file to recompute it.

`calibration.ipynb` copies the few helper functions it needs from `example.ipynb`. Its first cells check that its uncalibrated results equal those of `example.ipynb`.

## Where each result comes from

| Result | Notebook, section |
|---|---|
| Within- vs cross-city drop, 30 seeds, Wilcoxon test | `example.ipynb`, *Proving the cross-city performance drop* |
| Baselines vs Ridge vs Random Forest | `example.ipynb`, *Model comparison: baselines vs. Ridge vs. Random Forest* |
| Dataset 2: seasonal models, cross-city shift, urban / rural | `example.ipynb`, *Second dataset …*, *Cross-city generalization on the 2021 dataset*, *Model comparison on Dataset 2* |
| Spatial block split (2 km, 4 km) | `example.ipynb`, *Spatial block split* |
| Validation split vs block cross-validation | `example.ipynb`, *Hyperparameter selection …* |
| Why Random Forest transfers worse; wider RF grid | `example.ipynb`, *Why does Random Forest transfer worse than Ridge?*, *Is the weaker transfer of Random Forest a tuning problem?* |
| CNN on raster patches, patch-overlap control | `example.ipynb`, *A simple CNN on raster patches* |
| CNN tuning | `example.ipynb`, *Tuning the CNN* |
| Transfer to and from Samsun | `example.ipynb`, *Third city: Samsun* |
| Recalibration with *k* target-city cells | `calibration.ipynb` (Dataset 1 random split and 4 km blocks, Dataset 2 per season, CNN) |

*TODO: map to the table and figure numbers of the final report.*

## Data

Landsat 8/9 Collection 2 Level-2 data are provided by the U.S. Geological Survey and were accessed through Google Earth Engine (Gorelick et al., 2017). Dataset 1 dates: 2024-06-21, 2024-07-31, 2024-08-16, 2025-06-24, 2025-07-10, 2025-08-11 (the same dates in both cities). Samsun dates (path 175, row 31): 2024-06-15, 2024-08-02, 2024-08-10, 2025-06-26, 2025-07-20, 2025-08-13. Dataset 2 dates: winter 2021-02-05 (both cities), summer 2021-07-31 (Ankara) and 2021-06-29 (Konya).

## Licence

*TODO*
