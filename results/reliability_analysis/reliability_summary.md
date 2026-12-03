# Model Reliability Analysis

## Experiment identity

- Reliability version: reliability_v1
- Split version: split_v2
- Feature version: fe_v1
- Baseline version: baseline_v1
- Optimization version: optimization_v1
- Ablation version: ablation_v1
- Target: rotating-bending fatigue strength in MPa
- Development observations: 350
- Development composition groups: 124
- Final holdout observations excluded: 87
- Algorithms: six
- Original features: 21
- Physics-guided derived features: four

## Reliability experiment scope

Residual distributions, prediction bias, extreme errors,
outer-fold stability, treatment-regime reliability,
feature-selection stability, composition-group bootstrap,
applicability-domain assessment and learning curves
were examined.

A total of 81,900 previously generated OOF prediction
records across 234 source-model-configuration combinations
were examined.

These records include reused predictions and must not be
interpreted as independent experimental observations.

## Adaptive subset procedure results

The following results describe the fold-adaptive
physics-subset selection procedure on development data.
They do not represent a final deployed model selection.

All error quantities and interval limits are in MPa.

| Model | MAE | RMSE | R2 | Group MAE | Mean residual | MAE CI lower | MAE CI upper |
|---|---:|---:|---:|---:|---:|---:|---:|
| Random Forest | 23.5365 | 36.1492 | 0.9620 | 24.4653 | 1.3530 | 19.1708 | 28.2155 |
| GPR | 24.9294 | 38.0801 | 0.9578 | 24.7912 | 1.4307 | 20.5167 | 29.4880 |
| SVR | 25.4534 | 38.4909 | 0.9569 | 25.1600 | 1.3391 | 20.8966 | 30.3245 |
| Linear Regression | 26.5308 | 37.6217 | 0.9589 | 25.7292 | -0.5008 | 22.7265 | 30.7417 |
| Ridge Regression | 26.6377 | 37.3519 | 0.9594 | 25.9470 | -0.7602 | 22.7889 | 30.7990 |
| XGBoost | 29.4621 | 57.6303 | 0.9034 | 35.6512 | 1.2011 | 23.6026 | 36.4577 |

Residual is defined as actual minus predicted.

A negative residual indicates overprediction of
experimental fatigue strength.

## Treatment-regime interpretation

The development dataset contains:

- TH + T: 305 observations, 106 composition groups.
- C + D + T: 36 observations, nine composition groups.
- None of four: nine observations, nine composition groups.

The two smaller regimes have limited composition-group
support, so their results require cautious interpretation.

## Bootstrap error uncertainty

- Resampling unit: complete composition group.
- Repetitions per scope: 2,000.
- Confidence level: 95%.
- Bootstrap scopes: four.
- Interval records: 5,616.
- Paired model comparisons: 321.
- Paired metric comparison records: 1,284.

The intervals describe uncertainty conditional on fixed
development OOF predictions. They do not account for
all variability associated with retraining, model
selection or future experimental datasets.

They are not individual predictive intervals.

The paired comparisons are descriptive and are not
multiplicity-adjusted hypothesis tests.

## Applicability domain

Applicability-domain indicators were calculated using
the common 21 original input features.

Standardization, feature ranges and reference-distance
thresholds were determined separately from the fitting
portion of each outer fold.

Reference training distances excluded same-composition-group
neighbors.

The distance threshold was the 95th percentile of
cross-group outer-training nearest-neighbor distances.

- Distance flags: 14.
- Feature-range flags: 21.
- Unique observations with either flag: 32.

| Domain category | Observations | Composition groups | Observation share |
|---|---:|---:|---:|
| Within reference | 318 | 111 | 90.86% |
| Distance flagged only | 11 | 4 | 3.14% |
| Range flagged only | 18 | 8 | 5.14% |
| Both flagged | 3 | 2 | 0.86% |

These indicators provide descriptive warnings rather
than guaranteed boundaries of prediction reliability.

## Learning curves

Learning curves used complete composition-group subsets,
treatment-regime stratification, fixed baseline model
settings and frozen outer-validation folds.

The three original feature configurations and six
algorithms were retained.

- Target group fractions: 25%, 50%, 75% and 100%.
- Repetitions at partial sizes: three.
- Number of unique training subsets: 50.
- New model fits: 810.
- Reused full-size baseline evaluations: 90.
- Total learning evaluations: 900.
- New validation predictions: 56,700.
- Total validation prediction records: 63,000.

The 100% baseline endpoint is shared across comparisons.
Repetition standard deviations are undefined at that
single reused endpoint.

These learning curves characterize fixed baseline
configurations, not independently retuned models at
each training size.

### Learning-curve improvement from 25% to 100%

Positive MAE improvement represents a reduction in error.

| Model | Feature configuration | MAE improvement (MPa) | Group MAE improvement (MPa) | R2 improvement |
|---|---|---:|---:|---:|
| Linear Regression | Composition Only | 45.5637 | 41.8997 | 0.9498 |
| Linear Regression | Composition and Heat Treatment | 24.5907 | 22.1502 | 0.3474 |
| Linear Regression | Physics-Guided Augmented | 28.7961 | 25.1460 | 0.3827 |
| Ridge Regression | Composition Only | 40.8448 | 37.7231 | 0.8441 |
| Ridge Regression | Composition and Heat Treatment | 7.6689 | 7.6846 | 0.0515 |
| Ridge Regression | Physics-Guided Augmented | 8.6623 | 8.5300 | 0.0610 |
| Random Forest | Composition Only | 16.3785 | 21.3209 | 0.1801 |
| Random Forest | Composition and Heat Treatment | 11.6044 | 14.8941 | 0.0609 |
| Random Forest | Physics-Guided Augmented | 13.3675 | 17.0093 | 0.0606 |
| XGBoost | Composition Only | 33.5428 | 33.8800 | 0.4841 |
| XGBoost | Composition and Heat Treatment | 22.1444 | 24.7837 | 0.2399 |
| XGBoost | Physics-Guided Augmented | 21.2300 | 24.1723 | 0.2208 |
| SVR | Composition Only | 29.4309 | 31.3645 | 0.3262 |
| SVR | Composition and Heat Treatment | 21.5127 | 24.0187 | 0.1264 |
| SVR | Physics-Guided Augmented | 19.3591 | 21.4165 | 0.1175 |
| GPR | Composition Only | 23.4485 | 24.9939 | 0.2840 |
| GPR | Composition and Heat Treatment | 29.3677 | 31.0218 | 0.2962 |
| GPR | Physics-Guided Augmented | 29.3725 | 31.4218 | 0.2858 |

## Computational integrity

- Previous official project model fits: 34,635.
- New official reliability model fits: 810.
- Cumulative official model fits: 35,445.
- New learning-fit warning records: zero.
- Protected learning checkpoints: 810.
- Preserved upstream fingerprints: 995.
- New reliability publication figures: 12.
- Cumulative publication figures: 49.
- Publication resolution: 300 DPI.
- CSV reports: 64.
- Permanent reliability exports: 78.

## Final experimental status

All planned reliability analyses have been completed.

The final algorithm and feature configuration have not
been selected.

The final holdout dataset has not been evaluated.

Explainability and final development-stage model
selection must precede final holdout evaluation.

## Reproducibility

Reliability design SHA256:

4f7b52558213a7ac4ad8f96e975e8b967f214e080ec1cec937b7e8d96cf0ab75

Learning runtime SHA256:

046b23e24ac29977062be4af7693727a72141ffb9ca95c9e65935b9d73f91e80

Learning checkpoint protocol SHA256:

c1f63fb7f8461963d64f1928b947d7dc808d3892856453973ef3d13fbf74d19e
