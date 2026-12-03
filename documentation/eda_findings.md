# Exploratory Data Analysis — Steel Fatigue Strength (split_v2)

## 1. Analysis Scope

- Training observations: 350; excluded test observations: 87
- Unique training compositions: 124; input features: 21; CV folds: 5
- Raw dataset SHA-256: b7438823ff6c03686d894e5d9e40cd4021abb30119599fdeac423e8f8e91fda4
- Frozen partition SHA-256: 5ed05c4a3b8eef5442a712ae82c6ba3827ece1158eb79d133c27cf281f3537fd

Modeling-oriented EDA uses only split_v2 training targets. Previous EDA is archived in archive/split_v1.

## 2. Data Quality

- Missing values: 0; constant inputs: 0
- Low-cardinality features: THT, THt, THQCr, CT, QmT, Tt, TCr
- No observations or inputs removed. Zero treatment durations are not missing values.

## 3. Fatigue Strength Distribution

- Mean: 543.5657 MPa; median: 499.0000 MPa; standard deviation: 185.7347 MPa
- Range: 225.00–1190.00 MPa
- Skewness: 1.6058; excess kurtosis: 2.2930
- Upper IQR boundary: 776.62 MPa; fatigue flags: 43

## 4. Chemical Composition

- Observation-level records: 350; unique compositions: 124
Distributions were compared at both levels. Elemental ranges alone do not establish metallurgical feasibility.

## 5. Heat-Treatment Applicability

| Treatment | Applicable | Non-Applicable |
|---|---:|---:|
| Through Hardening | 305 | 45 |
| Carburization | 36 | 314 |
| Diffusion | 36 | 314 |
| Tempering | 341 | 9 |

Positive recorded duration indicates applicability; inactive treatments and placeholder temperatures were investigated separately.

## 6. Correlation Analysis

- Strongest absolute Pearson association: Tt (0.8529)
- Strongest absolute Spearman association: Cr (0.6576)
- Features constant when applicable: THt, CT
Pooled and applicable-only correlations are reported separately. Correlation does not establish causation or model importance.

## 7. Multicollinearity

- Strong input correlation pairs: 21
- Composition-only rank: 9; full input rank: 19; deficiency: 2
- Infinite VIF features: THt, CT, Tt, TCr
Multicollinearity limits coefficient identifiability and individual attribution. No inputs were removed.

## 8. Statistical Outlier Investigation

- Statistical analyses: 32; not evaluated by IQR: 12
- Unique flagged observations: 224 (64.00%); fatigue flags: 43
Statistical flags are not confirmed experimental errors. No observations were removed, clipped, or modified.

## 9. Heat-Treatment Regimes

| Regime | Observations | Composition Groups | Mean Fatigue (MPa) | Above Upper IQR Boundary |
|---|---:|---:|---:|---:|
| TH + T | 305 | 106 | 497.70 | 6 |
| C + D + T | 36 | 9 | 1007.11 | 36 |
| None of four | 9 | 9 | 243.56 | 0 |

All regimes represented in every validation fold: True.
Differences across regimes do not establish independent causal effects.

## 10. Scientific Limitations

- Composition and cooling-rate units remain documented working interpretations.
- Exact composition grouping may not separate near-identical alloys or experimental batches.
- Minority regimes have limited independent composition groups.
- Treatment inputs are interdependent; observed ranges do not establish feasible unobserved combinations.
- Training-wide EDA must not be used for unvalidated target-informed feature selection.

## 11. Methodological Decisions and Holdout Provenance

- Preserve all 437 observations, 21 original inputs, and frozen split_v2 assignments.
- Revised internal holdout: 75 retained original test rows; 12 previously explored training rows.
- Original test rows transferred to training: 3.
- The original full-data audit summarized the dataset; the revised holdout is not external validation.
- Report full holdout and retained subset separately, plus regime-specific MAE and RMSE with sample and group counts.
- Fit data-dependent preprocessing within fitting folds; exclude test targets from model selection.
- No synthetic experimental observations or automatic outlier removal. Regime and provenance labels are not model inputs.
- See documentation/split_methodology.md.

## 12. Next Stage

Investigate carbon equivalent, Hollomon–Jaffe tempering parameter, martensite start temperature and total recorded alloying content.
Document equations, units, assumptions and applicability; evaluate their usefulness through controlled comparisons.

## 13. Output Verification

- Numerical reports matched to current calculations: 23
- Newly generated valid PNG figures: 9
- All frozen source and training-data checks passed.

Exploratory data analysis completed successfully for split_v2.
