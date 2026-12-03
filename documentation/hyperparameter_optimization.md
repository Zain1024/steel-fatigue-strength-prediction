# Nested hyperparameter optimization — optimization_v1

## Protocol

Frozen baseline_v1, fe_v1 and split_v2.
Development: 350 observations, 124 composition groups.
Six algorithms, three feature configurations (9, 21, 25 inputs).
Five frozen outer folds; three stratified composition-group inner folds
within each outer fitting set.
Inner seeds: 43–47. Candidate sets fixed across outer folds and configurations.
132 candidate settings across algorithms, 1980 candidate evaluations,
5940 inner fits, 90 outer refits.

Select by pooled inner MAE, then pooled inner RMSE, then candidate ID.
Candidate 0 is the original baseline setting.
Linear Regression is a fixed reference.
Fit all learned preprocessing within fitting partitions.
No prediction clipping.
GPR kernel optimizer disabled; explicit fixed kernel candidates compared
by inner validation.

Primary comparison: pooled outer OOF MAE (MPa); RMSE breaks ties.
Group MAE weights each composition group equally.
Group RMSE is the square root of the mean group MSE.
No final model or hyperparameter setting selected.
No additional holdout targets used.

## Results

Lowest optimized pooled OOF MAE:
SVR (21 inputs),
23.789666 MPa.

Lowest optimized pooled OOF RMSE:
SVR (21 inputs),
35.561798 MPa.

Baseline reproduction checks passed:
21.

Captured model warnings:
0.

Measured optimization execution time:
527.923365 seconds.

These are development comparisons, not final holdout results.

## Baseline versus optimized MAE

Positive improvement means lower MAE.
- Linear Regression (9 inputs): 110.561248 to 110.561248 MPa; improvement 0.0000%; 0/5 folds improved.
- Linear Regression (21 inputs): 26.510732 to 26.510732 MPa; improvement 0.0000%; 0/5 folds improved.
- Linear Regression (25 inputs): 26.530815 to 26.530815 MPa; improvement 0.0000%; 0/5 folds improved.
- Ridge Regression (9 inputs): 110.404439 to 104.951134 MPa; improvement 4.9394%; 4/5 folds improved.
- Ridge Regression (21 inputs): 26.467662 to 26.658465 MPa; improvement -0.7209%; 1/5 folds improved.
- Ridge Regression (25 inputs): 26.509729 to 26.641703 MPa; improvement -0.4978%; 1/5 folds improved.
- Random Forest (9 inputs): 50.996069 to 48.273678 MPa; improvement 5.3384%; 4/5 folds improved.
- Random Forest (21 inputs): 25.397086 to 25.543293 MPa; improvement -0.5757%; 3/5 folds improved.
- Random Forest (25 inputs): 25.010086 to 24.902541 MPa; improvement 0.4300%; 2/5 folds improved.
- XGBoost (9 inputs): 46.746054 to 46.937080 MPa; improvement -0.4086%; 2/5 folds improved.
- XGBoost (21 inputs): 32.183066 to 30.015020 MPa; improvement 6.7366%; 2/5 folds improved.
- XGBoost (25 inputs): 31.455284 to 29.181933 MPa; improvement 7.2272%; 3/5 folds improved.
- SVR (9 inputs): 62.215368 to 64.165833 MPa; improvement -3.1350%; 2/5 folds improved.
- SVR (21 inputs): 30.105385 to 23.789666 MPa; improvement 20.9787%; 4/5 folds improved.
- SVR (25 inputs): 29.505755 to 25.512247 MPa; improvement 13.5347%; 4/5 folds improved.
- GPR (9 inputs): 78.215210 to 61.061515 MPa; improvement 21.9314%; 5/5 folds improved.
- GPR (21 inputs): 71.752759 to 24.329645 MPa; improvement 66.0924%; 5/5 folds improved.
- GPR (25 inputs): 74.482577 to 25.042710 MPa; improvement 66.3778%; 5/5 folds improved.

## Feature effects after optimization
- Linear Regression / Heat Treatment: 110.561248 to 26.510732 MPa; improvement 76.0217%.
- Linear Regression / Physics-Guided Features: 26.510732 to 26.530815 MPa; improvement -0.0758%.
- Ridge Regression / Heat Treatment: 104.951134 to 26.658465 MPa; improvement 74.5992%.
- Ridge Regression / Physics-Guided Features: 26.658465 to 26.641703 MPa; improvement 0.0629%.
- Random Forest / Heat Treatment: 48.273678 to 25.543293 MPa; improvement 47.0865%.
- Random Forest / Physics-Guided Features: 25.543293 to 24.902541 MPa; improvement 2.5085%.
- XGBoost / Heat Treatment: 46.937080 to 30.015020 MPa; improvement 36.0526%.
- XGBoost / Physics-Guided Features: 30.015020 to 29.181933 MPa; improvement 2.7756%.
- SVR / Heat Treatment: 64.165833 to 23.789666 MPa; improvement 62.9247%.
- SVR / Physics-Guided Features: 23.789666 to 25.512247 MPa; improvement -7.2409%.
- GPR / Heat Treatment: 61.061515 to 24.329645 MPa; improvement 60.1555%.
- GPR / Physics-Guided Features: 24.329645 to 25.042710 MPa; improvement -2.9308%.

## Regime-specific optimized leaders (by MAE)
- TH + T: Random Forest (25 inputs), MAE 18.934636 MPa; 305 observations / 106 composition groups.
- C + D + T: Random Forest (21 inputs), MAE 64.163143 MPa; 36 observations / 9 composition groups.
- None of four: Linear Regression (25 inputs), MAE 10.604673 MPa; 9 observations / 9 composition groups.

## Limitations and next stage

The bounded candidate sets do not establish globally optimal hyperparameters.

Prior development-set exploration and model comparisons remain a source
of selection optimism.

The nested outer scores estimate the predefined tuning procedures;
they are not an independent final test.

Feature configurations are tuned separately, so feature comparisons
do not isolate individual descriptors.

The five outer fitting partitions overlap; fold variability and modal
candidate frequencies are descriptive.

A modal candidate is not automatically the final setting.
Inner gains are not guarantees of outer gains.

Small subgroups (36 and 9 rows, nine composition groups each)
limit regime-specific conclusions.

None of four refers to the four classified treatment durations,
not absence of all heat treatment.

CET, HJP and Ms assumptions and descriptor redundancy remain
as documented in feature_engineering.md.

The 87-row internal holdout was excluded from this notebook;
12 rows were previously explored.

Later report the full 87 and retained original 75 separately,
after model selection is frozen.

Individual-feature ablation and reliability analysis remain future stages.

Final full-development tuning and fitted-model serialization
are deliberately excluded here.

Inner error sums allow score reconstruction, but individual inner predictions
and outer fitting predictions are not retained; their errors cannot be
independently reconstructed from the exported outer OOF data.

Timing is hardware dependent; exact numerical and image reproduction
across platforms is not guaranteed.

CSV blank fields denote missing/not-applicable values;
literal JSON values are preserved.
