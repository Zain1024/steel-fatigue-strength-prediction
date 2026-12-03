# Data splitting methodology — split_v2

## Reason for revision
The original GroupShuffleSplit had no carburized steel observations
in its test partition. The original split and EDA are archived in
archive/split_v1.

## Revised holdout
Composition groups use exact equality of the nine recorded elements.
Treatment regimes are classified by positive THt, Ct, Dt and Tt durations.
None of four does not imply absence of all thermal processing.
Three carburized groups moved from training to testing: [0, 7, 8].
Three groups with none of the four classified treatments moved from testing
to training: [9, 15, 18].
Candidates were sorted and sampled without replacement using NumPy
default_rng with seed 42. Fatigue values were not used.
The final partition has 350 training rows (124 groups) and 87 test rows
(31 groups), with no exact composition overlap. All three regimes occur
in both partitions.

## Cross-validation
StratifiedKFold is applied to one row per training composition group,
using treatment regime labels, sorted group IDs, five folds, shuffle=True
and seed 42. Folds are mapped back to experimental rows.
All regimes occur in every fitting and validation subset. Each training
row and group is validated exactly once. Test rows have fold -1.

## Prior EDA exposure
Of the 87 revised test rows, 75 were in the original holdout and 12
were previously included in training EDA. All 12 belong to three
carburized groups. Three original test rows now belong to training.
The revised test set is an internal holdout, not independent external
validation. The retained 75 rows were excluded from original training
EDA, but the full-dataset audit had already summarized the dataset.
Report complete holdout results and the retained subset separately.

## Remaining limitations and evaluation rules
Exact composition grouping does not ensure separation of near-identical
alloys or experimental batches. Minority test regimes have only three
carburized groups and two groups with none of the four treatments.
Report regime-specific MAE and RMSE with sample and group counts;
do not interpret tiny-subgroup R-squared as reliable evidence.
Use the same saved folds for all model configurations, fit data-dependent
preprocessing inside fitting folds, and keep the final holdout out of
model selection. Provenance and regime metadata are not additional inputs.

## Reproducibility
Raw dataset SHA-256: b7438823ff6c03686d894e5d9e40cd4021abb30119599fdeac423e8f8e91fda4
Revised splits.csv SHA-256: 5ed05c4a3b8eef5442a712ae82c6ba3827ece1158eb79d133c27cf281f3537fd
The original archive is retained. Do not regenerate or change partitions
in downstream notebooks. EDA outputs from split_v1 must be regenerated
before feature engineering.
