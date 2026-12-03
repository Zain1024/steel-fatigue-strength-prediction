# Baseline model training — baseline_v1

## Protocol

Frozen split_v2 / fe_v1; 350 development observations, 124 composition groups.
Six untuned algorithms, three feature configurations (9, 21, 25 inputs),
five fixed grouped folds, 90 fits, 6300 out-of-fold (OOF) predictions.

Fit preprocessing and target transforms within fitting folds only.
Primary comparison: pooled OOF MAE (MPa); RMSE breaks ties.
Report pooled metrics separately from unweighted fold means and sample SDs.
Group-balanced metrics give equal weight to composition groups.

Fit metrics are preserved but cannot be reconstructed from OOF predictions alone.
Residual = actual minus predicted; positive prediction bias = overprediction.
No model or feature configuration is eliminated or finally selected here.
No hyperparameter optimization, prediction clipping or additional holdout access.

## Baseline findings

Lowest pooled MAE: Random Forest (25 inputs), 25.010086 MPa.

Lowest pooled RMSE: Ridge Regression (21 inputs), 37.126380 MPa; R2 = 0.959930.

Feature additions: positive MAE improvements indicate lower error.
- Linear Regression / Heat Treatment: 84.050516 MPa (76.0217%); 5/5 folds improved.
- Linear Regression / Physics-Guided Features: -0.020083 MPa (-0.0758%); 2/5 folds improved.
- Ridge Regression / Heat Treatment: 83.936777 MPa (76.0266%); 5/5 folds improved.
- Ridge Regression / Physics-Guided Features: -0.042067 MPa (-0.1589%); 2/5 folds improved.
- Random Forest / Heat Treatment: 25.598984 MPa (50.1980%); 5/5 folds improved.
- Random Forest / Physics-Guided Features: 0.387000 MPa (1.5238%); 3/5 folds improved.
- XGBoost / Heat Treatment: 14.562988 MPa (31.1534%); 5/5 folds improved.
- XGBoost / Physics-Guided Features: 0.727783 MPa (2.2614%); 4/5 folds improved.
- SVR / Heat Treatment: 32.109982 MPa (51.6110%); 5/5 folds improved.
- SVR / Physics-Guided Features: 0.599631 MPa (1.9918%); 4/5 folds improved.
- GPR / Heat Treatment: 6.462450 MPa (8.2624%); 5/5 folds improved.
- GPR / Physics-Guided Features: -2.729818 MPa (-3.8045%); 0/5 folds improved.

## Regime-specific baseline leaders
- TH + T: Random Forest (25 inputs), MAE 19.583918 MPa; 305 observations / 106 groups.
- C + D + T: Random Forest (21 inputs), MAE 61.729583 MPa; 36 observations / 9 groups.
- None of four: Linear Regression (25 inputs), MAE 10.604673 MPa; 9 observations / 9 groups.

## Limitations and next stage

Small and imbalanced regimes: TH + T (305 rows, 106 groups),
C + D + T (36 rows, 9 groups), None of four (9 rows, 9 groups).
None of four refers to the four classified durations, not absence of all heat treatment.

Small-subgroup scores and fold variability are descriptive, not independent significance tests.
Derived features introduce redundancy; linear coefficients require caution.
CET applicability, Ms estimates and HJP working-unit uncertainty remain as
specified in feature_engineering.md. No causal or physical validation is claimed.

The 87-row internal holdout was excluded during this notebook; 12 rows were
previously explored. Report the full 87 and retained original 75 separately later.

Nested grouped tuning and ablation are future stages; freeze selection before final testing.

Execution times are measured for this run and are hardware dependent.
This export preserves the existing run, not a guarantee of bitwise reproducibility
across retraining, library versions or operating systems.
