# Exploratory Data Analysis — Steel Fatigue Strength

## 1. Analysis Scope

- Training observations: 359
- Excluded test observations: 78
- Unique training compositions: 124
- Original input features: 21
- Grouped cross-validation folds: 5
- Raw dataset SHA-256: b7438823ff6c03686d894e5d9e40cd4021abb30119599fdeac423e8f8e91fda4

All modeling-oriented exploratory analysis was conducted using the training partition only.

## 2. Data Quality

- Missing values: 0
- Constant input features: 0
- Low-cardinality features: 7
- Original observations and features were preserved.
- Zero treatment durations were not treated as missing values.

Low-cardinality features: THT, THt, THQCr, CT, QmT, Tt, TCr

## 3. Fatigue Strength Distribution

- Mean: 561.2535 MPa
- Median: 502.0000 MPa
- Standard deviation: 199.2224 MPa
- Range: 232.00–1190.00 MPa
- Skewness: 1.4824
- Excess kurtosis: 1.4270
- Upper IQR boundary: 795.00 MPa
- Statistically flagged target observations: 52

The target distribution is positively skewed and contains a distinct concentration of high-fatigue observations.

## 4. Chemical Composition

- Observation-level records: 359
- Unique chemical compositions: 124

Observation-level and composition-level distributions were compared to investigate the influence of repeated chemical compositions.

Several elemental distributions are skewed or concentrated within limited concentration regions.

Individual elemental ranges do not establish the validity of arbitrary combinations of alloying elements.

## 5. Heat-Treatment Applicability

| Treatment | Applicable | Non-Applicable |
|-----------|-----------:|---------------:|
| Through Hardening | 305 | 54 |
| Carburization | 48 | 311 |
| Diffusion | 48 | 311 |
| Tempering | 353 | 6 |

Treatment applicability was determined using recorded positive treatment durations.

Non-applicable treatments and placeholder temperatures were investigated separately.

## 6. Correlation Analysis

- Strongest absolute Pearson correlation: Tt (0.8760)

- Strongest absolute Spearman correlation: THQCr (-0.6735)

Several strong pooled correlations weaken or reverse when non-applicable treatments are excluded.

Features constant when their treatments are applicable: THt, CT

Correlation coefficients do not establish causation or model feature importance.

## 7. Multicollinearity

- Strongly correlated input pairs: 34
- Composition-only matrix rank: 9
- Full input matrix rank: 19
- Full input rank deficiency: 2

Features with infinite VIF: THt, CT, Tt, TCr

Multicollinearity limits individual coefficient identifiability and feature attribution.

No input features were removed based on these diagnostics.

## 8. Statistical Outlier Investigation

- Statistical analyses performed: 32
- Analyses not evaluated using IQR: 12
- Unique statistically flagged observations: 233
- Flagged percentage: 64.90%
- Fatigue strength observations flagged: 52

Statistical flags are not confirmed experimental errors.
No observations were removed, clipped, replaced or modified.

## 9. Heat-Treatment Regimes

| Regime | Observations | Composition Groups | Mean Fatigue (MPa) | Above Upper IQR Boundary |
|--------|-------------:|-------------------:|-------------------:|-------------------------:|
| TH + T | 305 | 106 | 497.70 | 4 |
| C + D + T | 48 | 12 | 1004.15 | 48 |
| None of four | 6 | 6 | 248.50 | 0 |

All regimes represented in every validation fold: True.

The minority treatment regimes have limited experimental representation.

Differences in fatigue strength across treatment regimes do not establish independent causal treatment effects.

## 10. Scientific Limitations

- Chemical composition and cooling-rate units remain documented working interpretations.
- Repeated compositions are not necessarily independent experimental observations.
- Exact composition grouping does not guarantee separation of nearly identical alloys.
- Several treatment parameters are strongly interdependent.
- Minority treatment regimes have limited sample sizes.
- Observed numerical ranges do not establish metallurgical feasibility outside recorded combinations.
- Training-wide exploratory findings must not be used for unvalidated target-informed feature selection.

## 11. Methodological Decisions

- Retain all original experimental observations.
- Retain all 21 original input features.
- Preserve existing train-test and cross-validation assignments.
- Keep the final test partition isolated from model selection.
- Do not introduce synthetic experimental observations.
- Do not automatically remove statistical outliers.
- Fit data-dependent preprocessing within each training fold.
- Keep diagnostic labels and target-derived flags excluded from model inputs.

## 12. Next Stage

Physics-informed feature engineering will investigate:

1. Carbon equivalent
2. Hollomon–Jaffe tempering parameter
3. Martensite start temperature
4. Total recorded alloying content

Each derived feature requires a documented scientific definition, equation, working units and applicability limits.

Their predictive effectiveness will be evaluated through controlled model comparison rather than assumed.

## 13. EDA Output Verification

- Numerical analysis reports verified: 23
- Figures verified: 9
- Final dataset integrity checks: Passed

Exploratory data analysis completed successfully.
