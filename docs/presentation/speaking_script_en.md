# Speaking script (English) · 10-slide version

AID 202 · P18 · 22 December 2026 · slides: `presentation/AID202_P18_10slides.pptx`

## How to use it

- **Do not memorise it.** Know the **bold** first sentence of each slide and its one or two numbers; say the rest in your own words. The text is a reminder of what to say, not something to read out; it sounds better when it does not sound learned.
- The slides are kept plain on purpose. Things said in the talk that are **not** on the slides: what LST and labels are, what the baselines are, the dates (5 February, 31 July, 29 June), the direction of the bias, the Dataset 1 preprocessing (masking, 30 m pixels to 300 m cells, the 95 percent filter, sampling), the CNN input, a simple architecture summary and the "CNN / cell only" difference, the leakage and "cell's own pixels" checks.
- Ratios such as "Random Forest's loss is about half of its own-city error" and "Ridge's rise is a third of Random Forest's" were worked out from the slide numbers and the box plot; say "about".
- The 0.7–0.8 degrees and 24 / 43 on slide 6 come from a single split (seed 42); the other numbers are averages over repeats.
- **Time:** 8 minutes in total, questions included. The script is **873 words**; at 140 words a minute it takes about **6:14**, which leaves about **1:46** for questions. At a slower 120 words a minute it takes 7:16; if you run over, cut from the "If you run over" list below.

| Slide | Target time | Words |
|---|---|---|
| 1 · Title | 0:15 | 35 |
| 2 · Problem and related work | 0:45 | 110 |
| 3 · Data, setup and hypotheses | 1:10 | 159 |
| 4 · Main result | 0:30 | 68 |
| 5 · Robustness | 0:25 | 63 |
| 6 · Why Random Forest transfers worse | 0:45 | 107 |
| 7 · Date effect | 0:35 | 81 |
| 8 · CNN (preliminary) | 1:15 | 173 |
| 9 · Takeaways, limits, next steps | 0:35 | 77 |
| 10 · Questions | — | — |
| **Total** | **6:14** | **873** |

---

## Slide 1 · Title  (0:15)

*(Short pause; do not dwell on the heat-map image.)*

Hello, we are Kasım Aktaş and İlyas Aslan. **Our question: if a model learns surface temperature in Ankara, does it still work in Konya, a city it has never seen?** And the other way round?

## Slide 2 · Problem and related work  (0:45)

*(Do not read the bullets; point at the research question, go quickly through related work and the "what we do differently" box.)*

**Urban heat raises health risks and cooling demand, so planners need fine-scale land surface temperature maps, LST.** But satellites give us LST only on clear days, and most cities have no labelled data, that is, known temperatures to train on. NDVI, NDBI and albedo, which describe vegetation, built-up areas and surface brightness, are much easier to get. So: how well does a model trained on these three indices in one city predict temperature in a city it has never seen? Earlier work stays in one city, does a different task, or notes that neighbouring pixels are not independent. We measure two-way transfer, on the same test cells, with spatial blocks.

## Slide 3 · Data, setup and hypotheses  (1:10)

*(Point at the histograms (the two cities look alike, the differences are small), then the 2×2 box; go quickly through the preprocessing sentence; do not read the bullets on the right; say the hypotheses from the boxes at the bottom.)*

**We have two datasets.** For the main one we took Landsat 8 and 9 surface reflectance and temperature products, masked clouds, shadow, snow, water and saturated pixels, computed the indices, averaged the 30-metre pixels into 300-metre cells, and dropped cells under 95 percent valid pixels. A thousand cells per city, within 12 kilometres of the centre, the same six summer dates. Models get NDVI, NDBI, albedo and the date, and predict LST. Two of the five are baselines, simple rivals to beat: "mean" predicts the average, "date mean" the average of that day. Then Ridge, a linear model, Random Forest and a CNN. We predict Ankara's test cells with a model trained in Ankara and one trained in Konya; the error difference, the gap, is the price of changing city. Error is RMSE, a typical error in degrees. Our hypotheses: H1, since the relation is nonlinear, Random Forest beats Ridge; H2, every model is worse in an unseen city.

## Slide 4 · Main result  (0:30)

*(Point at "within" and "cross" on the plot; touch the gap lines underneath.)*

**First result: every model is worse in the other city, in 30 of 30 random splits.** In the plot, "within" is the error in its own city, "cross" in the other. Ridge loses about half a degree, Random Forest nearly one, about half of its own-city error. At home Random Forest beats Ridge, so H1 holds there; across cities Ridge wins on two thirds of the test cells.

## Slide 5 · Robustness  (0:25)

*(Do not walk through the table; give the direction and point at the last two rows.)*

**Is this just one lucky split?** Neighbouring cells look alike, so random splits can be optimistic; we also used 2 and 4 kilometre blocks, and the second dataset. The direction is the same everywhere, and Random Forest always loses most. The lesson is in the last two rows: same-day winter scenes transfer almost free, summer scenes a month apart cost about a degree.

## Slide 6 · Why Random Forest transfers worse  (0:45)

*(Plot first (dashed = Ridge, solid = RF; blue Ankara, orange Konya), then the three rows; finish on the last sentence.)*

**Why does Random Forest transfer worse? Three clues.** First, it is not a constant shift: even after removing the average bias, its error still rises by about 0.7 to 0.8 degrees, Ridge's by a third of that. Second, the cities react differently to the same index. In the plot, dashed is Ridge, solid is Random Forest, blue Ankara, orange Konya. For Ridge, one more unit of NDBI means 24 degrees in Ankara and 43 in Konya, and the forest curves bend differently too. Third, tuning does not fix it; less than 0.04 degrees. The flexible model learns each city's own shape, and that shape does not travel.

## Slide 7 · Date effect  (0:35)

*(Show the summer and winter panels in the plot; go through the three orange numbers in turn.)*

**On the second dataset we looked at the date.** In winter both cities were captured on 5 February; in summer, Ankara on 31 July and Konya on 29 June. The summer loss is about a degree, mostly a constant shift: the Konya model predicts Ankara 2.6 degrees too cold, the Ankara model predicts Konya 2.6 too warm. Remove the shift and cross-city error equals within-city error. But each city has a single summer scene, so we cannot separate date from city.

## Slide 8 · CNN (preliminary)  (1:15)

*(Show the PRELIMINARY label and the "CNN / CNN cell only" line above the table; do not read the table row by row; go through the three boxes at the bottom in order.)*

**Last, a spatial model, preliminary: five seeds, untuned.** Ridge and Random Forest see each cell as one average. The CNN reads a small picture: the cell's hundred pixels plus a 300-metre margin, a 30 by 30 patch, in four channels: NDVI, NDBI, albedo and a valid-pixel mask. The architecture is simple: three small convolution layers summarise the patch, then the date is added and one temperature comes out. "Cell only" is the same network seeing just the cell's own pixels, so the difference is the neighbourhood. At home the CNN is best, about 0.4 degrees better than Ridge, and cell only gives almost the same, so the gain is probably detail inside the cell that an average hides; we did not test that separately. Patches overlap, but on rows sharing no pixel with training the gain is the same. In transfer, Konya to Ankara the CNN is still best; Ankara to Konya it is worse than Ridge, in five seeds of five, and there the neighbourhood hurts: cell only is 0.25 degrees better.

## Slide 9 · Takeaways, limits, next steps  (0:35)

*(Count the three numbers; run through the boxes quickly; end with thanks.)*

**Three takeaways.** One: changing city always costs accuracy; H2 holds. Two: flexible models win at home and lose most abroad; H1 holds only within a city. Three: the date matters as much as the model. Limits: two nearby cities, three indices, five CNN seeds; tuning Random Forest and giving the CNN its neighbourhood did not help. Next: other climates, recalibration with a few labelled target cells, a tuned CNN. Thank you, we are happy to take questions.

## Slide 10 · Questions

*(Keep the slide up; answer from the list below.)*

We are happy to take questions.

---

## If you run over

1. Slide 2: drop the related-work sentence; "earlier work stays in one city or does a different task, we measure two-way transfer" is enough (about 10 s).
2. Slide 3: shorten the preprocessing to "we masked clouds and water and averaged 30 m pixels into 300 m cells" (about 15 s).
3. Slide 5: say only "the direction is the same in every row; same-day scenes lose nothing, a month apart costs a degree" (about 10 s).
4. Slide 6: drop the third clue (tuning); it comes back on slide 9 (about 8 s).
5. Slide 8: drop the channel and architecture sentences (keep the "cell only" definition) and the leakage sentence (about 20 s).
6. Slide 9: drop the side clause about tuning and the CNN neighbourhood (about 5 s).

If two of you present, a natural split is slides 1–5 (435 words) and 6–9 (438 words); slide 6 opens with a question, which makes the hand-over easy.

## Terms (what may be unclear in the talk)

| Term | One-sentence explanation |
|---|---|
| LST | Land surface temperature: the temperature of the surface the satellite sees (°C), not air temperature. The model's target. |
| Landsat Level-2 | A ready-made, atmospherically corrected product: surface reflectance and surface temperature bands plus quality bands (QA_PIXEL, QA_RADSAT). |
| Pixel mask (QA) | Quality flags that remove unreliable pixels: cloud, cloud shadow, snow, water or saturation. |
| NDVI | Vegetation index: (near-infrared − red) / (near-infrared + red). Higher means greener. |
| NDBI | Built-up index: (shortwave infrared − near-infrared) / (their sum). Higher means more built-up. |
| Albedo | Share of sunlight the surface reflects (0–1); a bright surface has high albedo. Computed from the Landsat bands with a broadband albedo formula. |
| Label | The measured value a model learns to predict; here LST. A city "without labels" is one where the temperature is not known. |
| RMSE | Root of the mean squared error; a "typical error" in degrees that weighs large errors more. |
| Gap | Cross-city RMSE minus within-city RMSE, on the same test cells. The price of changing city. |
| Within / cross | Within: the model is tested in its own city. Cross: it is tested in the other city. |
| Baseline | Mean: predicts the training average everywhere. Date mean: knows only the acquisition date and predicts that day's average. A model is only worth something if it beats these. |
| Ridge | Linear regression with a penalty: one slope per index. The penalty strength (alpha) was chosen on the validation set. |
| CNN cell only | The same CNN, but it sees only the cell's own 10 × 10 pixels, with no neighbours. Its difference from the CNN shows what the neighbourhood adds. |
| Random Forest (RF) | An average of many decision trees (300). It can learn nonlinear relations; outside the training range it stays flat. |
| CNN | A neural network that scans an image patch with small filters. Here a 30 × 30 pixel (900 m) patch with four channels: NDVI, NDBI, albedo and a validity mask; the date is added separately. |
| Block split | Splitting by 2 or 4 km squares so that neighbouring cells land on the same side. Harder and more realistic than a random split. |
| Wilcoxon test | A paired significance test that assumes no normal distribution: it compares two models' errors on the same cells. |
| Bias | The average prediction error, observed minus predicted. A constant shift; what remains after removing it is the "pattern" part of the error. |
| Seed | The seed of a random split: a different seed is a different train/test split. Results are averages over these repeats. |
| Convolution | A small filter (3 × 3) slid over an image to pick up local patterns such as edges and texture. |

## Likely questions and short answers (≈ 2 min)

All are based on notebook outputs; where we say "we do not know", it was not tested.

1. **Why is Random Forest worse in the other city?** Ridge's standardised coefficients differ a lot between cities: for NDBI 1.56 in Ankara and 3.77 in Konya; for NDVI 0.41 and 1.71 (°C per standard deviation). The effect of the same feature is city-specific. It is not just a constant shift either: after removing the bias RF's error still rises more (+0.70 / +0.80 against Ridge's +0.25 / +0.26). A model that fits its own city more tightly losing more abroad is a plausible explanation, but we did not test it directly.
2. **Why block splits, and what is block CV?** Neighbouring cells are similar; with random splits, test cells can sit right next to training cells and the result is optimistic. The same pattern held with two and four kilometre blocks (Ridge, 4 km: Ankara 1.96 → 2.59; Konya 2.02 → 2.20). Block CV is used for tuning only: five folds that keep 4 km blocks together. Against the validation-split choice, RMSE moved by at most 0.03–0.04 °C.
3. **Did you use the other city's data for tuning?** No. Hyperparameters were chosen in the training city only; the other city is used only for testing.
4. **Is there leakage in the CNN?** Neighbouring patches share pixels, so we checked it: on test rows that share no pixel with a training patch (about 44–68% of rows, depending on the split) the gain stayed the same (−0.44 and −0.38 °C). A CNN that sees only the cell's own pixels gains about as much (−0.39 and −0.30).
5. **Why does the CNN fail from Ankara to Konya?** We do not know. The neighbourhood information seems to hurt transfer (the 900 m window is on average 0.25 °C worse into Konya than the cell-only CNN), but we did not test the cause. Going out of range does not look like an explanation either: only 4–5% of Konya rows lie outside Ankara's feature range.
6. **Why only three features?** NDVI, NDBI and albedo are computed from Landsat in the same way in every city, and our question is how far simple, portable inputs transfer. We did not try other features such as elevation or land cover, so we do not know their effect.
7. **Can you separate the date effect from the city effect?** No. Dataset 2 has one summer scene per city, on different dates. The shift fits the date, but we cannot separate it from the city difference.
8. **Do the results depend on one split?** No. Dataset 1 uses 30 different splits and the cross-city loss appears in all 30; block splits and Dataset 2 use 10, the CNN 5.
9. **Why no LightGBM or other models?** We did not try them. RF stands for flexible tree-based models; gradient boosting could be added later. We do not claim the result holds for every flexible model.
10. **Why only two cities?** It is a limitation and the slide says so. Having the same six dates in both cities let us hold the date fixed in Dataset 1. Cities from other climates come first among the next steps.
11. **Why only 5 seeds for the CNN?** That is why we call it preliminary: five seeds and an untuned architecture. The within-city gain (about 0.3–0.45 °C) is consistent, but the transfer result is mixed; more seeds are a next step.
12. **Why RMSE?** It reads directly in degrees. MAE and R² are also computed in the notebook.
13. **Why are the numbers on slides 4, 5 and 8 slightly different?** Slide 4 uses 30 repeats, slide 5 uses 10 and slide 8 uses 5; the averages move a little with the number of repeats (Ridge's gap on the Ankara test is 0.58 and 0.57, for example). The 0.70 / 0.80 and 24 / 43 on slide 6 come from a single split (seed 42). The direction never changes.
14. **Why do you have baselines?** Mean predicts the training average everywhere; date mean knows only the acquisition date. A model that uses the indices is only worth something if it beats them. We report the price of changing city for both baselines as well. Even the baselines lose a little when the city changes, because the two cities differ in temperature level.
15. **How did you tune Ridge and Random Forest?** Ridge: alpha chosen on the validation set from a 50-value logarithmic grid between 0.001 and 10,000, then refit on train plus validation. Random Forest: 300 trees; a grid over depth, leaf size and number of features, then checked with block CV and a wider grid. No tuning ever looked at the other city's data.
16. **Why a Wilcoxon test?** It compares the two models' errors on the same test cells, as pairs, and assumes no normal distribution; the errors are skewed, so it fits better.
17. **What does this mean in practice?** In a new city, do not trust a model without local validation: even a simple model like Ridge should be expected to lose around half a degree, a flexible one more. Scenes taken on the same day make transfer easier. We have not yet tested recalibration with a few labelled cells.
18. **What exactly are the CNN architecture and training?** Input: a 30 × 30 pixel (900 m) patch with four channels: NDVI, NDBI, albedo (standardised with the training city's mean and standard deviation) and a validity mask; invalid pixels are set to 0. Network: 3 × 3 convolution (4→16), 3 × 3 convolution (16→32) with 2 × 2 max pooling, 3 × 3 convolution (32→32), then 3 × 3 average pooling (each region about one cell); the 288 resulting features are joined by the 6-dimensional one-hot acquisition date; a dense layer of 32 units (ReLU, dropout 0.3), one output (standardised LST). 23,953 parameters in total. Training: Adam (learning rate 1e-3, weight decay 1e-4), batch size 64, at most 60 epochs, early stopping with patience 10 on the validation RMSE, then a refit on train plus validation for the best number of epochs; a random rotation or flip per batch. Neither architecture nor training was tuned, which is why it is preliminary. "Cell only" is the same network seeing just the cell's own 10 × 10 pixels (no neighbours); the difference measures what the neighbourhood adds. Ridge and Random Forest see only the average of the cell's 100 pixels.
19. **How was Dataset 1 prepared?** Landsat 8/9 Collection 2 Level-2 scenes, six dates: 2024-06-21, 2024-07-31, 2024-08-16, 2025-06-24, 2025-07-10, 2025-08-11. Quality: pixels flagged as fill, dilated cloud, cirrus, cloud, cloud shadow, snow or water in QA_PIXEL, and pixels with non-zero QA_RADSAT, were dropped. Scaling: reflectance = DN × 0.0000275 − 0.2; LST (°C) = DN × 0.00341802 + 149 − 273.15. Features: NDVI, NDBI (pixels with a denominator close to zero dropped) and broadband albedo with Liang weights; pixels outside [−1, 1] for NDVI and NDBI or [0, 1] for albedo were dropped, not clipped. Grid: in each city a 12 km radius around the centre, 300 m cells in EPSG:32636, 250 random cells from each of four quadrants (seed 42), so 1,000 cells per city, the same cells on every date. A cell's value is the mean of its valid pixels; preprocessing requires at least 80% valid pixels, and the modelling notebook tightens this to 95% (5,912 and 5,901 rows). The sampling balances geography but does not guarantee an urban/rural balance. The preprocessing lives in ksm_landsat_preprocessing.ipynb; example.ipynb only reads the CSVs and applies the 95% filter.
