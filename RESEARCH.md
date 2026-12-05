# Steel fatigue modelling and evaluation

[Project overview](README.md) · [Beginner deployment guide](DEPLOYMENT.md) · [Third-party notices](THIRD_PARTY_NOTICES.md)

The minor project delivers a frozen predictor for rotating-bending fatigue strength, with grouped internal evaluation and a local Streamlit app. The earlier training roadmap defined the input scope, split and candidate models. The later ablation rerun verified the descriptor experiments. Final selection, holdout evaluation, explainability and deployment evidence come from the frozen project documentation.

[Data and split](#2-data-and-split-audit) · [Ablation](#notebook-07-ablation-and-verified-export) · [Final selection](#4-comparative-modelling-and-final-selection) · [Holdout](#6-official-evaluation) · [Explainability](#8-explainability)

## 1. Prediction definition

Given a vector of 21 recorded inputs, estimate the measured rotating-bending fatigue strength at 10⁷ loading cycles in MPa. This is supervised regression. There is no fatigue-life curve, inverse alloy optimization, or safety-certification output. The dataset is experimental, with 437 observations and 155 distinct exact-composition groups; the measured response spans 225–1,190 MPa.

The nine composition variables and twelve processing variables are documented in [the data dictionary](documentation/data_dictionary.md). The project uses recorded numerical units rather than attempting uncertain conversions. The interpretation of chemical composition as wt.%, duration as minutes and cooling rate as °C/min must be understood as working conventions. The associated research documents temperature in °C. Some other published descriptions differ.

The project does not add measurements of microstructure, inclusion content, reduction ratio or other unrecorded properties. Exact-composition groups are not necessarily known steel grades or experimental batches.

## 2. Data and split audit

![437 observations across 155 composition groups, partitioned into 350 development rows and 87 revised holdout rows.](docs/assets/dataset-split.png)

| Dataset scope | Observations | Exact-composition groups |
| --- | ---: | ---: |
| Full raw dataset | 437 | 155 |
| Development | 350 | 124 |
| Revised internal holdout | 87 | 31 |
| Retained original holdout subset | 75 | 28 |
| Previously training-EDA-exposed holdout subset | 12 | 3 |

The two subsets partition the 87-row revised holdout. Exact composition has zero overlap between the development and revised holdout partitions. The original grouped split omitted carburized observations from the test partition; three carburized groups were moved to the holdout and three groups with none of the four duration-based treatments were moved to development. Treatment labels, not fatigue values, guided the change (seed 42). The 12 moved observations had already been exposed during training EDA. The full dataset had also been summarized in the earlier audit.

Five development folds use stratified splitting on unique composition groups, then map fold membership back to rows. All three represented treatment regimes occur in each training and validation subset. Fold-specific learned preprocessing is fitted only on the fitting subset.

Evidence: [split methodology](documentation/split_methodology.md), [saved split assignments](data/splits.csv), [data audit](results/data_audit/), [data splitting evidence](results/data_splitting/), [archived split_v1](archive/split_v1/).

## 3. Feature investigation

The initial three feature configurations contain 9, 21 and 25 inputs, respectively. Four physics-guided descriptors were computed for the largest configuration. The expressions below use the recorded inputs and adopted unit conventions; they are empirical descriptors, not physical fatigue-strength equations.

| Descriptor | Expression and assumptions |
| --- | --- |
| Carbon equivalent CET | C + (Mn + Mo)/10 + (Cr + Cu)/20 + Ni/40; welding-derived applicability is limited |
| Hollomon–Jaffe tempering parameter | (TT + 273.15) × (20 + log₁₀(Tt/60)); active treatment only, Tt in working minutes, converted to hours; inactive treatment encoded zero |
| Estimated martensite start | 539 − 423C − 30.4Mn − 17.7Ni − 12.1Cr − 7.5Mo; estimated °C, not measured transformation |
| Total recorded alloying content | C + Si + Mn + P + S + Ni + Cr + Cu + Mo; omits unrecorded elements |

### Notebook 07 ablation and verified export

The ablation added every subset of CET, HJP, estimated martensite-start temperature and total recorded alloying content to the 21-input baseline. That gives **16 subsets**, including the empty set (A00), and **96 regressor–subset combinations per protocol**.

| Protocol | What it tested |
| --- | --- |
| Nested subset-specific tuning | Retuned each subset with three grouped inner folds inside each of the five grouped outer folds. Pooled predictions from the outer folds give development OOF scores. |
| Fixed A00 hyperparameters | Reused hyperparameters from the matching 21-input baseline so each descriptor subset was evaluated under a common model setting. |

The two protocols cover 192 model–subset combinations in total (2 × 6 × 16). Each combination produces one out-of-fold prediction for each of the 350 development rows, giving 67,200 prediction records. Repeated predictions for the same experimental row allow paired comparisons on the same folds.

The corrected Cell 10 rerun checked and exported **57/57 artifacts**, including **46 CSV reports**, **9 figures**, one methodology document and one frozen configuration. Notebook 07 recorded **28,515 new fits** (28,140 nested, 375 controlled), **795 checkpoints** and **34,635 cumulative official fits** through ablation. The revised holdout stayed outside these fits and comparisons. Cell 10 verified existing experiment artifacts and performed zero new fits.

![Under nested subset-specific hyperparameter tuning, fixed-subset development OOF MAE was 23.7678 MPa for SVR plus Hollomon–Jaffe versus 23.7897 MPa for the 21-input SVR.](docs/assets/feature-ablation.png)

Under nested subset-specific hyperparameter tuning, the lowest fixed-subset MAE came from **SVR + HJP** (MAE **23.7678 MPa**, R² **0.9628**). The 21-input SVR returned MAE **23.7897 MPa**, RMSE **35.5618 MPa** and R² **0.9632**. The 0.0219 MPa MAE difference is descriptive. Final selection used the criteria in Section 4 and chose the 21-input model. The descriptors are functions of existing inputs. Their value depends on the model, dataset and evaluation protocol.

#### Why the adaptive random forest has a different score

| Development question | How the inputs were chosen | Pooled out-of-fold MAE |
| --- | --- | ---: |
| Which fixed subset had the lowest MAE under nested subset-specific hyperparameter tuning? | SVR used the 21 recorded inputs plus HJP in every outer fold. | 23.7678 MPa |
| How did a procedure that could change subsets perform? | Random forest chose its subset and tuning candidate separately within each outer training fold. | 23.5365 MPa |
| How did the configuration eventually selected for deployment perform? | SVR used the same 21 recorded inputs in every fold. | 23.7897 MPa |

The adaptive procedure ranked subsets using inner-validation MAE, then RMSE, feature count and subset identifier. Its score applies to the selection procedure. It supplies no single feature list to put into the app. Notebook 07 closed with the final configuration still open. Notebook 10 later selected FC014 using the criteria below.

[Feature equations and assumptions](documentation/feature_engineering.md) · [Ablation methodology](documentation/ablation_analysis.md) · [Saved ablation evidence](results/ablation_analysis/) · [Notebook 07](notebooks/07_Ablation_Analysis.ipynb)

## 4. Comparative modelling and final selection

Linear regression, ridge regression, random forest, XGBoost, support vector regression and Gaussian process regression were compared. Baseline and optimization phases used the preserved development partitions. Later reliability and explainability analyses examined selected candidate configurations.

The final selection registry contains 234 preserved candidates and 102 eligible configurations (17 per algorithm). Representatives below are selected by lowest pooled development out-of-fold MAE **for each algorithm**. They do not necessarily have the same feature count, and they are not independent test scores.

| Algorithm | Candidate | Inputs | MAE (MPa) | RMSE (MPa) | R² |
| --- | --- | ---: | ---: | ---: | ---: |
| SVR | FC076 | 22 | 23.77 | 35.77 | 0.9628 |
| GPR | FC090 | 22 | 24.21 | 37.25 | 0.9597 |
| Random forest | FC056 | 23 | 24.23 | 38.30 | 0.9573 |
| Linear regression | FC024 | 23 | 26.51 | 37.56 | 0.9590 |
| Ridge regression | FC045 | 24 | 26.53 | 36.73 | 0.9597 |
| XGBoost | FC072 | 24 | 28.44 | 57.94 | 0.9024 |

![Of 234 preserved configurations, 102 were eligible, 20 passed the pooled MAE screen and 17 passed the group-balanced screen.](docs/assets/selection-screens.png)

The two error screens narrowed the field before the remaining candidates were compared across treatment regimes.

The final primary MAE screen retained 20 candidates; the secondary group-balanced MAE screen retained 17. Each screen used a 1 MPa tolerance as a decision rule, not a statistical-equivalence margin. Final decision priorities were worst-regime group MAE, fold-MAE variation, feature count, RMSE and deterministic candidate identification. FC014 (optimized SVR with 21 original inputs) was selected, with development OOF MAE 23.7897 MPa, RMSE 35.5618 MPa and R² 0.9632359.

Evidence: [algorithm representatives](results/final_model_selection/performance_algorithm_mae_representatives.csv), [candidate registry](results/final_model_selection/design_candidate_registry.csv), [eligible candidates](results/final_model_selection/design_eligible_candidates.csv), [selection decision](results/final_model_selection/final_selection_decision.json).

## 5. Final tuning and fitted pipeline

After configuration selection, 36 frozen hyperparameter candidates were evaluated in three grouped development folds (108 fits). The selected candidate was number 19. In this specific tuning exercise the selected SVR improved validation MAE from 30.47 to 25.44 MPa against its baseline. These are tuning validation metrics, distinct from the five-fold development comparison and final holdout.

The deployed fitted pipeline contains:

1. StandardScaler for the 21 features, using development-fitted statistics.
2. TransformedTargetRegressor, standardizing the target around the fitted SVR.
3. RBF-SVR with C = 10.0, gamma = 0.01, epsilon = 0.025, tolerance = 0.001, cache size = 200 MB, max_iter = −1.
4. Inverse target standardization to return an MPa prediction.

The RBF kernel is exp(−gamma × squared standardized-input distance). Epsilon is expressed in standardized target units, not MPa. The final fit uses all 350 development observations and yields 278 support vectors. Serialization round-trip and independent RBF reconstruction passed. The pipeline was frozen before evaluating the official revised holdout.

Evidence: [tuning comparison](results/final_model_selection/tuning_baseline_comparison.csv), [final hyperparameter decision](results/final_model_selection/final_hyperparameter_decision.json), [fitted pipeline manifest](results/final_model_selection/final_pipeline_manifest.json), [original model](models/final_svr_pipeline.joblib).

## 6. Official evaluation

MAE is the mean absolute residual in MPa. RMSE is the square root of the mean squared residual in MPa. R² compares residual squared error to variation around the experimental mean; it is not classification accuracy and may be negative. Group-balanced MAE averages within-group MAEs equally across composition groups rather than weighting each observation equally.

| Scope | Rows | Groups | MAE (MPa) | RMSE (MPa) | R² | Group MAE (MPa) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Complete revised holdout | 87 | 31 | 25.75 | 41.27 | 0.9505 | 22.95 |
| Retained original holdout | 75 | 28 | 16.24 | 20.23 | 0.9480 | 16.28 |
| Previously EDA-exposed | 12 | 3 | 85.16 | 98.93 | 0.0342 | 85.16 |

The C + D + T holdout is the previously training-EDA-exposed subset. It includes 12 rows across three composition groups. Exact-composition separation is the grouping guarantee. Validation on named grades, new heats or a separate experimental dataset remains open. Both the provenance and treatment-regime composition differ between the two scopes, so the substantially different errors cannot be attributed solely to EDA exposure. Tiny subgroup R² values are not strong evidence.

Detailed diagnostics: [published summary](results/final_model_selection/final_model_selection_methodology_summary.md), [official metrics](results/final_model_selection/holdout_primary_performance.csv), [row-level frozen predictions](results/final_model_selection/holdout_holdout_predictions.csv), [regime metrics](results/final_model_selection/holdout_regime_performance.csv), [composition-group metrics](results/final_model_selection/holdout_composition_group_performance.csv), [residual figure](results/final_model_selection/final_07_holdout_residuals.png), [bootstrap intervals](results/final_model_selection/holdout_bootstrap_summary.csv).

The 2,000-repetition group bootstrap assesses evaluation uncertainty conditional on the already-fitted pipeline, not the uncertainty of training a new model or a calibrated individual prediction interval. The complete revised holdout MAE interval at 95% confidence is 16.11–37.37 MPa.

## 7. Reliability and applicability

The frozen predictor compares a validated input against development-reference feature ranges and standardized nearest-development distance. The distance threshold is approximately 2.3992. The checks are empirical, not physical feasibility constraints. Treatment regimes are determined from positive durations of through hardening, carburization, diffusion and tempering. Of 16 possible activation patterns, three are represented in development.

| Domain in complete revised holdout | Rows | Groups | MAE (MPa) |
| --- | ---: | ---: | ---: |
| Within reference | 65 | 24 | 17.46 |
| Distance flagged only | 5 | 2 | 20.16 |
| Range flagged only | 17 | 5 | 59.07 |
| Both flagged | 0 | 0 | — |

Even within-reference observations can have substantial error. Small domain and treatment subgroups do not establish reliable performance in every region. Predictions may be generated with explicit warnings or rejected entirely for invalid inputs; warnings are not calibrated confidence levels.

Evidence: [final domain evaluation](results/final_model_selection/holdout_domain_performance.csv), [deployment distance calibration](results/deployment/applicability_group_excluded_calibration.csv), [deployment domain example assessments](results/deployment/applicability_deployment_example_assessments.csv).

## 8. Explainability

Notebook 9 is a development-only investigation over 24 logical configurations and five outer folds. It reconstructed 113 unique models (120 logical fold tasks), generated 8,400 out-of-fold explanations, and verified attribution additivity. Model-agnostic permutation SHAP used 32 training background rows per fold and eight permutation cycles. Group-aware permutation feature importance used 20 repetitions, with 345 eligible rows and five unsupported rows explicitly tracked. Sensitivity analysis constructed 36,750 physical-input scenarios, with domain-support diagnostics.

These investigations explain the candidate models used in Notebook 09. The ablation's Shapley-style descriptor allocations summarize changes in endpoint MAE across feature subsets. Notebook 09 permutation SHAP attributes individual predictions relative to its background. Feature correlations, reference choice and deterministic feature transformations affect these explanations. Sensitivity curves describe the fitted model's response to input perturbations.

The deployed local explanation is a separate deterministic permutation-based Shapley approximation for FC014. It uses three equally weighted development references and 32 feature permutations (96 replacement paths). For the TH + T reference case:

- Baseline: 595.5394 MPa
- Sum of 21 contributions: −75.7892 MPa
- Reconstructed prediction: 519.7502 MPa

![Subtracting 75.79 MPa in net contributions from the 595.54 MPa baseline yields 519.75 MPa for the TH + T development reference case.](docs/assets/explanation-reconstruction.png)

Local contributions are available for accepted, within-reference inputs with represented treatment combinations.

Evidence: [XAI methodology](results/explainability_analysis/explainability_methodology_summary.md), [research global SHAP figure](results/explainability_analysis/xai_01_global_shap_importance.png), [research feature permutation figure](results/explainability_analysis/xai_10_permutation_feature_importance.png), [research sensitivity curves](results/explainability_analysis/xai_14_sensitivity_response_curves.png), [final-model local contributions](results/deployment/explainability_local_feature_contributions.csv), [local additivity checks](results/deployment/explainability_local_explanation_summary.csv).

## 9. Deployment and reproducibility evidence

The original eleven numbered notebooks, checkpoints, versioned configurations, CSV reports, plots and archive record the development workflow. Notebook 10 reports 35,667 cumulative official model fits and 76 cumulative publication figures at its final evaluation stage. These include intermediate research fits and figures, not additional holdout evaluations.

The deployment application uses the frozen model, runtime metadata and strict version verification. The recorded comprehensive validation includes 589/589 tests across input types, feature requirements, numerical boundaries, treatment patterns, applicability boundaries, prediction and explanation behaviour, serialization and state isolation. The 1,400 prediction consistency comparisons cover four evaluations of the 350-row development predictions, including independent RBF reconstruction; they are reproducibility comparisons rather than test accuracy measurements. The project has 2,568 protected artifacts in its final readiness snapshot.

| Artifact | Role |
| --- | --- |
| [data/deployment_final_config.json](data/deployment_final_config.json) | Final deployment readiness configuration |
| [data/deployment_runtime_v1.json](data/deployment_runtime_v1.json) | Runtime schema, examples and applicability metadata |
| [data/final_model_selection_config.json](data/final_model_selection_config.json) | Frozen selection and final evaluation state |
| [deployment/requirements-runtime.txt](deployment/requirements-runtime.txt) | Exact frozen prediction-runtime packages |
| [deployment/smoke_test.py](deployment/smoke_test.py) | Independent deployment smoke test |
| [results/deployment/](results/deployment/) | Validation and consistency evidence |
| [src/fatigue_predictor.py](src/fatigue_predictor.py) | Reusable standalone inference module |
| [app.py](app.py) | Streamlit application |

The original project is preserved at commit `c5d0f105871224cf63d5ad99cf0b0922084e7aab`. The [deployment guide](DEPLOYMENT.md) lists the exact runtime, hashes, beginner setup, troubleshooting and optional hosting paths. It is not necessary to rerun any training notebook to use the application. The runtime requirements are not a complete specification of the many notebook research dependencies; recreating those experiments requires consulting the notebook-specific imports, checkpoints and recorded environment metadata.

## 10. Scientific next steps

Future validation can focus on independent experiments, stronger treatment-regime coverage, original-unit verification, grouping of near-identical compositions and calibrated individual prediction intervals. The earlier roadmap reserves inverse design for a possible major-project extension. This minor project delivers forward prediction.

For engineering decisions, consult applicable fatigue-test standards and validated experimental data. This project is a research prototype, not an engineering design allowable, a guarantee of physical feasibility, or a safety certification.

## Sources and reuse

Use the [third-party notices](THIRD_PARTY_NOTICES.md) for original dataset attribution, research references and redistribution considerations. Cite the exact project commit and the original data-generating research. No new license or rights grant is made in this guide.
