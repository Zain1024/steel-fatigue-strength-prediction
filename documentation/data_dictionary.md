# Data Dictionary — Steel Fatigue Strength Prediction

## 1. Dataset Information

- Original source: NIMS MatNavi, Japan
- Dataset file: Fatigue-Dataset.csv
- Experimental observations: 437
- Input features: 21
- Output variables: 1
- Chemical composition features: 9
- Heat-treatment features: 12
- Task: Supervised regression

### Dataset Distribution

- Carbon and low-alloy steels: 371 observations
- Carburizing steels: 48 observations
- Spring steels: 18 observations

### Dataset Sources

Dataset repository:
https://github.com/qq-shu/Fatigue-Dataset

Associated research repository:
https://github.com/qq-shu/project_sisso

## 2. Chemical Composition Parameters

| Column | Description | Working Unit |
|--------|-------------|--------------|
| C | Carbon content | wt.% |
| Si | Silicon content | wt.% |
| Mn | Manganese content | wt.% |
| P | Phosphorus content | wt.% |
| S | Sulphur content | wt.% |
| Ni | Nickel content | wt.% |
| Cr | Chromium content | wt.% |
| Cu | Copper content | wt.% |
| Mo | Molybdenum content | wt.% |

## 3. Heat-Treatment Parameters

| Column | Description | Working Unit |
|--------|-------------|--------------|
| NT | Normalizing temperature | °C |
| THT | Through-hardening temperature | °C |
| THt | Through-hardening duration | min |
| THQCr | Through-hardening cooling rate | °C/min |
| CT | Carburization temperature | °C |
| Ct | Carburization duration | min |
| DT | Diffusion temperature | °C |
| Dt | Diffusion duration | min |
| QmT | Quenching medium temperature | °C |
| TT | Tempering temperature | °C |
| Tt | Tempering duration | min |
| TCr | Tempering cooling rate | °C/min |

Note: He et al. (2021) uses the abbreviation DTe for
diffusion temperature, whereas the selected CSV uses DT.
Both refer to the same processing parameter.

## 4. Target Variable

| Column | Description | Unit |
|--------|-------------|------|
| Fatigue | Rotating-bending fatigue strength at 10^7 loading cycles | MPa |

The fatigue strength values represent experimentally
obtained material properties rather than synthetic
or computationally generated observations.

## 5. Unit Verification and Literature Discrepancies

### 5.1 Chemical Composition

Agrawal et al. (2014) explicitly describe the chemical
composition parameters as weight percentages (wt.%).

He et al. (2021) and the GitHub dataset documentation
describe them as atomic percentages.

This project adopts wt.% as the working interpretation
based on the earlier research publication.

The original numerical values are preserved without
composition conversion.

This discrepancy must be acknowledged when interpreting
composition-dependent metallurgical equations and
physics-informed features.

The GitHub README also incorrectly describes Ni as
chromium. The correct elemental definitions are:

- Ni: Nickel
- Cr: Chromium

### 5.2 Temperature and Duration

He et al. (2021), Table I, on page 5 of the PDF,
specifies degrees Celsius for temperatures and
minutes for treatment durations.

The reverse-design discussion on page 7 of the PDF
also explicitly uses these units for individual
experimental parameter values.

Therefore, the following units are adopted:

- Temperature: °C
- Treatment duration: min

Any unit conversions required by metallurgical
equations will be performed internally during
physics-informed feature engineering.

### 5.3 Cooling Rate

He et al. (2021), Table I, on page 5 of the PDF,
specifies degrees Celsius per minute for both:

- THQCr: Through-hardening cooling rate
- TCr: Tempering cooling rate

The reverse-design discussion on page 7 independently
repeats these units when describing observations
from the dataset.

The same publication directly references the
associated project_sisso repository, which contains
the numerical dataset used in this project.

Other publications report conflicting cooling-rate
units, including °C/s and °C/h.

Therefore, °C/min is adopted as the working unit
for the selected dataset because it is explicitly
documented in the associated research paper.

This interpretation should not be considered an
independently verified original experimental unit.

No cooling-rate conversions are performed.

### 5.4 Summary of Working Units

| Parameter Category | Working Unit | Verification Status |
|--------------------|--------------|---------------------|
| Chemical composition | wt.% | Supported by original research; conflicting descriptions exist |
| Temperature | °C | Documented in associated research |
| Treatment duration | min | Documented in associated research |
| Cooling rate | °C/min | Documented in associated research; conflicting descriptions exist |
| Fatigue strength | MPa | Established |

## 6. Non-Applicable Heat Treatments

Zero treatment duration represents a treatment process
that was not performed, as documented by Agrawal et al.
(2014).

Temperatures of 30°C associated with zero-duration
treatments must be interpreted in conjunction with
their corresponding duration.

Zero treatment durations must not automatically be
classified as missing data.

Zero cooling-rate values must be interpreted alongside
the corresponding heat-treatment conditions.

Recorded zero alloying concentrations are preserved.

The original numerical representation of non-applicable
heat treatments will be retained unless a scientifically
justified preprocessing method is established.

Physics-informed equations that are undefined for
non-applicable treatments require explicit handling.

## 7. Data Quality and Integrity Rules

### 7.1 Dataset Preservation

- Preserve the original experimental dataset.
- Never overwrite the raw CSV file.
- Store processed datasets separately when required.
- Do not generate synthetic experimental observations.
- Do not automatically remove statistical outliers.
- Do not remove experimental observations without
  scientific justification.
- Do not replace non-applicable treatments with
  arbitrary values.
- Do not perform unsupported unit conversions.
- Document every preprocessing transformation.

### 7.2 Data Leakage Prevention

- Fit data-dependent preprocessing using training
  data only, including independently within each
  cross-validation fold.
- Keep the final test dataset isolated from model
  selection and hyperparameter optimization.
- Prevent target information from being incorporated
  into input features.
- Use identical data partitions when comparing
  competing algorithms and feature configurations.
- Investigate repeated chemical compositions when
  establishing training and testing partitions.
- Preserve data split assignments for reproducibility.

### 7.3 Reproducibility

- Record random seeds.
- Record algorithm configurations and hyperparameters.
- Document software and library versions.
- Preserve model evaluation results.
- Save the complete fitted model pipeline.
- Document limitations and unsuccessful experiments.

## 8. Physics-Informed Feature Engineering

The following four derived features are proposed:

| Derived Feature | Purpose |
|-----------------|---------|
| Carbon equivalent | Represent combined alloying contributions to hardenability-related behaviour |
| Hollomon–Jaffe tempering parameter | Represent the combined influence of tempering temperature and duration |
| Martensite start temperature | Estimate the temperature at which martensitic transformation begins |
| Total recorded alloying content | Represent the combined concentration of the nine recorded elements |

These derived features will be calculated internally
from the existing experimental inputs.

They are not additional experimental measurements
and do not require additional user inputs.

The following details will be documented separately
during physics-informed feature engineering:

- Scientific references for each equation.
- Mathematical expressions.
- Required input units.
- Unit conversions.
- Equation constants.
- Material-specific applicability.
- Treatment of non-applicable processing conditions.
- Limitations of the derived features.

The effectiveness of these features will be evaluated
experimentally through model comparison rather than
assuming that they necessarily improve prediction.

## 9. Proposed Feature Configurations

Three feature configurations will be investigated:

| Configuration | Description | Number of Features |
|---------------|-------------|--------------------|
| Configuration 1 | Chemical composition only | 9 |
| Configuration 2 | Chemical composition and heat treatment | 21 |
| Configuration 3 | Original inputs and physics-informed features | 25 proposed |

The final number of derived features is subject to
scientifically valid implementation.

The original 21 experimental input parameters remain
unchanged.

## 10. Dataset Limitations

- Limited chemical composition diversity.
- Multiple observations with identical chemical
  compositions and different processing conditions.
- No explicit steel grade or batch identifiers
  in the selected CSV.
- Exact composition groups do not necessarily
  identify individual steel grades or batches.
- Restricted range of chemical compositions.
- Restricted range of heat-treatment conditions.
- Conflicting composition and cooling-rate
  descriptions across publications.
- Reduction ratio and non-metallic inclusion
  parameters are excluded from the selected
  feature set.
- Unrecorded material properties may influence
  experimental fatigue strength.
- Predictions outside the experimental domain
  require additional validation.
- Future inverse-design recommendations must
  not be treated as experimentally validated
  material specifications.

## 11. References

### Reference 1

Agrawal, A., Deshpande, P. D., Cecen, A.,
Basavarsu, G. P., Choudhary, A. N., and
Kalidindi, S. R. (2014).

Exploration of data science techniques to predict
fatigue strength of steel from composition and
processing parameters.

Integrating Materials and Manufacturing Innovation.

DOI:
https://doi.org/10.1186/2193-9772-3-8

### Reference 2

He, N., Ouyang, R., and Qian, Q. (2021).

Learning interpretable descriptors for the fatigue
strength of steels.

AIP Advances, 11, 035018.

DOI:
https://doi.org/10.1063/5.0045561

Relevant locations:

- Table I, PDF page 5: Feature definitions and units.
- PDF page 7: Experimental parameter values and units.
- PDF page 8: Data availability and repository link.

Local reference file:
references/He_et_al_2021_Interpretable_Fatigue_Strength.pdf

### Reference 3

NIMS-derived Fatigue-Dataset repository.

https://github.com/qq-shu/Fatigue-Dataset

### Reference 4

Associated SISSO research repository.

https://github.com/qq-shu/project_sisso

### Reference 5

Wei et al. (2022).

High-cycle fatigue S-N curve prediction of steels
based on a transfer learning-guided convolutional
neural network.

DOI:
https://doi.org/10.20517/jmi.2022.12

Supporting literature for composition and
heat-treatment units, with a conflicting
cooling-rate interpretation.

### Reference 6

Prediction of the Fatigue Strength of Steel
Based on Interpretable Machine Learning (2023).

Materials, 16, 7354.

DOI:
https://doi.org/10.3390/ma16237354

Supporting literature documenting alternative
processing-unit interpretations.

### Reference 7

Agrawal, A., and Choudhary, A. (2020).

System and Method for Predicting Fatigue
Strength of Alloys.

US Patent US10830747B2.

https://patents.google.com/patent/US10830747B2/en

Figure 7 provides processing-unit definitions,
including a conflicting cooling-rate interpretation.

## 12. Document Status

This data dictionary establishes the working dataset
definitions and units for the minor project.

Remaining scientific uncertainties are explicitly
documented rather than treated as resolved facts.

The document may be updated if stronger primary
experimental evidence becomes available.

Any future changes to the dataset interpretation,
input parameters, output parameter or major research
methodology must be documented and justified.