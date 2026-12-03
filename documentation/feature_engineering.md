# Physics-guided feature engineering — fe_v1 / split_v2

## Scope
350 training rows (124 composition groups), 87 excluded holdout rows.
Three feature configurations: 9, 21 and 25 inputs. Target: Fatigue (MPa).
No synthetic experimental data, feature removal, or fitted preprocessing.
Row_ID, group IDs, fold assignments, regime and applicability flags are metadata.
Raw SHA-256: b7438823ff6c03686d894e5d9e40cd4021abb30119599fdeac423e8f8e91fda4
Partition SHA-256: 5ed05c4a3b8eef5442a712ae82c6ba3827ece1158eb79d133c27cf281f3537fd

## Equations and assumptions

### Carbon_Equivalent_CET
C + (Mn + Mo)/10 + (Cr + Cu)/20 + Ni/40
Unit: wt%
Reference: https://service.dillinger.de/d/de/e-service/tools/schweisstechnik/hilfe/embed_index.shtml
Limitation: Welding-derived descriptor; full applicability cannot be verified.

### Hollomon_Jaffe_Parameter
(TT + 273.15) * (20 + log10(Tt/60))
Unit: K (parameter convention)
Reference: https://www.twi-global.com/technical-knowledge/faqs/faq-what-is-the-holloman-jaffe-parameter
Limitation: Fixed C=20; Tt assumed minutes; isothermal hold only; zero denotes inactive treatment.

### Martensite_Start_Temperature
539 - 423*C - 30.4*Mn - 17.7*Ni - 12.1*Cr - 7.5*Mo
Unit: degC
Reference: https://www.phase-trans.msm.cam.ac.uk/map/steel/programs/ms-empirical.html
Limitation: Recorded bulk-composition estimate; not measured Ms or proof of transformation.

### Total_Recorded_Alloying_Content
C + Si + Mn + P + S + Ni + Cr + Cu + Mo
Unit: wt%
Reference: Project-defined sum of nine recorded elements
Limitation: Includes P and S; excludes unrecorded elements.

## Applicability
Composition is interpreted as wt%; temperature as Celsius; duration as minutes.
Duration units conflict across published descriptions. HJP uses an empirical
constant of 20; zero is a non-applicable encoding. Alternate assumptions in
hjp_assumption_summary.csv are diagnostic and not additional model inputs.
CET outside recorded limits: 305/350. Full applicability is
unverified because V, Nb, Ti and B are unrecorded. CET is welding-derived.
Ms outside reported limits: 6/350; carburization caution:
36/350.
Ms is a recorded-composition estimate, not a measured surface or bulk Ms.
TRAC includes P and S and omits unrecorded elements.

## Numerical findings and evaluation
1400 descriptor values and 26 checks verified. Matrix ranks: 9, 19, 20.
CET, Ms and TRAC are linear combinations; HJP adds one linear dimension
in this training matrix but no new experimental information. Correlations
are descriptive, not causal. No features were selected using target correlations.
Use identical saved grouped folds across model configurations. Fit scaling,
other learned preprocessing and model tuning only within fitting folds.
Treat these descriptors as candidates, not validated physical fatigue laws.
The 12 previously explored holdout rows remain a limitation. Report the full
87-row internal holdout and retained 75-row subset separately; use regime
MAE/RMSE with sample and group counts. See split_methodology.md.
Apply the same frozen module to holdout inputs only at final evaluation.
