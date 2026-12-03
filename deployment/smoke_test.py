"""
Independently verify the standalone fatigue predictor.

Run this script with the frozen Python environment.
No notebook state is used.
"""

from pathlib import Path
from copy import deepcopy

import hashlib
import importlib.util
import json
import math
import sys


ROOT = Path(
    __file__
).resolve().parents[1]


def verified_path(relative_path):

    path = (ROOT / relative_path).resolve()

    assert path.is_relative_to(ROOT)

    return path


def file_sha256(path):

    return hashlib.sha256(
        Path(path).read_bytes()
    ).hexdigest()


def assert_equivalent(observed, expected, location="result"):

    if isinstance(expected, bool):

        assert observed is expected, location

    elif isinstance(expected, float):

        assert not isinstance(observed, bool), location

        assert isinstance(
            observed, (float, int)
        ), location

        assert math.isclose(
            observed,
            expected,
            rel_tol=1e-10,
            abs_tol=1e-8
        ), location

    elif isinstance(expected, dict):

        assert isinstance(observed, dict), location

        assert set(observed) == set(expected), location

        for key in expected:

            assert_equivalent(
                observed[key],
                expected[key],
                f"{location}.{key}"
            )

    elif isinstance(expected, list):

        assert isinstance(observed, list), location

        assert len(observed) == len(expected), location

        for position, (a, b) in enumerate(
            zip(observed, expected)
        ):

            assert_equivalent(
                a,
                b,
                f"{location}[{position}]"
            )

    else:

        assert observed == expected, location


class SmokePredictionTracker:

    def __init__(self, pipeline):

        self.pipeline = pipeline

        self.feature_names_in_ = (
            pipeline.feature_names_in_
        )

        self.calls = 0

        self.rows = 0

    def predict(self, frame):

        self.calls += 1

        self.rows += len(frame)

        return self.pipeline.predict(frame)


def main():

    manifest_path = verified_path(
        "results/deployment/"
        "deployment_export_manifest_v1.json"
    )

    manifest = json.loads(
        manifest_path.read_text(encoding="utf-8")
    )

    # Verify exported files before importing executable code.

    for relative_path, expected_sha256 in (
        manifest["artifact_sha256"].items()
    ):

        assert file_sha256(
            verified_path(relative_path)
        ) == expected_sha256, relative_path

    for relative_path, expected_sha256 in (
        manifest["required_original_artifacts"].items()
    ):

        assert file_sha256(
            verified_path(relative_path)
        ) == expected_sha256, relative_path

    source_path = verified_path(
        "src/fatigue_predictor.py"
    )

    spec = importlib.util.spec_from_file_location(
        "fatigue_predictor_standalone",
        source_path
    )

    assert spec is not None

    assert spec.loader is not None

    module = importlib.util.module_from_spec(spec)

    spec.loader.exec_module(module)

    predictor = module.load_predictor(ROOT)

    model_information = (
        predictor.get_model_information()
    )

    assert model_information["candidate_id"] == "FC014"

    assert model_information["algorithm"] == "RBF-SVR"

    assert len(
        model_information["feature_order"]
    ) == 21

    assert model_information["target_cycles"] == 10000000

    assert model_information["target_unit"] == "MPa"

    assert model_information[
        "certified_engineering_design_tool"
    ] is False

    assert len(
        predictor.get_official_performance()
    ) == 3

    tracker = SmokePredictionTracker(
        predictor._pipeline
    )

    predictor._pipeline = tracker

    evidence_path = verified_path(
        "results/deployment/"
        "deployment_evidence_v1.json"
    )

    evidence = json.loads(
        evidence_path.read_text(encoding="utf-8")
    )

    fixtures = evidence[
        "smoke_test_fixtures"
    ]

    examples = predictor.get_examples()

    assert len(examples) == 3

    representative_prediction_checks = 0

    representative_explanation_checks = 0

    explained_feature_checks = 0

    # --------------------------------------------
    # Representative prediction and explanation
    # --------------------------------------------

    for regime, example in examples.items():

        inputs = deepcopy(
            example["inputs"]
        )

        input_before = deepcopy(inputs)

        expected_prediction = fixtures[
            "representative_predictions"
        ][regime]

        expected_explanation = fixtures[
            "representative_explanations"
        ][regime]

        validation = predictor.validate(inputs)

        assert_equivalent(
            validation,
            expected_prediction["validation"]
        )

        domain = predictor.assess(inputs)

        assert domain["assessed"]

        assert_equivalent(
            domain["domain"],
            expected_prediction["applicability"]
        )

        calls_before = tracker.calls

        result = predictor.predict_with_explanation(
            inputs
        )

        assert_equivalent(
            result["prediction"],
            expected_prediction
        )

        assert_equivalent(
            result["explanation"],
            expected_explanation
        )

        assert tracker.calls - calls_before == 2

        assert inputs == input_before

        json.dumps(
            result,
            allow_nan=False
        )

        assert len(
            result["explanation"]["feature_contributions"]
        ) == 21

        representative_prediction_checks += 1

        representative_explanation_checks += 1

        explained_feature_checks += 21

    # --------------------------------------------
    # Invalid input rejection
    # --------------------------------------------

    invalid_negative = deepcopy(
        examples["TH + T"]["inputs"]
    )

    invalid_negative["C"] = -1.0

    missing_feature = deepcopy(
        examples["TH + T"]["inputs"]
    )

    del missing_feature["C"]

    invalid_cases = [
        (
            invalid_negative,
            "NEGATIVE_COMPOSITION"
        ),
        (
            missing_feature,
            "MISSING_FEATURE"
        )
    ]

    rejection_checks = 0

    withheld_checks = 0

    for inputs, expected_code in invalid_cases:

        calls_before = tracker.calls

        result = predictor.predict_with_explanation(
            inputs
        )

        prediction = result["prediction"]

        explanation = result["explanation"]

        assert not prediction["prediction_generated"]

        assert not prediction["model_invoked"]

        assert prediction["prediction_status"] == "rejected"

        assert prediction["prediction_mpa"] is None

        assert expected_code in {
            issue["code"]
            for issue in prediction["errors"]
        }

        assert not explanation["explanation_generated"]

        assert not explanation["model_invoked"]

        assert tracker.calls == calls_before

        rejection_checks += 1

        withheld_checks += 1

    # --------------------------------------------
    # Applicability and unsupported-regime checks
    # --------------------------------------------

    flagged_cases = [
        (
            fixtures["far_domain_inputs"],
            fixtures["far_domain_prediction"],
            "DOMAIN_RANGE_FLAG"
        ),
        (
            fixtures["unsupported_treatment_inputs"],
            fixtures["unsupported_treatment_prediction"],
            "UNREPRESENTED_REGIME"
        )
    ]

    flagged_prediction_checks = 0

    for inputs, expected, warning_code in flagged_cases:

        calls_before = tracker.calls

        result = predictor.predict_with_explanation(
            inputs
        )

        prediction = result["prediction"]

        explanation = result["explanation"]

        assert_equivalent(
            prediction,
            expected
        )

        assert prediction["prediction_status"] == (
            "predicted_with_warnings"
        )

        assert warning_code in {
            issue["code"]
            for issue in prediction["warnings"]
        }

        assert prediction["prediction_accuracy_guaranteed"] is False

        assert not explanation["explanation_generated"]

        assert explanation["explanation_status"] == "withheld"

        assert not explanation["model_invoked"]

        assert tracker.calls - calls_before == 1

        flagged_prediction_checks += 1

        withheld_checks += 1

    # --------------------------------------------
    # Runtime state isolation
    # --------------------------------------------

    schema_copy = predictor.get_schema()

    schema_copy["feature_order"].clear()

    assert len(
        predictor.get_schema()["feature_order"]
    ) == 21

    examples_copy = predictor.get_examples()

    examples_copy["TH + T"]["inputs"]["C"] = 999.0

    assert predictor.get_examples() == examples

    information_copy = (
        predictor.get_model_information()
    )

    information_copy["hyperparameters"]["C"] = 999.0

    assert (
        predictor.get_model_information()["hyperparameters"]["C"]
        == 10.0
    )

    assert representative_prediction_checks == 3

    assert representative_explanation_checks == 3

    assert explained_feature_checks == 63

    assert rejection_checks == 2

    assert flagged_prediction_checks == 2

    assert withheld_checks == 4

    assert tracker.calls == 8

    assert tracker.rows == 6341

    output = {
        "status": "PASS",
        "representative_prediction_checks": (
            representative_prediction_checks
        ),
        "representative_explanation_checks": (
            representative_explanation_checks
        ),
        "feature_contribution_checks": (
            explained_feature_checks
        ),
        "invalid_input_rejection_checks": rejection_checks,
        "flagged_prediction_checks": flagged_prediction_checks,
        "explanation_withholding_checks": withheld_checks,
        "runtime_state_isolation": True,
        "actual_model_predict_calls": tracker.calls,
        "actual_model_evaluation_rows": tracker.rows,
        "additional_model_fits": 0,
        "additional_official_holdout_predictions": 0
    }

    print(
        json.dumps(
            output,
            sort_keys=True,
            allow_nan=False
        )
    )


if __name__ == "__main__":

    if not __debug__:

        raise RuntimeError(
            "Optimized Python mode is unsupported."
        )

    main()
