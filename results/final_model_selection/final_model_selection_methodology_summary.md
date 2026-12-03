# Final Model Selection and Evaluation

## 1. Prediction objective

Prediction of steel rotating-bending fatigue strength at 10^7 cycles, expressed in MPa.

## 2. Dataset and evaluation design

- Total observations: 437.
- Development observations: 350.
- Development composition groups: 124.
- Revised holdout observations: 87.
- Revised holdout composition groups: 31.
- Development-holdout composition-group overlap: zero.
- Retained original holdout: 75 observations, 28 groups.
- Previously EDA-exposed holdout: 12 observations, 3 groups.

## 3. Final model selection

- Preserved configurations: 234.
- Eligible configurations: 102.
- Primary screening survivors: 20.
- Secondary screening survivors: 17.
- Primary pooled MAE tolerance: 1 MPa.
- Secondary group-balanced MAE tolerance: 1 MPa.
- Selected configuration: FC014.
- Selected algorithm: radial-basis-function support vector regression.
- Selected inputs: 21 original composition and heat-treatment variables.
- Selected derived physics-guided descriptors: zero.

The screening tolerances are decision thresholds, not formal statistical equivalence margins.

Final ranking prioritised worst-regime group MAE, fold MAE variability, feature count, RMSE, and deterministic candidate identification.

## 4. Hyperparameter optimisation

- Development-only grouped cross-validation.
- Frozen hyperparameter candidates: 36.
- Grouped validation folds: 3.
- Official tuning fits: 108.
- Selected hyperparameter candidate: 19.
- Kernel: RBF.
- C: 10.0.
- Epsilon: 0.025.
- Gamma: 0.01.

Input and target standardisation were included inside the fitting pipeline.

The epsilon parameter is expressed in standardised target units.

## 5. Final pipeline

- Training observations: 350.
- Training composition groups: 124.
- Support vectors: 278.
- Additional final fitting operations: 1.
- Serialization round-trip verification: PASS.
- Independent RBF reconstruction: PASS.

The fitted pipeline was frozen before the official revised holdout evaluation.

## 6. Official holdout performance

| Evaluation scope | Observations | Groups | MAE (MPa) | RMSE (MPa) | R2 |
|---|---:|---:|---:|---:|---:|
| Complete revised holdout | 87 | 31 | 25.745742 | 41.267425 | 0.950504 |
| Retained original holdout | 75 | 28 | 16.238665 | 20.234632 | 0.948046 |
| Previously EDA-exposed | 12 | 3 | 85.164971 | 98.933061 | 0.034201 |

## 7. Generalisation limitations

The revised holdout is an internal grouped evaluation, not independent external experimental validation.

The complete revised holdout includes 12 previously EDA-exposed observations. These are reported transparently, separately from the retained 75-observation original holdout subset.

The retained original holdout does not contain the three C + D + T holdout composition groups.

Consequently, its lower prediction error must not be interpreted solely as an effect of prior EDA exposure. Treatment-regime composition differs between the evaluation scopes.

The C + D + T treatment regime demonstrates substantially greater prediction error than the dominant TH + T regime.

Small subgroup sample sizes and limited composition-group support restrict strong subgroup conclusions.

Development OOF metrics informed model selection and are not a fully independent estimate of the complete selection procedure.

Final tuning cross-validation results informed hyperparameter selection.

In-sample training diagnostics are not independent test performance.

## 8. Applicability-domain assessment

The applicability reference was constructed using development data only.

Standardised nearest-development distance and feature-range checks were used as empirical applicability diagnostics.

Within-reference classifications do not guarantee prediction accuracy or physical validity.

Range violations and poorly represented treatment regimes require particular caution.

## 9. Bootstrap uncertainty

- Bootstrap resampling unit: composition group.
- Repetitions: 2000.
- Evaluation scopes: complete revised holdout and retained original holdout.

The confidence intervals describe uncertainty conditional on the fixed fitted pipeline.

They are not individual prediction intervals and do not quantify the full uncertainty of model development or selection.

## 10. Explainability and descriptor interpretation

The selected configuration does not contain derived physics-guided descriptors.

The descriptor ablation results remain part of the preserved research evidence.

The selection outcome does not demonstrate that physics-guided descriptors are universally unhelpful for fatigue prediction.

Feature importance and model explanations do not establish causal metallurgical mechanisms.

## 11. Final reproducibility accounting

- Previous official model fits: 35,558.
- Final hyperparameter tuning fits: 108.
- Final pipeline fits: 1.
- Cumulative official model fits: 35,667.
- Previous publication figures: 64.
- New publication figures: 12.
- Cumulative publication figures: 76.
- Permanently exported CSV reports: 84.
- New permanent artifacts: 98.
- Final cumulative protected fingerprints: 2,528.

No holdout-based retuning, model replacement, feature modification, or selective removal of poorly predicted observations was performed during the final evaluation and export stages.
