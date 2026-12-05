# Steel Fatigue Strength Prediction

<p align="center">
  <img src="docs/assets/project-banner.png" alt="Steel Fatigue Strength Prediction — machine learning for materials engineering" width="100%">
</p>

[Research brief (4-page PDF)](docs/Steel_Fatigue_Research_Brief.pdf) · [Run the app](#quick-start) · [Inputs](#dataset-and-inputs) · [Results](#results) · [Research guide](RESEARCH.md) · [Deployment guide](DEPLOYMENT.md)

## Overview

This B.Tech minor project estimates **rotating-bending fatigue strength of steel at 10⁷ cycles**, in MPa, from nine chemical-composition and twelve heat-treatment inputs. It compares six regressors, tests whether derived metallurgical descriptors improve predictions, and deploys the selected model in Streamlit.

| Experimental observations | Recorded inputs | Regressors compared | Frozen predictor |
| :---: | :---: | :---: | :---: |
| **437** | **21** | **6** | **RBF-SVR (FC014)** |

> The 87-row revised internal holdout had **25.75 MPa MAE**, **41.27 MPa RMSE** and **0.9505 R²**. The 12 carburized holdout observations had **85.16 MPa MAE**. See [Results](#results) for the split provenance and subgroup sizes.

### From experimental data to a prediction

<p align="center">
  <img src="docs/assets/workflow.png" alt="Research workflow: experimental data, group-aware evaluation, model selection, frozen inference with checks and explanations" width="100%">
</p>

## Quick start

If you received the documentation ZIP, first clone the project as shown below. Then copy the contents of `ADD_TO_PROJECT/` into the cloned project root so the root `requirements.txt` sits beside `app.py`.

**New to Python or Git?** Follow the [complete beginner deployment guide](DEPLOYMENT.md), including installation, verification, launching and troubleshooting.

For an existing Windows PowerShell setup with Git, Git LFS and **Python 3.12.10** installed:

```powershell
git lfs install
git clone https://github.com/Zain1024/steel-fatigue-strength-prediction.git
cd steel-fatigue-strength-prediction
git lfs pull
git lfs fsck
py -3.12 --version
```

Confirm the version output is exactly Python 3.12.10 before continuing.

```powershell
py -3.12 -m venv .venv_app
.\.venv_app\Scripts\python.exe -m pip install -r requirements.txt
.\.venv_app\Scripts\python.exe -m pip check
.\.venv_app\Scripts\python.exe -B deployment\smoke_test.py
.\.venv_app\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1
```

Open the local URL printed in the terminal (normally `http://127.0.0.1:8501`). No API key, GPU or model retraining is required. Stop the server with Ctrl+C.

<details>
<summary><strong>macOS / Linux terminal commands</strong></summary>

Use Git and Git LFS as above, then confirm that `python3.12 --version` reports exactly 3.12.10.

```bash
python3.12 -m venv .venv_app
./.venv_app/bin/python -m pip install -r requirements.txt
./.venv_app/bin/python -m pip check
./.venv_app/bin/python -B deployment/smoke_test.py
./.venv_app/bin/python -m streamlit run app.py --server.address 127.0.0.1
```

Native Linux x86-64 and Windows have been verified. macOS is a documented but unverified path. See the [full guide](DEPLOYMENT.md) for prerequisites and details.

</details>

## Dataset and inputs

The original dataset contains 437 experimental observations of steel rotating-bending fatigue strength, associated with NIMS MatNavi. Values of the recorded target range from **225 to 1,190 MPa**. Dataset categories comprise 371 carbon and low-alloy, 48 carburizing and 18 spring-steel observations; these material categories must not be confused with the treatment regimes used for grouped evaluation.

| Data property | Value |
| --- | --- |
| Raw experimental data | [Fatigue-Dataset.csv](data/raw/Fatigue-Dataset.csv) |
| Inputs | 9 composition variables + 12 heat-treatment variables |
| Output | `Fatigue`: fatigue strength at 10⁷ loading cycles (MPa) |
| Task | Supervised, single-output regression |
| Composition groups | 155 groups defined by exact equality of the nine elements |
| Synthetic experimental observations | None added |
| Saved partition | [splits.csv](data/splits.csv) |

### Complete input specification

| Chemical composition (working wt.%) | Heat-treatment parameters (working unit) |
| --- | --- |
| `C` — Carbon | `NT` — Normalizing temperature (°C) |
| `Si` — Silicon | `THT` — Through-hardening temperature (°C) |
| `Mn` — Manganese | `THt` — Through-hardening duration (min) |
| `P` — Phosphorus | `THQCr` — Through-hardening cooling rate (°C/min) |
| `S` — Sulphur | `CT` — Carburization temperature (°C) |
| `Ni` — Nickel | `Ct` — Carburization duration (min) |
| `Cr` — Chromium | `DT` — Diffusion temperature (°C) |
| `Cu` — Copper | `Dt` — Diffusion duration (min) |
| `Mo` — Molybdenum | `QmT` — Quenching medium temperature (°C) |
| — | `TT` — Tempering temperature (°C) |
| — | `Tt` — Tempering duration (min) |
| — | `TCr` — Tempering cooling rate (°C/min) |

All 21 values are required. Temperatures are recorded in °C. The wt.%, minute and °C/min labels follow the project’s working conventions because published unit descriptions vary, including weight versus atomic percent. The app uses the recorded numerical values directly.

Zero duration indicates the corresponding treatment was inactive under the dataset convention. Other recorded treatment values may retain nonzero values. The phrase “None of four” refers to the four duration-based treatments, not the absence of all thermal processing.

[Full data dictionary](documentation/data_dictionary.md) · [EDA findings](documentation/eda_findings.md) · [Frozen inference feature schema](results/final_model_selection/pipeline_feature_schema.csv)

## Research methodology

### 1. Composition-group-aware evaluation

<p align="center">
  <img src="docs/assets/dataset-split.png" alt="437 observations: 350 development rows and 87 holdout rows, with 124 and 31 composition groups respectively" width="100%">
</p>

Repeated compositions can appear under different heat treatments. Random row-wise splitting could place nearly identical records on both sides of an evaluation. The project instead separates exact composition groups, with **zero group overlap** between final development and holdout sets.

- Five saved development cross-validation folds, stratified at composition-group level by treatment regime.
- Preprocessing fitted inside training folds; identical partitions for comparative experiments.
- Final hyperparameter optimization uses three grouped development folds; the final pipeline is fitted using the 350 development rows.
- The revised holdout was changed after original EDA to cover all three regimes. Treatment labels rather than target values guided the revision; prior EDA exposure is explicitly retained in the reporting.

[Split methodology and exposure history](documentation/split_methodology.md)

### 2. Physics-guided feature investigation

| Feature set | Number of inputs |
| --- | ---: |
| Chemical composition | 9 |
| Composition + heat treatment | 21 |
| Composition + heat treatment + all four descriptors | 25 |

![The ablation tested all 16 subsets of CET, HJP, martensite start and total recorded alloying content. Under nested subset-specific hyperparameter tuning, fixed-subset development OOF MAE was 23.7678 MPa for SVR plus HJP and 23.7897 MPa for the 21-input SVR.](docs/assets/feature-ablation.png)

Notebook 07 tested all 16 subsets of the four descriptors with the six regressors on the grouped development folds. Under nested subset-specific hyperparameter tuning, the lowest fixed-subset MAE came from SVR with the Hollomon–Jaffe tempering parameter. Its pooled development MAE was only **0.0219 MPa** lower than that of the original-input SVR. Final selection also considered group-balanced error, treatment-regime error and variation between folds, and selected **FC014 with the 21 recorded inputs**. The [ablation protocol and export verification](RESEARCH.md#notebook-07-ablation-and-verified-export) document the two tuning protocols and the rerun.

[Feature engineering and equations](documentation/feature_engineering.md) · [Ablation analysis](documentation/ablation_analysis.md)

### 3. Algorithm comparison and selection

<p align="center">
  <img src="docs/assets/algorithm-comparison.png" alt="Best eligible development out-of-fold MAE for each of six algorithms: SVR 23.77, GPR 24.21, random forest 24.23, linear 26.51, ridge 26.53, XGBoost 28.44 MPa" width="96%">
</p>

Each bar shows the lowest pooled development out-of-fold MAE among eligible configurations of that algorithm. Input counts vary across the representatives. The SVR bar shows FC076, the lowest-MAE eligible SVR. Final selection chose FC014 after applying the full set of criteria.

The frozen final selection considered 234 preserved configurations, 102 eligible candidates (17 per algorithm), pooled and group-balanced MAE screens with 1 MPa decision tolerances, worst-regime group MAE, fold variation and feature complexity. The selected candidate `FC014` had development OOF MAE 23.79 MPa, RMSE 35.56 MPa and R² 0.9632. It was chosen through multi-criterion selection, not simply the lowest single MAE.

[Comparison evidence](results/final_model_selection/performance_algorithm_mae_representatives.csv) · [Selection summary](results/final_model_selection/final_model_selection_methodology_summary.md)

### 4. Frozen final model

| Model property | Recorded value |
| --- | --- |
| Algorithm | Radial-basis-function Support Vector Regression |
| Configuration | FC014 (21 original features, 0 derived descriptors) |
| Input / target scaling | Standardization inside fitted pipeline |
| RBF hyperparameters | C = 10.0, gamma = 0.01, epsilon = 0.025 (standardized target units) |
| Final tuning | 36 candidates × 3 grouped folds = 108 fits |
| Final fitting | 350 development observations; 278 support vectors |
| Serialized model | [final_svr_pipeline.joblib](models/final_svr_pipeline.joblib) |
| Prediction module | [src/fatigue_predictor.py](src/fatigue_predictor.py) |

RBF-SVR is a nonlinear kernel regression model that can represent interactions in the recorded material and processing features. The fitted pipeline was frozen before the official revised holdout evaluation. No holdout-based retuning or selective removal of poorly predicted observations was performed.

[Detailed technical research guide](RESEARCH.md) · [Pipeline manifest](results/final_model_selection/final_pipeline_manifest.json)

## Results

<p align="center">
  <img src="docs/assets/model-results.png" alt="Internal holdout results for all 87 rows and its two subsets, with MAE values of 25.75 MPa overall, 16.24 MPa for the 75 retained rows and 85.16 MPa for the 12 previously EDA-exposed rows." width="100%">
</p>

### Observed vs. predicted fatigue strength

<p align="center">
  <img src="docs/assets/holdout-parity.png" alt="Actual versus predicted fatigue strength on the revised holdout, distinguishing retained original and EDA-exposed observations" width="86%">
</p>

| Evaluation subset | Observations | Groups | MAE (MPa) | RMSE (MPa) | R² |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Complete revised holdout** | **87** | **31** | **25.75** | **41.27** | **0.9505** |
| Retained original holdout | 75 | 28 | 16.24 | 20.23 | 0.9480 |
| Previously EDA-exposed subset | 12 | 3 | 85.16 | 98.93 | 0.0342 |

### Error interpretation

| Relative error tolerance | Complete revised holdout (87) | Retained original holdout (75) |
| --- | ---: | ---: |
| Within ±5% of experimental value | 62/87 (71.26%) | 60/75 (80.00%) |
| Within ±10% of experimental value | 85/87 (97.70%) | 75/75 (100.00%) |

Counts are calculated from saved predictions using absolute error divided by the experimental value. These tolerances are descriptive, not engineering acceptance criteria. R² measures goodness of fit, not the percentage of correct predictions. MAE is mean absolute error; RMSE places greater weight on large errors.

![The previously exposed carburized subset accounted for 13.8% of holdout observations and approximately 45.6% of total absolute error.](docs/assets/error-concentration.png)

Multiplying each subgroup’s row count by its rounded MAE gives its approximate total absolute error. The 12 moved rows account for 12 × 85.16 MPa, compared with 75 × 16.24 MPa for the retained rows.

> **Evaluation provenance:** The final development set comprises 350 observations across 124 composition groups. The revised holdout contains 87 observations across 31 separate exact-composition groups, including 12 observations from three groups previously exposed during exploratory data analysis. It is an internal holdout, not independent external validation. The retained 75 observations were excluded from original training EDA, but the overall dataset audit had already summarized the dataset. The two subsets are reported separately. The split does not establish separation of near-identical alloys or experimental batches.

[View frozen metrics](results/final_model_selection/holdout_primary_performance.csv) · [Row-level predictions](results/final_model_selection/holdout_holdout_predictions.csv) · [Full evaluation methodology](results/final_model_selection/final_model_selection_methodology_summary.md)

### Performance by treatment regime

![Holdout MAE by treatment regime. Through hardening plus tempering 16.32 MPa with 73 rows. Carburization plus diffusion plus tempering 85.16 MPa with 12 rows. None of the four duration-based treatments 13.32 MPa with two rows.](docs/assets/regime-errors.png)

| Treatment regime | Development rows | Holdout rows / groups | Holdout MAE (MPa) | RMSE (MPa) |
| --- | ---: | ---: | ---: | ---: |
| TH + T (through hardening + tempering) | 305 | 73 / 26 | 16.32 | 20.37 |
| C + D + T (carburization + diffusion + tempering) | 36 | 12 / 3 | 85.16 | 98.93 |
| None of four duration-based treatments | 9 | 2 / 2 | 13.32 | 14.23 |

Minority-regime sample sizes limit inference. The C + D + T holdout is the previously EDA-exposed subset, so the difference in error between the retained and revised holdouts cannot be attributed solely to prior EDA exposure.

### Applicability and uncertainty

The empirical applicability reference uses standardized nearest-development distance (threshold approximately 2.3992) and observed per-feature ranges, established using development data. It does not guarantee physical feasibility or accuracy.

| Revised holdout applicability | Observations | MAE (MPa) |
| --- | ---: | ---: |
| Within reference | 65 | 17.46 |
| Distance flagged only | 5 | 20.16 |
| Range flagged only | 17 | 59.07 |
| Both flagged | 0 | — |

Composition-group bootstrap (2,000 repetitions) gave a 95% interval for complete revised holdout MAE of **16.11–37.37 MPa**. This describes aggregate evaluation uncertainty conditional on the fixed model; it is not an individual prediction interval.

[Regime performance](results/final_model_selection/holdout_regime_performance.csv) · [Applicability results](results/final_model_selection/holdout_domain_performance.csv) · [Bootstrap results](results/final_model_selection/holdout_bootstrap_summary.csv)

## Explainable AI

The research investigates global and local model behaviour using three complementary approaches:

| Method | Purpose |
| --- | --- |
| Model-agnostic permutation SHAP | Attribute out-of-fold predictions to feature values relative to a background distribution |
| Group-aware permutation feature importance | Estimate predictive dependence on features under the documented donor protocol |
| Physics-guided sensitivity analysis | Investigate model response under physical-input perturbations and domain-support checks |

Notebook 9 analysed 24 logical configurations across five development folds; its findings concern the configurations studied and are **not automatically explanations of the final FC014 model**. The deployment module has a separate local explanation method for the frozen model: a deterministic Shapley approximation with three equally weighted development reference cases and 32 feature permutations.

<p align="center">
  <img src="docs/assets/local-explanation.png" alt="Signed local feature contributions for the TH + T reference prediction, relative to 595.54 MPa baseline" width="96%">
</p>

*Actual saved local contributions for a development reference observation, with the other 11 inputs aggregated. Tempering temperature contributes −180.26 MPa relative to the selected baseline in this particular explanation; this does not imply a universal causal relationship.*

![The baseline of 595.54 MPa plus total signed contributions of minus 75.79 MPa reconstructs a local prediction of 519.75 MPa.](docs/assets/explanation-reconstruction.png)

Local explanations are available for accepted inputs within the reference domain and with a represented treatment combination.

[Research XAI methodology](results/explainability_analysis/explainability_methodology_summary.md) · [Saved local contributions](results/deployment/explainability_local_feature_contributions.csv)

## Application

The Streamlit interface runs the **existing fitted model**; it does not train a replacement or reevaluate the official holdout.

<p align="center">
  <img src="docs/assets/application-preview.png" alt="Actual Streamlit application screenshot showing the frozen model performance tab" width="96%">
</p>

*Actual application screenshot: the Model performance tab displays the frozen results.*

| Capability | What the user receives |
| --- | --- |
| Prediction | Fatigue strength in MPa at 10⁷ cycles |
| Input validation | Structured errors for missing, invalid or prohibited values |
| Applicability | Development-range and nearest-reference-distance warnings |
| Local explanation | Eligible feature contributions relative to a reference baseline |
| Export | Downloadable JSON result and feature-contribution CSV |
| Model information | Frozen evaluation statistics, input definitions and scientific limitations |

### Try a reference prediction

Choose a reference regime in the sidebar → **Load reference example** → **Predict fatigue strength**. The following outputs reproduce saved development predictions; they are not independent test observations.

| Reference example | Expected prediction | Status |
| --- | ---: | --- |
| TH + T | 519.75 MPa | Predicted; within reference |
| C + D + T | 1,022.07 MPa | Predicted with warnings |
| None of four | 244.80 MPa | Predicted with warnings |

<details>
<summary><strong>Actual application prediction and rejection screenshots</strong></summary>

<img src="docs/assets/application-reference-prediction.png" alt="None of four reference prediction, 244.80 MPa, within reference with reliability warnings" width="96%">

*The minority-regime reference case is within the empirical distance/range reference but still has a reliability warning due to limited regime support.*

<img src="docs/assets/application-invalid-input.png" alt="Application rejecting negative carbon composition with no numerical prediction" width="96%">

*Invalid input rejection: a negative elemental concentration produces a structured error instead of a numerical prediction.*

</details>

### Inference architecture

```mermaid
flowchart TD
    A["Streamlit form / Python API"] --> B["Validate 21 inputs"]
    B --> C{"Input accepted?"}
    C -- No --> D["Structured errors"]
    C -- Yes --> F["Applicability and regime checks"]
    F --> E["Frozen RBF-SVR pipeline"]
    E --> G{"Explanation eligible?"}
    G -- Yes --> H["Local feature contributions"]
    G -- No --> I["Withhold explanation"]
    H --> J["Prediction and structured export"]
    I --> J
```

The application loads the trained model and recorded metadata, checks file integrity and enforces the expected runtime. It never refits the model on a submitted case.

### Python API

Use the same virtual environment and project root as for Streamlit.

```python
from src.fatigue_predictor import load_predictor

predictor = load_predictor()
inputs = predictor.get_examples()["TH + T"]["inputs"]
result = predictor.predict(inputs)

print(result["prediction_mpa"])    # approximately 519.75
print(result["prediction_status"])
print(result["applicability"])

explanation = predictor.explain(result)
```

The input mapping accepts the 21 named features, not positional values. Use the feature units and recording conventions above; the model does not infer missing values. `get_schema()`, `get_model_information()` and `get_official_performance()` expose the frozen metadata; `predict_with_explanation()` combines prediction and explanation.

[Standalone API documentation](deployment/README.md) · [Complete deployment and usage guide](DEPLOYMENT.md)

<details>
<summary><strong>Example: how the application handles out-of-range inputs</strong></summary>

<img src="docs/assets/application-domain-warning.png" alt="Real application screenshot of an out-of-range prediction warning and distance-based applicability flag" width="96%">

The model can return a number with warnings for an out-of-domain input; this is not evidence that the number is reliable. An invalid input may instead be rejected without a numerical prediction.

</details>

## Research and reproducibility

| Location | Contents |
| --- | --- |
| [notebooks/](notebooks/) | Eleven numbered stages of the research workflow |
| [data/](data/) | Dataset, split artifacts and frozen metadata |
| [models/](models/) | Frozen fitted final pipeline |
| [checkpoints/](checkpoints/) | Preserved experiment checkpoints |
| [archive/](archive/) | Archived earlier artifacts and split history |
| [references/](references/) | Supporting research reference material |
| [results/](results/) | Evaluation, explainability, reliability and deployment evidence |
| [documentation/](documentation/) | Methodology and data dictionary |
| [src/](src/) | Standalone prediction implementation |
| [deployment/](deployment/) | Frozen runtime requirements and smoke test |
| [app.py](app.py) | Streamlit user interface |

<details>
<summary><strong>Eleven-notebook research roadmap</strong></summary>

| Stage | Purpose |
| --- | --- |
| [01 · Data audit](notebooks/01_Data_Audit.ipynb) | Inspect data and establish provenance |
| [02 · Data splitting](notebooks/02_Data_Splitting.ipynb) | Establish composition-group-separated datasets |
| [03 · EDA](notebooks/03_EDA.ipynb) | Explore distributions, associations and treatments |
| [04 · Feature engineering](notebooks/04_Feature_Engineering.ipynb) | Investigate materials-informed descriptors |
| [05 · Baseline models](notebooks/05_Baseline_Model_Training.ipynb) | Compare regression methods |
| [06 · Optimization](notebooks/06_Hyperparameter_Optimization.ipynb) | Tune candidate configurations |
| [07 · Ablation](notebooks/07_Ablation_Analysis.ipynb) | Evaluate feature contributions to performance |
| [08 · Reliability](notebooks/08_Model_Reliability_Analysis.ipynb) | Analyse stability and generalization |
| [09 · Explainable AI](notebooks/09_Explainable_AI.ipynb) | Examine feature importance and sensitivity |
| [10 · Final selection](notebooks/10_Final_Model_Selection_and_Evaluation.ipynb) | Freeze the final model and evaluate the holdout |
| [11 · Deployment](notebooks/11_Prediction_System_and_Deployment.ipynb) | Export, verify and test inference |

</details>

### Verification and reproducibility

| Recorded check | Result |
| --- | ---: |
| Comprehensive input and boundary tests | 589/589 PASS |
| Prediction consistency comparisons | 1,400/1,400 PASS |
| Final deployment readiness checklist | 15/15 PASS |
| Frozen project integrity after application development | 2,568/2,568 PASS |

These are software verification and reproducibility checks, not additional independent test performance. The original frozen snapshot is commit `c5d0f105871224cf63d5ad99cf0b0922084e7aab`. The application runtime and final model can be checked without training using `deployment/smoke_test.py`.

The repository includes archived split history, checkpoints, data, saved outputs, and publication figures. Research notebook re-execution is not required to deploy the app. For new experiments, use an independent copy and retain the original frozen artifacts.

**Environment:** Python 3.12.10, scikit-learn 1.9.1, Streamlit 1.68.0; exact model dependencies are in [requirements-runtime.txt](deployment/requirements-runtime.txt). The root [requirements.txt](requirements.txt) is for inference/UI, not a full notebook training environment.

[Standalone Python usage](deployment/README.md) · [Deployment evidence](results/deployment/) · [Scientific methodology](documentation/)

## Scientific scope and limitations

- Only the recorded rotating-bending fatigue strength target at 10⁷ cycles is predicted; this is not a fatigue-life curve or inverse-design system.
- The experimental dataset is limited and treatment regimes are imbalanced. Reference-domain membership does not guarantee accuracy.
- Published unit descriptions are not fully consistent. Composition (wt.%), treatment duration (min) and cooling rate (°C/min) are working interpretations, with temperatures in °C. The original numerical values are preserved. Refer to the [data dictionary](documentation/data_dictionary.md) and [feature engineering assumptions](documentation/feature_engineering.md).
- Microstructure and other unrecorded variables are unavailable. No calibrated individual prediction interval or independent external experimental validation has been established.
- The system is a research and educational prototype, not an engineering safety certification. Experimental verification is required before engineering use.

### Future research

Priority extensions would be independent experimental validation, better minority-regime coverage, verified original units, additional material variables, sensitivity to near-identical composition grouping, and calibrated uncertainty. These are prospective improvements, not completed capabilities.

## Data, references and reuse

The experimental data originate from NIMS MatNavi and are associated with the publicly available [Fatigue-Dataset repository](https://github.com/qq-shu/Fatigue-Dataset). Key research sources:

1. Agrawal et al. (2014). *Exploration of data science techniques to predict fatigue strength of steel from composition and processing parameters.* [DOI: 10.1186/2193-9772-3-8](https://doi.org/10.1186/2193-9772-3-8).
2. He, Ouyang and Qian (2021). *Learning interpretable descriptors for the fatigue strength of steels.* [DOI: 10.1063/5.0045561](https://doi.org/10.1063/5.0045561). Associated [SISSO research repository](https://github.com/qq-shu/project_sisso).

When referencing this project, cite the [repository](https://github.com/Zain1024/steel-fatigue-strength-prediction) and the exact commit used, alongside the original research and dataset sources.

See [third-party attribution and reuse notices](THIRD_PARTY_NOTICES.md) for provenance and rights considerations. Public accessibility does not itself grant unrestricted redistribution rights. No new software license is asserted by this README.

---

<p align="center"><strong>Steel Fatigue Strength Prediction</strong> · Production and Industrial Engineering · Research prototype v1.0.0</p>
