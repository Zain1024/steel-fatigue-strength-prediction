# Explainable AI Analysis

## Frozen experiment version

- Version: explainability_v1
- Development observations: 350
- Development composition groups: 124
- Original input features: 21
- Physics-guided descriptors: 4
- Algorithms: 6
- Logical model configurations: 24
- Outer folds: 5

## Model reconstruction

- Logical outer-fold tasks: 120
- Unique model reconstruction fits: 113
- Duplicate reconstruction fits avoided: 7
- Reconstructed OOF predictions: 8,400
- Model metric reconciliations: 432

Reconstructed model predictions were reconciled against frozen out-of-fold predictions.

## SHAP analysis

- Method: Model-agnostic permutation SHAP
- SHAP version: 0.54.1
- Training background observations per fold: 32
- SHAP permutation cycles: 8
- OOF explanations: 8,400
- Native attribution records: 163,662
- Complete feature-analysis records: 168,000
- Excluded adaptive feature records: 4,338
- Independent SHAP additivity checks: 8,400

SHAP attribution quantifies model behaviour relative to the selected background distribution. It does not establish physical causation.

Correlated and deterministically derived features must be interpreted with appropriate caution.

## Group-aware permutation importance

- Eligible development observations: 345
- Unsupported development observations: 5
- Eligible composition groups: 122
- Permutation repetitions: 20
- Deterministic donor assignments: 6,900
- Unique permutation evaluations: 44,180
- Logical permutation evaluations: 47,400
- Duplicate permutation evaluations avoided: 3,220

Permutation importance used the frozen group-aware donor and perturbation protocol.

Feature perturbations were evaluated without refitting the reconstructed models.

Unsupported observations were explicitly tracked rather than silently assigned importance values.

## Physics-guided sensitivity analysis

- Original physical inputs: 21
- Training-derived quantiles: 5
- Training quantile references: 1,575
- Physical sensitivity scenarios: 36,750
- Unique fitted-model predictions: 705,705
- Logical sensitivity predictions: 756,000
- Common-supported predictions: 639,030
- Missing reference predictions: 0

Sensitivity responses represent model behaviour under the documented perturbation scenarios.

Domain-supported results should be distinguished from unsupported extrapolation.

Sensitivity responses are not experimental confirmation of metallurgical mechanisms.

## Reproducibility and project integrity

- Previous official model fits: 35,445
- New reconstruction fits: 113
- Cumulative official model fits: 35,558
- Preserved upstream fingerprints: 1,883
- Explainability checkpoints: 339
- New publication figures: 15
- Figure resolution: 300 DPI
- Cumulative publication figures after export: 64
- Final holdout observations excluded: 87
- Final model selected: No
- Final holdout evaluated: No

## Permanent report inventory

| Report | Rows | Columns |
|---|---:|---:|
| xai_analysis_plan.csv | 9 | 3 |
| xai_candidate_factory.csv | 132 | 7 |
| xai_checkpoint_inventory.csv | 339 | 4 |
| xai_figure_inventory.csv | 15 | 8 |
| xai_outer_fold_tasks.csv | 120 | 19 |
| xai_permutation_support.csv | 15 | 7 |
| xai_pfi_block_importance.csv | 42 | 31 |
| xai_pfi_coverage.csv | 5 | 6 |
| xai_pfi_donor_assignments.csv | 6900 | 7 |
| xai_pfi_eligible_shap_importance.csv | 432 | 23 |
| xai_pfi_execution_summary.csv | 113 | 10 |
| xai_pfi_fold_repetitions.csv | 189600 | 32 |
| xai_pfi_fold_summary.csv | 9480 | 32 |
| xai_pfi_global_summary.csv | 474 | 31 |
| xai_pfi_individual_importance.csv | 432 | 33 |
| xai_pfi_logical_execution_plan.csv | 2370 | 7 |
| xai_pfi_perturbation_verification.csv | 2300 | 7 |
| xai_pfi_pooled_repetitions.csv | 37920 | 29 |
| xai_pfi_pooled_summary.csv | 1896 | 31 |
| xai_pfi_regime_summary.csv | 1422 | 31 |
| xai_pfi_shap_pfi_agreement.csv | 24 | 6 |
| xai_pfi_shap_pfi_comparison.csv | 432 | 35 |
| xai_pfi_target_definitions.csv | 23 | 5 |
| xai_pfi_unique_execution_plan.csv | 2209 | 4 |
| xai_pfi_warnings.csv | 0 | 5 |
| xai_reconstructed_oof_predictions.csv | 8400 | 17 |
| xai_reconstruction_algorithm_summary.csv | 6 | 6 |
| xai_reconstruction_execution.csv | 113 | 12 |
| xai_reconstruction_metric_reconciliation.csv | 432 | 10 |
| xai_reconstruction_model_summary.csv | 6 | 4 |
| xai_reconstruction_oof_coverage.csv | 24 | 6 |
| xai_reconstruction_plan.csv | 113 | 10 |
| xai_reconstruction_verification.csv | 113 | 11 |
| xai_reconstruction_warnings.csv | 0 | 6 |
| xai_sensitivity_augmented_inputs.csv | 36750 | 26 |
| xai_sensitivity_baseline_domain.csv | 350 | 8 |
| xai_sensitivity_coverage.csv | 21 | 10 |
| xai_sensitivity_execution_summary.csv | 113 | 12 |
| xai_sensitivity_explanation_method_comparison.csv | 432 | 25 |
| xai_sensitivity_fold_reconciliation.csv | 2160 | 9 |
| xai_sensitivity_fold_summary.csv | 10800 | 30 |
| xai_sensitivity_global_response_contrasts.csv | 432 | 20 |
| xai_sensitivity_global_summary.csv | 2160 | 29 |
| xai_sensitivity_physical_scenarios.csv | 36750 | 22 |
| xai_sensitivity_regime_reconciliation.csv | 2160 | 9 |
| xai_sensitivity_regime_response_contrasts.csv | 1296 | 21 |
| xai_sensitivity_regime_summary.csv | 6480 | 30 |
| xai_sensitivity_scenario_predictions.csv | 756000 | 6 |
| xai_sensitivity_support_summary.csv | 344 | 4 |
| xai_sensitivity_training_quantile_references.csv | 1575 | 12 |
| xai_sensitivity_warnings.csv | 0 | 5 |
| xai_shap_algorithm_summary.csv | 6 | 6 |
| xai_shap_attributions.csv | 163662 | 18 |
| xai_shap_background.csv | 160 | 5 |
| xai_shap_block_contributions.csv | 25200 | 14 |
| xai_shap_configuration_coverage.csv | 24 | 7 |
| xai_shap_cross_model_agreement.csv | 60 | 10 |
| xai_shap_dense_analysis.csv | 168000 | 17 |
| xai_shap_descriptor_importance.csv | 48 | 25 |
| xai_shap_execution.csv | 113 | 13 |
| xai_shap_feature_fold_stability.csv | 480 | 17 |
| xai_shap_feature_inventory.csv | 480 | 5 |
| xai_shap_fold_feature_importance.csv | 2400 | 24 |
| xai_shap_fold_importance_reconciliation.csv | 480 | 7 |
| xai_shap_fold_rank_agreement.csv | 240 | 11 |
| xai_shap_fold_rank_stability_summary.csv | 24 | 10 |
| xai_shap_global_block_importance.csv | 72 | 13 |
| xai_shap_global_feature_importance.csv | 480 | 24 |
| xai_shap_group_feature_importance.csv | 59520 | 10 |
| xai_shap_local_case_attributions.csv | 1398 | 22 |
| xai_shap_local_case_summary.csv | 72 | 24 |
| xai_shap_local_explanations.csv | 8400 | 20 |
| xai_shap_regime_block_importance.csv | 216 | 14 |
| xai_shap_regime_feature_importance.csv | 1440 | 25 |
| xai_shap_regime_importance_reconciliation.csv | 480 | 7 |
| xai_shap_top_five_features.csv | 240 | 9 |
| xai_shap_warnings.csv | 20799 | 5 |

## Interpretation limitations

The experiment characterises predictive model behaviour and stability using development data.

Agreement between explanation methods does not establish causality.

The final model must not be selected solely on the basis of feature importance.

The independent final holdout remains reserved for its designated evaluation stage.
