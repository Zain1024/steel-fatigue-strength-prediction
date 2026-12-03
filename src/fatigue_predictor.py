"""
Standalone steel fatigue-strength prediction system.

Model: FC014, RBF-SVR
Target: rotating-bending fatigue strength at 10^7 cycles, MPa.

Research and educational use only.

This module loads the verified fitted model, validates
the 21 original inputs, assesses applicability, generates
predictions, and optionally explains individual predictions.

It does not fit, tune or modify the model.
"""

from pathlib import Path
from copy import deepcopy
from collections.abc import Mapping
from numbers import Real

import hashlib
import io
import json
import math
import platform
import importlib.metadata as metadata

import joblib
import numpy as np
import pandas as pd

from scipy.spatial.distance import cdist

from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.compose import TransformedTargetRegressor
from sklearn.svm import SVR
from sklearn.utils.validation import check_is_fitted

DEPLOYMENT_VERSION = 'deployment_v1'
RUNTIME_RELATIVE_PATH = 'data/deployment_runtime_v1.json'
EXPECTED_RUNTIME_SHA256 = 'b09c44077260adb9193a8e02d215248a09f3484ef28e809bbb130743cd9959c4'
EXPECTED_MODEL_SHA256 = 'bdc3b76badaaebc2dc2eec0993278ef257bdc1b090b2e5f1efa9e20cce62ab4f'
EXPECTED_CONFIGURATION_SHA256 = 'd87b16d36d3fae22348611ae18c0592d1ca31655b1653877b3f7be4a3ba2948c'
EXPECTED_FEATURES = ['C', 'Si', 'Mn', 'P', 'S', 'Ni', 'Cr', 'Cu', 'Mo', 'NT', 'THT', 'THt', 'THQCr', 'CT', 'Ct', 'DT', 'Dt', 'QmT', 'TT', 'Tt', 'TCr']
EXPECTED_HYPERPARAMETERS = {'C': 10.0, 'epsilon': 0.025, 'gamma': 0.01}


def validate_prediction_inputs(
    input_values,
    schema_state,
    validation_policy,
    conditional_reference,
    issue_definitions
):

    """
    Validate one complete set of fatigue-strength inputs.

    Returns a structured result containing:

    - valid
    - errors
    - warnings
    - validated_inputs
    - treatment_regime
    - recorded_composition_total

    This function never fits a model, modifies an input
    value, or generates a prediction.
    """

    result = {

        "valid": False,

        "errors": [],

        "warnings": [],

        "validated_inputs": None,

        "treatment_regime": None,

        "recorded_composition_total": None
    }

    def add_issue(code, feature=None, message=None):

        definition = issue_definitions[code]

        issue = {

            "code": code,

            "severity": definition["Severity"],

            "feature": feature,

            "message": (

                message

                if message is not None

                else definition["Description"]
            )
        }

        if definition["Severity"] == "ERROR":

            result["errors"].append(issue)

        else:

            result["warnings"].append(issue)


    # --------------------------------------------------------
    # 5A. Validate input container
    # --------------------------------------------------------

    if not isinstance(input_values, Mapping):

        add_issue("INVALID_INPUT_CONTAINER")

        return result

    expected_features = list(
        schema_state["feature_order"]
    )

    expected_feature_set = set(
        expected_features
    )

    provided_feature_set = set(
        input_values.keys()
    )


    # --------------------------------------------------------
    # 5B. Validate required and unexpected features
    # --------------------------------------------------------

    for feature in expected_features:

        if feature not in provided_feature_set:

            add_issue(

                "MISSING_FEATURE",

                feature,

                f"Required feature '{feature}' is missing."
            )

    unknown_features = (

        provided_feature_set

        - expected_feature_set
    )

    for feature in sorted(
        unknown_features,
        key=str
    ):

        add_issue(

            "UNKNOWN_FEATURE",

            str(feature),

            f"Unexpected feature: {feature!s}."
        )


    # --------------------------------------------------------
    # 5C. Validate individual numeric values
    # --------------------------------------------------------

    ordered_values = {}

    for feature in expected_features:

        if feature not in input_values:

            continue

        original_value = input_values[feature]

        if (

            isinstance(
                original_value,
                (bool, np.bool_)
            )

            or not isinstance(
                original_value,
                Real
            )
        ):

            add_issue(
                "INVALID_NUMERIC_TYPE",
                feature
            )

            continue

        try:

            value = float(original_value)

        except (ValueError, TypeError, OverflowError):

            add_issue(
                "NUMERIC_MAGNITUDE_EXCEEDED",
                feature
            )

            continue

        if not math.isfinite(value):

            add_issue(
                "NONFINITE_VALUE",
                feature
            )

            continue

        if abs(value) > validation_policy[
            "maximum_absolute_numeric_value"
        ]:

            add_issue(
                "NUMERIC_MAGNITUDE_EXCEEDED",
                feature
            )

            continue

        feature_type = schema_state[
            "feature_types"
        ][feature]

        if feature_type == "composition":

            if value < 0:

                add_issue(
                    "NEGATIVE_COMPOSITION",
                    feature
                )

            elif value > validation_policy[
                "maximum_individual_composition"
            ]:

                add_issue(
                    "COMPOSITION_ABOVE_100",
                    feature
                )

        elif feature_type == "duration":

            if value < 0:

                add_issue(
                    "NEGATIVE_DURATION",
                    feature
                )

        elif feature_type == "cooling_rate":

            if value < 0:

                add_issue(
                    "NEGATIVE_COOLING_RATE",
                    feature
                )

        elif feature_type == "temperature":

            if value < validation_policy[
                "minimum_temperature_celsius"
            ]:

                add_issue(
                    "TEMPERATURE_BELOW_ABSOLUTE_ZERO",
                    feature
                )

        ordered_values[feature] = value

    if result["errors"]:

        return result


    # --------------------------------------------------------
    # 5D. Verify total recorded composition
    # --------------------------------------------------------

    composition_total = math.fsum(

        ordered_values[feature]

        for feature in schema_state[
            "composition_features"
        ]
    )

    result[
        "recorded_composition_total"
    ] = composition_total

    if composition_total > (

        validation_policy[
            "maximum_recorded_composition_total"
        ]

        + validation_policy[
            "composition_sum_tolerance"
        ]
    ):

        add_issue(

            "COMPOSITION_TOTAL_ABOVE_100",

            "Chemical composition"

        )

        return result


    # --------------------------------------------------------
    # 5E. Classify the treatment regime
    # --------------------------------------------------------

    activation_pattern = tuple(

        ordered_values[feature] > 0

        for feature in schema_state[
            "regime_duration_order"
        ]
    )

    regime_mapping = {

        tuple(record["activation_pattern"]):

            record["treatment_regime"]

        for record in schema_state[
            "regime_patterns"
        ]
    }

    regime = regime_mapping.get(

        activation_pattern,

        schema_state["unsupported_regime_label"]
    )

    result["treatment_regime"] = regime

    if regime == schema_state[
        "unsupported_regime_label"
    ]:

        add_issue(

            "UNREPRESENTED_REGIME",

            "Treatment regime"
        )

    else:

        regime_group_counts = {

            record["Treatment Regime"]:

                int(
                    record[
                        "Development Composition Groups"
                    ]
                )

            for record in schema_state[
                "regime_support"
            ]
        }

        group_count = regime_group_counts[regime]

        if group_count < validation_policy[
            "minimum_regime_groups_for_nonlimited_support"
        ]:

            add_issue(

                "LIMITED_REGIME_SUPPORT",

                "Treatment regime",

                f"{regime} is supported by only "
                f"{group_count} development composition groups."
            )


    # --------------------------------------------------------
    # 5F. Validate inactive-treatment recording
    # --------------------------------------------------------

    tolerance = validation_policy[
        "recording_convention_tolerance"
    ]

    for record in conditional_reference:

        duration_feature = record[
            "duration_feature"
        ]

        relevant_features = record[
            "recording_features"
        ]

        duration = ordered_values[
            duration_feature
        ]

        if duration == 0:

            recorded_values = [

                ordered_values[feature]

                for feature in relevant_features
            ]

            matching_observed_combination = any(

                all(

                    math.isclose(

                        supplied,

                        observed,

                        rel_tol=0.0,

                        abs_tol=tolerance
                    )

                    for supplied, observed in zip(

                        recorded_values,

                        observed_combination
                    )
                )

                for observed_combination in record[
                    "inactive_combinations"
                ]
            )

            if not matching_observed_combination:

                add_issue(

                    "INACTIVE_RECORDING_MISMATCH",

                    duration_feature,

                    f"{record['treatment']} has zero duration, "
                    "but its recording differs from the "
                    "observed inactive-treatment conventions."
                )


        # ----------------------------------------------------
        # 5G. Verify active-treatment recording
        # ----------------------------------------------------

        else:

            for feature in relevant_features:

                value = ordered_values[feature]

                active_range = record[
                    "active_ranges"
                ][feature]

                lower = active_range["minimum"]

                upper = active_range["maximum"]

                if (

                    value < lower - tolerance

                    or value > upper + tolerance
                ):

                    add_issue(

                        "ACTIVE_RECORDING_MISMATCH",

                        feature,

                        f"{record['treatment']} is active, "
                        f"but {feature} lies outside its "
                        "observed active-treatment range."
                    )


    # --------------------------------------------------------
    # 5H. Return validated input values
    # --------------------------------------------------------

    assert list(ordered_values) == expected_features

    result["validated_inputs"] = ordered_values

    result["valid"] = True

    return result

def classify_domain_category(
    distance_flag,
    range_flag
):

    if distance_flag and range_flag:

        return "Both flagged"

    if distance_flag:

        return "Distance flagged only"

    if range_flag:

        return "Range flagged only"

    return "Within reference"

def assess_prediction_domain(

    validated_inputs,

    domain_state,

    exclude_group=None
):

    """
    Assess previously validated numerical inputs.

    exclude_group is intended only for known-group
    internal reference verification.

    Normal deployment inference uses all development
    reference observations.
    """

    feature_order = list(
        domain_state["feature_order"]
    )

    if set(validated_inputs) != set(feature_order):

        raise ValueError(
            "Applicability input feature schema mismatch."
        )

    query = np.asarray(

        [

            validated_inputs[feature]

            for feature in feature_order
        ],

        dtype=float
    )

    reference = np.asarray(

        domain_state["reference_values"],

        dtype=float
    )

    reference_groups = np.asarray(

        domain_state["reference_groups"],

        dtype=int
    )

    reference_row_ids = np.asarray(

        domain_state["reference_row_ids"],

        dtype=int
    )

    minimum = np.asarray(
        domain_state["minimum"],
        dtype=float
    )

    maximum = np.asarray(
        domain_state["maximum"],
        dtype=float
    )

    mean = np.asarray(
        domain_state["mean"],
        dtype=float
    )

    sd = np.asarray(
        domain_state["sd"],
        dtype=float
    )

    active_mask = np.asarray(
        domain_state["active_mask"],
        dtype=bool
    )

    tolerance = np.asarray(
        domain_state["range_tolerance"],
        dtype=float
    )

    threshold = float(
        domain_state["distance_threshold"]
    )

    if not np.isfinite(query).all():

        raise ValueError(
            "Applicability inputs must be finite."
        )

    assert reference.shape[1] == len(feature_order)

    assert active_mask.any()

    assert (sd[active_mask] > 0).all()

    assert threshold > 0


    # --------------------------------------------------------
    # 10A. Standardized nearest-reference distance
    # --------------------------------------------------------

    standardized_query = (

        query[active_mask]

        - mean[active_mask]

    ) / sd[active_mask]

    standardized_reference = (

        reference[:, active_mask]

        - mean[active_mask]

    ) / sd[active_mask]

    distances = cdist(

        standardized_query.reshape(1, -1),

        standardized_reference,

        metric="euclidean"
    ).ravel()

    if exclude_group is not None:

        distances[

            reference_groups == exclude_group

        ] = np.inf

    if not np.isfinite(distances).any():

        raise ValueError(

            "No eligible applicability "
            "reference neighbour is available."
        )

    nearest_position = int(
        np.argmin(distances)
    )

    nearest_distance = float(
        distances[nearest_position]
    )

    distance_ratio = (
        nearest_distance / threshold
    )

    distance_flag = bool(

        nearest_distance > threshold
    )


    # --------------------------------------------------------
    # 10B. Feature-range checks
    # --------------------------------------------------------

    below_range = (

        query < minimum - tolerance
    )

    above_range = (

        query > maximum + tolerance
    )

    outside_range_mask = (

        below_range | above_range
    )

    range_flag = bool(
        outside_range_mask.any()
    )

    outside_range_features = []

    range_violations = []

    for position, feature in enumerate(
        feature_order
    ):

        if not outside_range_mask[position]:

            continue

        outside_range_features.append(
            feature
        )

        range_violations.append({

            "feature": feature,

            "supplied_value":

                float(query[position]),

            "development_minimum":

                float(minimum[position]),

            "development_maximum":

                float(maximum[position]),

            "direction": (

                "below"

                if below_range[position]

                else "above"
            )
        })


    # --------------------------------------------------------
    # 10C. Domain category and warnings
    # --------------------------------------------------------

    category = classify_domain_category(

        distance_flag,

        range_flag
    )

    domain_warnings = []

    if distance_flag:

        domain_warnings.append({

            "code": "DOMAIN_DISTANCE_FLAG",

            "severity": "WARNING",

            "feature": None,

            "message": (

                "Nearest-development distance "
                "exceeds the frozen reference threshold."
            )
        })

    for violation in range_violations:

        domain_warnings.append({

            "code": "DOMAIN_RANGE_FLAG",

            "severity": "WARNING",

            "feature": violation["feature"],

            "message": (

                f"{violation['feature']} is "

                f"{violation['direction']} "

                "its observed development range."
            )
        })

    return {

        "assessed": True,

        "domain_category": category,

        "domain_description":

            domain_state[
                "category_descriptions"
            ][category],

        "within_reference":

            category == "Within reference",

        "nearest_reference_row_id":

            int(reference_row_ids[nearest_position]),

        "nearest_reference_group":

            int(reference_groups[nearest_position]),

        "nearest_reference_distance":
            nearest_distance,

        "distance_threshold":
            threshold,

        "distance_threshold_ratio":
            float(distance_ratio),

        "distance_flag":
            distance_flag,

        "range_flag":
            range_flag,

        "outside_range_features":
            outside_range_features,

        "outside_range_feature_count":
            len(outside_range_features),

        "range_violations":
            range_violations,

        "warnings":
            domain_warnings,

        "excluded_reference_group": (

            None

            if exclude_group is None

            else int(exclude_group)
        ),

        "accuracy_guaranteed": False
    }

def predict_fatigue_strength(

    input_values,

    pipeline,

    schema_state,

    validation_state,

    domain_state,

    prediction_policy,

    prediction_issue_definitions
):

    """
    Generate a fatigue-strength prediction using an
    already-fitted, verified prediction pipeline.

    No training or model modification is performed.

    The complete fitted pipeline handles input
    standardization and target inverse transformation.
    """

    result = {

        "prediction_generated": False,

        "prediction_status": "rejected",

        "prediction_mpa": None,

        "model_invoked": False,

        "target":
            prediction_policy["target_description"],

        "target_unit":
            prediction_policy["target_unit"],

        "target_cycles":
            prediction_policy["target_cycles"],

        "model": {

            "candidate_id":

                prediction_policy[
                    "selected_candidate_id"
                ],

            "algorithm":
                prediction_policy["algorithm"],

            "configuration":
                prediction_policy["configuration"],

            "hyperparameters":

                deepcopy(
                    prediction_policy["hyperparameters"]
                ),

            "pipeline_sha256":

                prediction_policy["pipeline_sha256"]
        },

        "validated_inputs": None,

        "treatment_regime": None,

        "recorded_composition_total": None,

        "validation": None,

        "applicability": None,

        "errors": [],

        "warnings": [],

        "individual_prediction_interval_mpa": None,

        "prediction_accuracy_guaranteed": False,

        "requires_experimental_validation_for_engineering_use":
            True,

        "intended_use":
            prediction_policy["intended_use"]
    }


    def add_prediction_error(code):

        definition = prediction_issue_definitions[
            code
        ]

        result["errors"].append({

            "code": code,

            "severity": definition["Severity"],

            "feature": None,

            "message": definition["Description"]
        })

        result["prediction_status"] = (
            "prediction_failed"
        )


    # --------------------------------------------------------
    # 4A. Validate all supplied inputs
    # --------------------------------------------------------

    validation = validate_prediction_inputs(

        input_values=input_values,

        schema_state=schema_state,

        validation_policy=

            validation_state["validation_policy"],

        conditional_reference=

            validation_state["conditional_reference"],

        issue_definitions=

            validation_state["issue_definitions"]
    )

    result["validation"] = validation

    result["errors"] = deepcopy(
        validation["errors"]
    )

    result["warnings"] = deepcopy(
        validation["warnings"]
    )

    result["treatment_regime"] = validation[
        "treatment_regime"
    ]

    result["recorded_composition_total"] = validation[
        "recorded_composition_total"
    ]

    # Invalid inputs must never reach the model.

    if not validation["valid"]:

        return result

    validated_inputs = validation[
        "validated_inputs"
    ]

    result["validated_inputs"] = deepcopy(
        validated_inputs
    )


    # --------------------------------------------------------
    # 4B. Assess applicability domain
    # --------------------------------------------------------

    applicability = assess_prediction_domain(

        validated_inputs=validated_inputs,

        domain_state=domain_state
    )

    result["applicability"] = applicability

    result["warnings"].extend(

        deepcopy(
            applicability["warnings"]
        )
    )


    # --------------------------------------------------------
    # 4C. Construct one correctly ordered model input
    # --------------------------------------------------------

    feature_order = list(

        prediction_policy["feature_order"]
    )

    assert feature_order == list(

        schema_state["feature_order"]
    )

    assert feature_order == list(

        pipeline.feature_names_in_
    )

    assert len(feature_order) == 21

    model_input = pd.DataFrame(

        [

            [
                validated_inputs[feature]

                for feature in feature_order
            ]
        ],

        columns=feature_order,

        dtype=float
    )

    assert model_input.shape == (1, 21)

    assert list(
        model_input.columns
    ) == feature_order

    assert np.isfinite(

        model_input.to_numpy(dtype=float)

    ).all()


    # --------------------------------------------------------
    # 4D. Execute the original fitted pipeline
    # --------------------------------------------------------

    # Do not scale the inputs manually.
    #
    # The fitted pipeline already contains:
    #
    # StandardScaler
    # -> TransformedTargetRegressor
    # -> fitted RBF-SVR.
    #
    # The pipeline output is already expressed in MPa.

    result["model_invoked"] = True

    try:

        raw_prediction = np.asarray(

            pipeline.predict(model_input),

            dtype=float
        )

    except (

        ValueError,

        TypeError,

        FloatingPointError,

        OverflowError
    ):

        add_prediction_error(
            "PREDICTION_EXECUTION_FAILURE"
        )

        return result


    # --------------------------------------------------------
    # 4E. Verify prediction shape and numerical validity
    # --------------------------------------------------------

    if raw_prediction.shape != (1,):

        add_prediction_error(
            "INVALID_PREDICTION_SHAPE"
        )

        return result

    prediction = float(
        raw_prediction[0]
    )

    if not math.isfinite(prediction):

        add_prediction_error(
            "NONFINITE_PREDICTION"
        )

        return result

    if prediction <= 0:

        add_prediction_error(
            "NONPOSITIVE_PREDICTION"
        )

        return result


    # --------------------------------------------------------
    # 4F. Return the original numerical prediction
    # --------------------------------------------------------

    result["prediction_mpa"] = prediction

    result["prediction_generated"] = True

    result["prediction_status"] = (

        "predicted_with_warnings"

        if result["warnings"]

        else "predicted"
    )

    return result

def explain_prediction(

    prediction_result,

    pipeline,

    explanation_state
):

    """
    Calculate approximate local Shapley-style feature
    contributions using deterministic feature replacement
    paths and a fixed development-only background.

    Each path starts at a background observation and
    ends at the supplied prediction input.

    The averaged contributions reconstruct the
    prediction relative to the background mean.

    This function does not train or modify the model.
    """

    result = {

        "explanation_generated": False,

        "explanation_status": "withheld",

        "reason": None,

        "method": explanation_state["method"],

        "base_value_mpa": None,

        "prediction_mpa":

            prediction_result.get("prediction_mpa"),

        "contribution_sum_mpa": None,

        "reconstructed_prediction_mpa": None,

        "additivity_residual_mpa": None,

        "feature_contributions": [],

        "model_evaluation_rows": 0,

        "model_invoked": False,

        "causal_interpretation_supported": False,

        "prediction_accuracy_guaranteed": False,

        "warnings":

            deepcopy(
                prediction_result.get("warnings", [])
            )
    }


    # --------------------------------------------------------
    # 6A. Verify explanation eligibility
    # --------------------------------------------------------

    if not prediction_result.get(
        "prediction_generated",
        False
    ):

        result["reason"] = (
            "No valid numerical prediction is available."
        )

        return result

    applicability = prediction_result.get(
        "applicability"
    )

    if applicability is None:

        result["reason"] = (
            "Applicability assessment is unavailable."
        )

        return result

    if applicability["domain_category"] != (
        "Within reference"
    ):

        result["reason"] = (
            "Local explanation withheld because the "
            "prediction input is applicability-flagged."
        )

        return result

    warning_codes = {

        issue["code"]

        for issue in
        prediction_result.get("warnings", [])
    }

    if "UNREPRESENTED_REGIME" in warning_codes:

        result["reason"] = (
            "Local explanation withheld because the "
            "treatment combination is unrepresented."
        )

        return result

    assert prediction_result["model"][
        "pipeline_sha256"
    ] == explanation_state["pipeline_sha256"]


    # --------------------------------------------------------
    # 6B. Verify ordered input features
    # --------------------------------------------------------

    feature_order = list(
        explanation_state["feature_order"]
    )

    feature_count = len(feature_order)

    assert list(
        pipeline.feature_names_in_
    ) == feature_order

    validated_inputs = prediction_result[
        "validated_inputs"
    ]

    assert set(validated_inputs) == set(
        feature_order
    )

    query = np.asarray([

        validated_inputs[feature]

        for feature in feature_order

    ], dtype=float)

    assert query.shape == (feature_count,)

    assert np.isfinite(query).all()

    background = explanation_state[
        "background"
    ]

    permutations = explanation_state[
        "permutations"
    ]

    expected_prediction = float(
        prediction_result["prediction_mpa"]
    )

    assert np.isfinite(expected_prediction)


    # --------------------------------------------------------
    # 6C. Construct deterministic replacement paths
    # --------------------------------------------------------

    path_count = (

        len(background)

        * len(permutations)
    )

    rows_per_path = feature_count + 1

    evaluation_rows = np.empty(

        (

            path_count * rows_per_path,

            feature_count
        ),

        dtype=float
    )

    path_metadata = []

    path_index = 0

    for background_index, record in enumerate(
        background
    ):

        background_values = np.asarray([

            record["inputs"][feature]

            for feature in feature_order

        ], dtype=float)

        assert np.isfinite(
            background_values
        ).all()

        for permutation in permutations:

            assert sorted(permutation) == (
                list(range(feature_count))
            )

            start = path_index * rows_per_path

            current = background_values.copy()

            evaluation_rows[start] = current

            for step, feature_position in (
                enumerate(
                    permutation,
                    start=1
                )
            ):

                current[feature_position] = (
                    query[feature_position]
                )

                evaluation_rows[start + step] = (
                    current
                )

            np.testing.assert_array_equal(

                evaluation_rows[
                    start + feature_count
                ],

                query
            )

            path_metadata.append({

                "background_index":

                    background_index,

                "permutation":

                    list(permutation)
            })

            path_index += 1

    assert path_index == path_count

    assert len(path_metadata) == path_count

    assert np.isfinite(evaluation_rows).all()


    # --------------------------------------------------------
    # 6D. Evaluate the original fitted model
    # --------------------------------------------------------

    evaluation_frame = pd.DataFrame(

        evaluation_rows,

        columns=feature_order,

        dtype=float
    )

    result["model_invoked"] = True

    result["model_evaluation_rows"] = len(
        evaluation_frame
    )

    predictions = np.asarray(

        pipeline.predict(
            evaluation_frame
        ),

        dtype=float
    )

    assert predictions.shape == (

        path_count * rows_per_path,
    )

    assert np.isfinite(predictions).all()

    path_predictions = predictions.reshape(

        path_count,

        rows_per_path
    )


    # --------------------------------------------------------
    # 6E. Calculate marginal feature contributions
    # --------------------------------------------------------

    contribution_matrix = np.zeros(

        (path_count, feature_count),

        dtype=float
    )

    for path_position, record in enumerate(
        path_metadata
    ):

        background_record = background[

            record["background_index"]
        ]

        expected_background_prediction = (
            background_record[
                "saved_prediction_mpa"
            ]
        )

        np.testing.assert_allclose(

            path_predictions[path_position, 0],

            expected_background_prediction,

            rtol=explanation_state["rtol"],

            atol=explanation_state["atol"]
        )

        np.testing.assert_allclose(

            path_predictions[path_position, -1],

            expected_prediction,

            rtol=explanation_state["rtol"],

            atol=explanation_state["atol"]
        )

        marginal_differences = np.diff(

            path_predictions[path_position]
        )

        contribution_matrix[

            path_position,

            record["permutation"]

        ] = marginal_differences

    assert np.isfinite(
        contribution_matrix
    ).all()


    # --------------------------------------------------------
    # 6F. Average all permutation-path contributions
    # --------------------------------------------------------

    mean_contributions = (

        contribution_matrix.mean(
            axis=0
        )
    )

    base_value = float(

        path_predictions[:, 0].mean()
    )

    contribution_sum = float(

        mean_contributions.sum()
    )

    reconstructed_prediction = (

        base_value + contribution_sum
    )

    residual = (

        expected_prediction

        - reconstructed_prediction
    )

    np.testing.assert_allclose(

        base_value,

        explanation_state["base_value_mpa"],

        rtol=explanation_state["rtol"],

        atol=explanation_state["atol"]
    )

    np.testing.assert_allclose(

        reconstructed_prediction,

        expected_prediction,

        rtol=explanation_state["rtol"],

        atol=explanation_state["atol"]
    )


    # --------------------------------------------------------
    # 6G. Rank signed feature contributions
    # --------------------------------------------------------

    feature_records = []

    for position, feature in enumerate(
        feature_order
    ):

        contribution = float(
            mean_contributions[position]
        )

        feature_records.append({

            "feature_order": position + 1,

            "feature": feature,

            "display_name":

                explanation_state[
                    "feature_labels"
                ][feature],

            "input_value":

                float(query[position]),

            "input_unit":

                explanation_state[
                    "feature_units"
                ][feature],

            "contribution_mpa":

                contribution,

            "absolute_contribution_mpa":

                abs(contribution),

            "direction": (

                "Positive"

                if contribution > 0

                else "Negative"

                if contribution < 0

                else "Zero"
            )
        })

    feature_records.sort(

        key=lambda record: (

            -record[
                "absolute_contribution_mpa"
            ],

            record["feature_order"]
        )
    )

    for rank, record in enumerate(

        feature_records,

        start=1
    ):

        record["importance_rank"] = rank

    assert len(feature_records) == (
        feature_count
    )


    # --------------------------------------------------------
    # 6H. Return the verified local explanation
    # --------------------------------------------------------

    result.update({

        "explanation_generated": True,

        "explanation_status": "explained",

        "reason": None,

        "base_value_mpa": base_value,

        "prediction_mpa": expected_prediction,

        "contribution_sum_mpa":

            contribution_sum,

        "reconstructed_prediction_mpa":

            reconstructed_prediction,

        "additivity_residual_mpa":

            residual,

        "feature_contributions":

            feature_records,

        "background_count":

            len(background),

        "permutation_count":

            len(permutations),

        "path_count":

            path_count,

        "background_description": (

            "Equal weighting of three representative "
            "development observations, one per "
            "represented treatment regime."
        ),

        "interpretation_limitation": (

            "Attributions are approximate, "
            "background-dependent descriptions of "
            "model behaviour. They do not establish "
            "causality or guarantee physical feasibility."
        )
    })

    return result

def _require(condition, message):
    if not condition:
        raise RuntimeError(message)


def _resolve_under_root(root, relative_path):
    root = Path(root).resolve()
    path = (root / relative_path).resolve()

    _require(
        path.is_relative_to(root),
        f"Path outside the project root: {relative_path}"
    )

    return path


def _read_verified_bytes(path, expected_sha256):
    path = Path(path)

    _require(
        path.is_file(),
        f"Required deployment artifact is missing: {path}"
    )

    content = path.read_bytes()
    actual_sha256 = hashlib.sha256(content).hexdigest()

    _require(
        actual_sha256 == expected_sha256,
        f"Deployment artifact fingerprint mismatch: {path}"
    )

    return content


def _verify_runtime_versions(runtime_versions):

    _require(
        platform.python_version() == runtime_versions["python"],
        "Python version differs from the frozen runtime."
    )

    for package, expected_version in runtime_versions.items():

        if package == "python":
            continue

        try:
            installed_version = metadata.version(package)

        except metadata.PackageNotFoundError as error:
            raise RuntimeError(
                f"Missing required runtime package: {package}"
            ) from error

        _require(
            installed_version == expected_version,
            (
                f"Runtime version mismatch for {package}: "
                f"expected {expected_version}, "
                f"installed {installed_version}."
            )
        )


def _verify_fitted_pipeline(pipeline):

    _require(
        isinstance(pipeline, Pipeline),
        "Unexpected fitted pipeline type."
    )

    check_is_fitted(pipeline)

    _require(
        list(pipeline.named_steps) == ["scaler", "model"],
        "Unexpected pipeline architecture."
    )

    _require(
        list(pipeline.feature_names_in_) == EXPECTED_FEATURES,
        "Frozen feature schema mismatch."
    )

    scaler = pipeline.named_steps["scaler"]
    target_regressor = pipeline.named_steps["model"]

    _require(
        isinstance(scaler, StandardScaler),
        "Unexpected input scaler type."
    )

    _require(
        isinstance(target_regressor, TransformedTargetRegressor),
        "Unexpected target regressor type."
    )

    check_is_fitted(scaler)
    check_is_fitted(target_regressor)

    target_scaler = target_regressor.transformer_
    svr = target_regressor.regressor_

    _require(
        isinstance(target_scaler, StandardScaler),
        "Unexpected target scaler type."
    )

    _require(
        isinstance(svr, SVR),
        "Unexpected fitted model type."
    )

    check_is_fitted(target_scaler)
    check_is_fitted(svr)

    _require(
        scaler.with_mean and scaler.with_std,
        "Unexpected input standardization policy."
    )

    _require(
        target_scaler.with_mean and target_scaler.with_std,
        "Unexpected target standardization policy."
    )

    _require(
        svr.kernel == "rbf",
        "Unexpected SVR kernel."
    )

    for parameter, expected_value in (
        EXPECTED_HYPERPARAMETERS.items()
    ):

        _require(
            getattr(svr, parameter) == expected_value,
            f"Frozen SVR parameter mismatch: {parameter}"
        )

    _require(
        float(svr._gamma) == EXPECTED_HYPERPARAMETERS["gamma"],
        "Effective RBF gamma mismatch."
    )

    _require(
        svr.support_vectors_.shape == (278, 21),
        "Unexpected fitted support-vector shape."
    )

    _require(
        svr.dual_coef_.shape == (1, 278),
        "Unexpected dual coefficient shape."
    )

    _require(
        pipeline.n_features_in_ == 21,
        "Unexpected fitted feature count."
    )

    return True


class FatiguePredictor:
    """
    Reusable interface around the verified fitted model.

    Invalid inputs are rejected.
    Applicability or treatment-support warnings are preserved.

    A numerical prediction must not be interpreted as
    an engineering safety certification.
    """

    def __init__(self, pipeline, runtime_state):

        self._pipeline = pipeline

        self._runtime = deepcopy(runtime_state)

    def get_schema(self):

        return deepcopy(
            self._runtime["input_schema"]
        )

    def get_examples(self):

        return deepcopy(
            self._runtime["representative_examples"]
        )

    def get_official_performance(self):

        return deepcopy(
            self._runtime[
                "official_frozen_holdout_performance"
            ]
        )

    def get_model_information(self):

        return {
            "deployment_version": (
                self._runtime["deployment_version"]
            ),
            "candidate_id": self._runtime["candidate_id"],
            "algorithm": self._runtime["algorithm"],
            "configuration": self._runtime["configuration"],
            "feature_order": deepcopy(
                self._runtime["feature_order"]
            ),
            "hyperparameters": deepcopy(
                self._runtime["hyperparameters"]
            ),
            "target": self._runtime["target"],
            "target_unit": self._runtime["target_unit"],
            "target_cycles": self._runtime["target_cycles"],
            "training_observations": 350,
            "training_composition_groups": 124,
            "pipeline_sha256": self._runtime["model_sha256"],
            "intended_use": self._runtime["intended_use"],
            "prediction_accuracy_guaranteed": False,
            "certified_engineering_design_tool": False
        }

    def validate(self, input_values):

        validation_state = self._runtime[
            "validation_state"
        ]

        return validate_prediction_inputs(
            input_values=input_values,
            schema_state=self._runtime["input_schema"],
            validation_policy=validation_state[
                "validation_policy"
            ],
            conditional_reference=validation_state[
                "conditional_reference"
            ],
            issue_definitions=validation_state[
                "issue_definitions"
            ]
        )

    def assess(self, input_values):

        validation = self.validate(
            input_values
        )

        if not validation["valid"]:

            return {
                "assessed": False,
                "validation": validation,
                "domain": None
            }

        domain = assess_prediction_domain(
            validated_inputs=validation["validated_inputs"],
            domain_state=self._runtime["domain_reference"]
        )

        return {
            "assessed": True,
            "validation": validation,
            "domain": domain
        }

    def predict(self, input_values):

        return predict_fatigue_strength(
            input_values=input_values,
            pipeline=self._pipeline,
            schema_state=self._runtime["input_schema"],
            validation_state=self._runtime["validation_state"],
            domain_state=self._runtime["domain_reference"],
            prediction_policy=self._runtime[
                "prediction_policy"
            ],
            prediction_issue_definitions=self._runtime[
                "prediction_issue_definitions"
            ]
        )

    def explain(self, prediction_result):

        return explain_prediction(
            prediction_result=prediction_result,
            pipeline=self._pipeline,
            explanation_state=self._runtime[
                "explanation_reference"
            ]
        )

    def predict_with_explanation(self, input_values):

        prediction_result = self.predict(
            input_values
        )

        explanation_result = self.explain(
            prediction_result
        )

        return {
            "prediction": prediction_result,
            "explanation": explanation_result
        }


def load_predictor(project_root=None):
    """
    Load the pinned deployment model and runtime state.

    The model artifact is deserialized only after its
    exact SHA256 fingerprint and software versions
    have been verified.

    Only the original trusted project model is supported.
    """

    if not __debug__:
        raise RuntimeError(
            "Optimized Python mode is unsupported because "
            "it disables deployment verification assertions."
        )

    if project_root is None:

        project_root = Path(
            __file__
        ).resolve().parents[1]

    project_root = Path(
        project_root
    ).resolve()

    runtime_path = _resolve_under_root(
        project_root,
        RUNTIME_RELATIVE_PATH
    )

    runtime_bytes = _read_verified_bytes(
        runtime_path,
        EXPECTED_RUNTIME_SHA256
    )

    runtime_state = json.loads(
        runtime_bytes.decode("utf-8")
    )

    _require(
        runtime_state["schema_version"] == 1,
        "Unsupported deployment runtime schema."
    )

    _require(
        runtime_state["deployment_version"] == DEPLOYMENT_VERSION,
        "Unexpected deployment version."
    )

    _require(
        runtime_state["candidate_id"] == "FC014",
        "Unexpected candidate configuration."
    )

    _require(
        runtime_state["feature_order"] == EXPECTED_FEATURES,
        "Deployment feature order mismatch."
    )

    _require(
        runtime_state["hyperparameters"] == EXPECTED_HYPERPARAMETERS,
        "Deployment hyperparameter mismatch."
    )

    _require(
        runtime_state["model_sha256"] == EXPECTED_MODEL_SHA256,
        "Deployment model fingerprint mismatch."
    )

    _require(
        runtime_state["final_configuration_sha256"]
        == EXPECTED_CONFIGURATION_SHA256,
        "Deployment configuration fingerprint mismatch."
    )

    _verify_runtime_versions(
        runtime_state["runtime_versions"]
    )

    config_path = _resolve_under_root(
        project_root,
        runtime_state[
            "final_configuration_relative_path"
        ]
    )

    config_bytes = _read_verified_bytes(
        config_path,
        EXPECTED_CONFIGURATION_SHA256
    )

    frozen_config = json.loads(
        config_bytes.decode("utf-8")
    )

    _require(
        frozen_config["selected_candidate_id"] == "FC014",
        "Frozen configuration candidate mismatch."
    )

    _require(
        frozen_config["selected_features"] == EXPECTED_FEATURES,
        "Frozen configuration feature mismatch."
    )

    _require(
        frozen_config["selected_hyperparameters"]
        == EXPECTED_HYPERPARAMETERS,
        "Frozen configuration hyperparameter mismatch."
    )

    _require(
        frozen_config["pipeline_file"]
        == runtime_state["model_relative_path"],
        "Frozen model location mismatch."
    )

    _require(
        frozen_config["pipeline_file_sha256"]
        == EXPECTED_MODEL_SHA256,
        "Frozen model digest mismatch."
    )

    model_path = _resolve_under_root(
        project_root,
        runtime_state["model_relative_path"]
    )

    # Deserialize the exact bytes whose fingerprint
    # was already verified.

    model_bytes = _read_verified_bytes(
        model_path,
        EXPECTED_MODEL_SHA256
    )

    bundle = joblib.load(
        io.BytesIO(model_bytes)
    )

    _require(
        isinstance(bundle, dict),
        "Unexpected model bundle structure."
    )

    _require(
        bundle["holdout_used"] is False,
        "Unexpected training provenance."
    )

    _require(
        bundle["official_model_fits"] == 1,
        "Unexpected fitted-model metadata."
    )

    _require(
        len(bundle["development_row_ids"]) == 350,
        "Unexpected fitted development observation count."
    )

    pipeline = bundle[
        runtime_state["model_object_key"]
    ]

    _verify_fitted_pipeline(pipeline)

    return FatiguePredictor(
        pipeline=pipeline,
        runtime_state=runtime_state
    )
