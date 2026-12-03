# Exhaustive physics-guided feature ablation

## Experiment version

- Ablation: ablation_v1
- Data partition: split_v2
- Feature engineering: fe_v1
- Baseline: baseline_v1
- Hyperparameter optimization: optimization_v1

## Objective

Investigate the individual and combined contributions of
CET, Hollomon-Jaffe Parameter, Martensite Start Temperature
and Total Recorded Alloying Content.

All 16 subsets of the four descriptors were investigated
using the same 21 original composition and processing inputs.

Six regression algorithms were retained.

## Experimental methodology

The original five grouped outer validation folds and three
grouped inner validation folds were preserved.

The nested experiment independently selects hyperparameters
for each feature subset within the corresponding outer
fitting partition.

The controlled experiment applies the hyperparameters
selected for the original 21-input A00 configuration
within each corresponding outer fitting partition.

The A00 and A15 nested endpoint results were reused from
optimization_v1 after independent verification.

## Computational workload

- Model-subset combinations per protocol: 96
- Total nested searches: 480
- Reused nested endpoint searches: 60
- New nested searches: 420
- New nested model fits: 28,140
- New controlled model fits: 375
- New official ablation fits: 28,515
- Cumulative official project model fits: 34,635
- Protected experiment checkpoints: 795

## Evaluation

All reported errors are development-stage grouped
out-of-fold metrics.

MAE remains the primary performance metric, with RMSE
as the secondary metric.

R2, group-balanced MAE, group-balanced RMSE and
treatment-regime diagnostics are also retained.

## Descriptor analysis

The complete descriptor subset lattice supports
individual additions, removals, marginal effects,
pairwise interactions and Shapley-style allocation
of endpoint MAE differences.

These contributions describe changes in predictive
performance, not causal metallurgical effects.

They are not prediction-level SHAP explanations.

## Adaptive feature subset selection

The adaptive procedure selects the feature subset and
hyperparameters using inner-validation evidence only.

The descriptively best fixed subset identified from
outer OOF results is not an unbiased estimate of a
newly selected model's generalization performance.

The final algorithm and feature configuration have
not been selected.

## Data integrity

Development observations: 350
Development composition groups: 124
Final holdout observations excluded: 87

Twelve revised holdout observations were included in
the initial exploratory analysis.

The complete 87-row holdout and retained original
75-row holdout subset must be reported separately
during final evaluation.

## Scientific limitations

- Limited experimental dataset and composition diversity.
- Treatment-regime imbalance.
- Empirical equation applicability limitations.
- Dataset unit discrepancies.
- Mathematically dependent and correlated descriptors.
- Bounded hyperparameter search spaces.
- No independent external experimental validation.
- No causal interpretation of descriptor importance.

## Reproducibility

Frozen source files, experimental checkpoints, result
tables and publication figures are fingerprinted using
SHA-256.

Existing results must not be silently overwritten.

All exported figures have a resolution of 300 DPI.

## Next stage

Model reliability and robustness analysis, followed
by explainable AI, final model selection, holdout
evaluation and prediction application development.
