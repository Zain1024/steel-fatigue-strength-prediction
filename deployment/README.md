# Steel Fatigue Strength Predictor

## Deployment version

- Deployment: deployment_v1
- Export: deployment_export_v1
- Selected configuration: FC014
- Selected algorithm: RBF-SVR
- Original input features: 21
- Derived descriptors: 0
- Development observations: 350
- Development composition groups: 124

## Predicted property

Rotating-bending fatigue strength at 10^7 cycles, in MPa.

## Required project artifacts

Keep these paths relative to the project root:

- `src/fatigue_predictor.py`
- `data/deployment_runtime_v1.json`
- `models/final_svr_pipeline.joblib`
- `data/final_model_selection_config.json`

The model is the frozen fitted pipeline selected and
evaluated in Notebook 10. It is not retrained during inference.

Use Python 3.12.10 with the
package versions listed in `deployment/requirements-runtime.txt`.

## Usage

From the project root:

```python
from src.fatigue_predictor import load_predictor

predictor = load_predictor()

examples = predictor.get_examples()

inputs = examples["TH + T"]["inputs"]

prediction = predictor.predict(inputs)

print(prediction["prediction_mpa"])

explanation = predictor.explain(prediction)
```

## Available predictor methods

- `get_schema()`: feature order, names, units and input conventions.
- `get_examples()`: three genuine development reference examples.
- `get_model_information()`: frozen model metadata.
- `get_official_performance()`: previously frozen holdout metrics.
- `validate(inputs)`: structured input validation.
- `assess(inputs)`: applicability-domain assessment.
- `predict(inputs)`: structured fatigue-strength prediction.
- `explain(prediction)`: eligible local feature attributions.
- `predict_with_explanation(inputs)`: combined output.

## Input validation

A complete mapping of the 21 original input features is required.

Missing features, unexpected features, invalid numerical types,
nonfinite values and prohibited numerical values are rejected.

There is no automatic imputation, unit conversion, clipping,
feature replacement or derived-descriptor calculation.

Use the feature definitions, working units, and treatment-recording
conventions supplied by `get_schema()`.

Published unit ambiguities are documented in the frozen schema.

## Applicability domain

The applicability assessment is based exclusively on the
350 development observations and frozen distance threshold.

A flagged prediction is reported with explicit warnings.
Reference membership does not guarantee accuracy.

The available development support differs substantially
between treatment regimes.

## Local explainability

Local contributions use a deterministic permutation-based
Shapley approximation with three equally weighted development
reference examples and 32 feature permutations.

These are model-relative, background-dependent attributions.
They are not experimentally established causal effects.

Explanations are withheld when predictions are rejected,
applicability-flagged or associated with unrepresented
treatment combinations.

## Official evaluation

The complete revised holdout contains 87 observations
from 31 composition groups. Twelve observations from three
composition groups were previously exposed during EDA.

The retained original holdout contains 75 observations
from 28 composition groups.

The complete revised holdout must not be described as
a wholly untouched external validation dataset.

The official holdout results are loaded from the existing
frozen Notebook 10 evaluation, rather than recomputed.

## Important limitations

This is a research and educational prediction tool.

It does not guarantee predictive accuracy, establish
physical feasibility, supply a calibrated individual
prediction interval or certify engineering safety.

Experimental validation is necessary before engineering use.

## Independent smoke test

From the project root, using the frozen Python environment:

```bash
python -B deployment/smoke_test.py
```

The test verifies the deployment export fingerprints,
loads the trusted frozen model, reproduces representative
predictions and explanations, and checks input rejection
and applicability warning behaviour.

No model retraining is performed.

## Integrity

The original fitted model and final configuration must
retain their recorded SHA256 fingerprints.

Do not replace the model with an untrusted serialized file.

Deployment evidence is available under `results/deployment/`.
