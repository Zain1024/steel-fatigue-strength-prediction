
# ============================================================
# STEEL FATIGUE STRENGTH PREDICTOR
# STREAMLIT APPLICATION — VERSION 1
# ============================================================

from pathlib import Path

import hashlib
import importlib.util
import json

import pandas as pd
import streamlit as st


# ============================================================
# 1. APPLICATION CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Steel Fatigue Strength Predictor",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

PROJECT_ROOT = Path(__file__).resolve().parent

APP_VERSION = "1.0.0"

EXPECTED_FINAL_DEPLOYMENT_SHA256 = (
    "798da1e04e6ac7d0a35549798adfc8a8673"
    "bf5f3c71f02ff9fe27bfc425831f4"
)


# ============================================================
# 2. APPLICATION STYLING
# ============================================================

st.markdown(
    """
    <style>
        .block-container {
            padding-top: 2rem;
            padding-bottom: 3rem;
            max-width: 1400px;
        }

        div[data-testid="stMetric"] {
            border: 1px solid rgba(128, 128, 128, 0.25);
            border-radius: 12px;
            padding: 16px;
        }

        div[data-testid="stMetricValue"] {
            font-weight: 600;
        }

        div[data-testid="stForm"] {
            border-radius: 12px;
        }
    </style>
    """,
    unsafe_allow_html=True
)


# ============================================================
# 3. LOAD AND VERIFY THE FROZEN DEPLOYMENT
# ============================================================

def resolve_project_path(relative_path):

    path = (
        PROJECT_ROOT / relative_path
    ).resolve()

    if not path.is_relative_to(PROJECT_ROOT):

        raise RuntimeError(
            f"Invalid project path: {relative_path}"
        )

    return path


def verify_file(path, expected_sha256):

    if not path.is_file():

        raise FileNotFoundError(
            f"Missing required deployment file: {path}"
        )

    content = path.read_bytes()

    observed_sha256 = hashlib.sha256(
        content
    ).hexdigest()

    if observed_sha256 != expected_sha256:

        raise RuntimeError(
            f"Frozen artifact fingerprint mismatch: {path.name}"
        )

    return content


@st.cache_resource(show_spinner="Loading verified prediction model...")
def load_verified_application():

    final_config_path = resolve_project_path(
        "data/deployment_final_config.json"
    )

    config_bytes = verify_file(
        final_config_path,
        EXPECTED_FINAL_DEPLOYMENT_SHA256
    )

    configuration = json.loads(
        config_bytes.decode("utf-8")
    )

    if configuration.get(
        "verification_status"
    ) != "PASS":

        raise RuntimeError(
            "Final deployment verification has not passed."
        )

    if not configuration.get(
        "ready_for_streamlit_application_development"
    ):

        raise RuntimeError(
            "Deployment readiness has not been established."
        )

    module_information = configuration[
        "standalone_module"
    ]

    module_path = resolve_project_path(
        module_information["relative_path"]
    )

    verify_file(
        module_path,
        module_information["sha256"]
    )

    spec = importlib.util.spec_from_file_location(
        "steel_fatigue_predictor",
        module_path
    )

    if spec is None or spec.loader is None:

        raise RuntimeError(
            "Could not import the verified prediction module."
        )

    predictor_module = (
        importlib.util.module_from_spec(spec)
    )

    spec.loader.exec_module(
        predictor_module
    )

    predictor = predictor_module.load_predictor(
        PROJECT_ROOT
    )

    model_information = (
        predictor.get_model_information()
    )

    if model_information[
        "candidate_id"
    ] != "FC014":

        raise RuntimeError(
            "Unexpected prediction model configuration."
        )

    if model_information[
        "pipeline_sha256"
    ] != configuration["model_file"]["sha256"]:

        raise RuntimeError(
            "Loaded model fingerprint mismatch."
        )

    schema = predictor.get_schema()

    if len(schema["feature_order"]) != 21:

        raise RuntimeError(
            "Unexpected deployment feature count."
        )

    return predictor, configuration


try:

    predictor, final_configuration = (
        load_verified_application()
    )

except Exception as error:

    st.error(
        "The verified prediction system could not be loaded."
    )

    st.code(str(error))

    st.info(
        "Check the required model files and the frozen "
        "Python environment. Do not retrain or replace "
        "the official model."
    )

    st.stop()


# ============================================================
# 4. LOAD VERIFIED APPLICATION INFORMATION
# ============================================================

schema = predictor.get_schema()

examples = predictor.get_examples()

model_information = predictor.get_model_information()

official_performance = pd.DataFrame(
    predictor.get_official_performance()
)

feature_order = schema["feature_order"]

feature_labels = schema["feature_labels"]

feature_units = schema["feature_units"]

feature_notes = schema["feature_notes"]

feature_types = schema["feature_types"]

feature_schema_table = pd.DataFrame(
    schema["input_schema"]
)

feature_schema_lookup = {
    record["Feature"]: record
    for record in schema["input_schema"]
}

assert len(feature_order) == 21


# ============================================================
# 5. DEFINE SESSION-STATE UTILITIES
# ============================================================

def input_key(feature):

    return f"fatigue_input_{feature}"


def populate_example(regime):

    selected_inputs = examples[
        regime
    ]["inputs"]

    for feature in feature_order:

        st.session_state[
            input_key(feature)
        ] = repr(
            float(selected_inputs[feature])
        )

    st.session_state["input_source"] = (
        f"Development reference example: {regime}"
    )

    st.session_state["last_prediction_run"] = None


def load_selected_example():

    selected_regime = st.session_state[
        "selected_reference_example"
    ]

    populate_example(
        selected_regime
    )


def clear_all_inputs():

    for feature in feature_order:

        st.session_state[
            input_key(feature)
        ] = ""

    st.session_state["input_source"] = (
        "Manual input"
    )

    st.session_state["last_prediction_run"] = None


if "last_prediction_run" not in st.session_state:

    st.session_state[
        "last_prediction_run"
    ] = None


if "input_source" not in st.session_state:

    populate_example(
        "TH + T"
    )


# ============================================================
# 6. DEFINE INPUT AND DISPLAY UTILITIES
# ============================================================

def parse_numeric_input(raw_value):

    """
    Convert explicitly entered numeric text into a
    real numerical scalar.

    No unit conversion, imputation or clipping is applied.

    Invalid entries are forwarded to the frozen
    deployment validator for structured rejection.
    """

    stripped_value = str(
        raw_value
    ).strip()

    if stripped_value == "":

        return None

    try:

        return float(
            stripped_value
        )

    except (ValueError, OverflowError):

        return stripped_value


def render_feature_input(feature):

    feature_record = feature_schema_lookup[
        feature
    ]

    observed_minimum = float(
        feature_record["Observed Minimum"]
    )

    observed_maximum = float(
        feature_record["Observed Maximum"]
    )

    field_label = (
        f"{feature_labels[feature]} "
        f"({feature}) · {feature_units[feature]}"
    )

    help_text = (
        f"{feature_notes[feature]}\n\n"
        f"Observed development range: "
        f"{observed_minimum:g} to {observed_maximum:g} "
        f"{feature_units[feature]}."
    )

    st.text_input(
        label=field_label,
        key=input_key(feature),
        help=help_text
    )


def render_feature_group(features, columns=3):

    for offset in range(
        0,
        len(features),
        columns
    ):

        current_features = features[
            offset:offset + columns
        ]

        current_columns = st.columns(
            columns
        )

        for column, feature in zip(
            current_columns,
            current_features
        ):

            with column:

                render_feature_input(
                    feature
                )


def render_issues(issues, heading):

    if not issues:

        return

    st.markdown(
        f"#### {heading}"
    )

    issue_frame = pd.DataFrame(
        issues
    )

    desired_columns = [
        "severity",
        "code",
        "feature",
        "message"
    ]

    available_columns = [
        column
        for column in desired_columns
        if column in issue_frame.columns
    ]

    issue_frame = issue_frame[
        available_columns
    ].rename(
        columns={
            "severity": "Severity",
            "code": "Code",
            "feature": "Feature",
            "message": "Description"
        }
    )

    st.dataframe(
        issue_frame,
        hide_index=True,
        use_container_width=True
    )


# ============================================================
# 7. APPLICATION SIDEBAR
# ============================================================

with st.sidebar:

    st.title("Steel Fatigue")

    st.caption(
        f"Prediction System · v{APP_VERSION}"
    )

    st.success(
        "Verified frozen model loaded"
    )

    st.divider()

    st.markdown("### Reference examples")

    st.selectbox(
        "Choose a treatment regime",
        options=[
            "TH + T",
            "C + D + T",
            "None of four"
        ],
        key="selected_reference_example"
    )

    st.button(
        "Load reference example",
        on_click=load_selected_example,
        use_container_width=True
    )

    st.button(
        "Clear all inputs",
        on_click=clear_all_inputs,
        use_container_width=True
    )

    st.caption(
        "Reference examples are genuine observations "
        "from the development dataset."
    )

    st.divider()

    st.markdown("### Model information")

    st.write("**Algorithm:** RBF-SVR")

    st.write("**Configuration:** FC014")

    st.write("**Inputs:** 21")

    st.write("**Development observations:** 350")

    st.write("**Composition groups:** 124")

    st.write("**Target cycles:** 10⁷")

    st.divider()

    st.warning(
        "Research and educational use only. "
        "Experimental validation is required "
        "before engineering use."
    )


# ============================================================
# 8. MAIN APPLICATION HEADER
# ============================================================

st.title(
    "Steel Fatigue Strength Predictor"
)

st.markdown(
    "Machine learning-based prediction of rotating-bending "
    "fatigue strength at **10⁷ loading cycles**."
)

header_columns = st.columns(4)

with header_columns[0]:

    st.metric(
        "Selected model",
        "RBF-SVR"
    )

with header_columns[1]:

    st.metric(
        "Input features",
        21
    )

with header_columns[2]:

    st.metric(
        "Experimental observations",
        437
    )

with header_columns[3]:

    st.metric(
        "Holdout R²",
        "0.9505"
    )

st.caption(
    "Holdout statistics are loaded from the frozen "
    "Notebook 10 evaluation. No model training or "
    "holdout reevaluation occurs in this application."
)

st.divider()


# ============================================================
# 9. DEFINE APPLICATION TABS
# ============================================================

prediction_tab, performance_tab, guide_tab = (
    st.tabs([
        "Prediction",
        "Model performance",
        "Input guide"
    ])
)


# ============================================================
# 10. PREDICTION INPUT FORM
# ============================================================

with prediction_tab:

    st.header("Material and processing inputs")

    st.caption(
        st.session_state["input_source"]
    )

    st.info(
        "Enter all 21 required values using the working "
        "units shown. A zero treatment duration indicates "
        "inactivity under the dataset convention. "
        "Do not assume that other associated recording "
        "values must automatically be zero."
    )

    with st.form(
        "fatigue_prediction_form",
        clear_on_submit=False
    ):

        st.subheader("1. Chemical composition")

        st.caption(
            "Nine original composition parameters. "
            "Working unit: wt.%."
        )

        render_feature_group(
            schema["composition_features"],
            columns=3
        )

        st.divider()

        st.subheader("2. Heat-treatment parameters")

        st.markdown("#### Normalizing and quenching")

        render_feature_group(
            ["NT", "QmT"],
            columns=2
        )

        st.markdown("#### Through hardening")

        render_feature_group(
            ["THT", "THt", "THQCr"],
            columns=3
        )

        st.markdown("#### Carburization and diffusion")

        render_feature_group(
            ["CT", "Ct", "DT", "Dt"],
            columns=2
        )

        st.markdown("#### Tempering")

        render_feature_group(
            ["TT", "Tt", "TCr"],
            columns=3
        )

        st.divider()

        generate_explanation = st.checkbox(
            "Generate local feature explanation",
            value=True
        )

        submitted = st.form_submit_button(
            "Predict fatigue strength",
            type="primary",
            use_container_width=True
        )


    # --------------------------------------------------------
    # 11. EXECUTE THE FROZEN PREDICTION SYSTEM
    # --------------------------------------------------------

    if submitted:

        submitted_inputs = {
            feature: parse_numeric_input(
                st.session_state[
                    input_key(feature)
                ]
            )

            for feature in feature_order
        }

        explanation_result = None

        explanation_error = None

        try:

            with st.spinner(
                "Validating inputs and generating prediction..."
            ):

                prediction_result = predictor.predict(
                    submitted_inputs
                )

        except Exception as error:

            st.session_state[
                "last_prediction_run"
            ] = None

            st.error(
                "The prediction system encountered "
                "an unexpected execution error."
            )

            st.code(str(error))

        else:

            if generate_explanation:

                try:

                    with st.spinner(
                        "Calculating local feature contributions..."
                    ):

                        explanation_result = (
                            predictor.explain(
                                prediction_result
                            )
                        )

                except Exception as error:

                    explanation_error = str(error)

            st.session_state[
                "last_prediction_run"
            ] = {
                "prediction": prediction_result,
                "explanation": explanation_result,
                "explanation_error": explanation_error
            }


    # --------------------------------------------------------
    # 12. DISPLAY PREDICTION RESULTS
    # --------------------------------------------------------

    last_run = st.session_state[
        "last_prediction_run"
    ]

    if last_run is not None:

        result = last_run[
            "prediction"
        ]

        explanation = last_run[
            "explanation"
        ]

        st.divider()

        st.header("Prediction results")

        st.caption(
            "Results correspond to the last submitted inputs. "
            "Submit the form again after editing any value."
        )

        if not result[
            "prediction_generated"
        ]:

            st.error(
                "No numerical prediction was generated."
            )

            render_issues(
                result["errors"],
                "Input or prediction errors"
            )

            render_issues(
                result["warnings"],
                "Warnings"
            )

        else:

            if result[
                "prediction_status"
            ] == "predicted_with_warnings":

                st.warning(
                    "Prediction generated with reliability "
                    "or applicability warnings."
                )

            else:

                st.success(
                    "Prediction generated successfully."
                )

            result_columns = st.columns(3)

            with result_columns[0]:

                st.metric(
                    "Predicted fatigue strength",
                    f"{result['prediction_mpa']:.2f} MPa"
                )

            with result_columns[1]:

                st.metric(
                    "Treatment regime",
                    result["treatment_regime"]
                )

            with result_columns[2]:

                st.metric(
                    "Recorded composition total",
                    (
                        f"{result['recorded_composition_total']:.3f}"
                        " wt.%"
                    )
                )

            st.caption(
                "Predicted rotating-bending fatigue strength "
                "at 10⁷ loading cycles."
            )

            regime_definition = (
                schema["regime_definitions"].get(
                    result["treatment_regime"],
                    ""
                )
            )

            if regime_definition:

                st.caption(
                    regime_definition
                )


            # ------------------------------------------------
            # 13. APPLICABILITY-DOMAIN ASSESSMENT
            # ------------------------------------------------

            st.subheader(
                "Applicability-domain assessment"
            )

            applicability = result[
                "applicability"
            ]

            domain_category = applicability[
                "domain_category"
            ]

            if applicability[
                "within_reference"
            ]:

                st.success(
                    f"Domain classification: {domain_category}"
                )

            else:

                st.warning(
                    f"Domain classification: {domain_category}"
                )

            st.write(
                applicability["domain_description"]
            )

            domain_columns = st.columns(3)

            with domain_columns[0]:

                st.metric(
                    "Nearest reference distance",
                    (
                        f"{applicability['nearest_reference_distance']:.4f}"
                    )
                )

            with domain_columns[1]:

                st.metric(
                    "Reference threshold",
                    (
                        f"{applicability['distance_threshold']:.4f}"
                    )
                )

            with domain_columns[2]:

                st.metric(
                    "Distance / threshold",
                    (
                        f"{applicability['distance_threshold_ratio']:.4f}"
                    )
                )

            st.caption(
                "The threshold was established using "
                "development data only. Reference membership "
                "does not guarantee predictive accuracy."
            )

            if applicability[
                "range_violations"
            ]:

                st.markdown(
                    "#### Features outside development ranges"
                )

                range_frame = pd.DataFrame(
                    applicability["range_violations"]
                ).rename(
                    columns={
                        "feature": "Feature",
                        "supplied_value": "Supplied value",
                        "development_minimum": "Development minimum",
                        "development_maximum": "Development maximum",
                        "direction": "Violation"
                    }
                )

                st.dataframe(
                    range_frame,
                    hide_index=True,
                    use_container_width=True
                )

            render_issues(
                result["warnings"],
                "Prediction reliability warnings"
            )

            st.warning(
                "No calibrated individual prediction interval "
                "is available. This prediction is not an "
                "engineering safety certification."
            )


            # ------------------------------------------------
            # 14. LOCAL PREDICTION EXPLAINABILITY
            # ------------------------------------------------

            st.subheader(
                "Prediction-specific explainability"
            )

            if last_run["explanation_error"]:

                st.warning(
                    "The numerical prediction is available, "
                    "but the explanation could not be generated."
                )

                st.code(
                    last_run["explanation_error"]
                )

            elif explanation is None:

                st.info(
                    "Local explanation was not requested."
                )

            elif not explanation[
                "explanation_generated"
            ]:

                st.warning(
                    explanation["reason"]
                )

            else:

                explanation_columns = st.columns(3)

                with explanation_columns[0]:

                    st.metric(
                        "Reference baseline",
                        f"{explanation['base_value_mpa']:.2f} MPa"
                    )

                with explanation_columns[1]:

                    st.metric(
                        "Net feature contribution",
                        (
                            f"{explanation['contribution_sum_mpa']:+.2f}"
                            " MPa"
                        )
                    )

                with explanation_columns[2]:

                    st.metric(
                        "Reconstructed prediction",
                        (
                            f"{explanation['reconstructed_prediction_mpa']:.2f}"
                            " MPa"
                        )
                    )

                contribution_frame = pd.DataFrame(
                    explanation["feature_contributions"]
                )

                contribution_frame = (
                    contribution_frame.sort_values(
                        "importance_rank"
                    )
                )

                st.markdown(
                    "#### Ten largest absolute contributions"
                )

                chart_frame = (
                    contribution_frame.head(10)[
                        ["feature", "contribution_mpa"]
                    ].set_index("feature")
                )

                chart_frame.columns = [
                    "Contribution (MPa)"
                ]

                st.bar_chart(
                    chart_frame
                )

                st.caption(
                    "Positive contributions raise the model "
                    "prediction relative to the reference baseline. "
                    "Negative contributions lower it."
                )

                st.markdown(
                    "#### Complete feature contribution table"
                )

                display_contributions = (
                    contribution_frame[
                        [
                            "importance_rank",
                            "feature",
                            "display_name",
                            "input_value",
                            "input_unit",
                            "contribution_mpa",
                            "direction"
                        ]
                    ].rename(
                        columns={
                            "importance_rank": "Rank",
                            "feature": "Feature",
                            "display_name": "Description",
                            "input_value": "Input value",
                            "input_unit": "Unit",
                            "contribution_mpa": "Contribution (MPa)",
                            "direction": "Direction"
                        }
                    )
                )

                st.dataframe(
                    display_contributions,
                    hide_index=True,
                    use_container_width=True
                )

                st.caption(
                    explanation["method"]
                )

                st.info(
                    "The contributions are approximate, "
                    "background-dependent explanations of "
                    "model behaviour. They are not "
                    "experimentally established causal effects."
                )

                st.download_button(
                    label="Download feature contributions",
                    data=display_contributions.to_csv(
                        index=False
                    ).encode("utf-8"),
                    file_name="fatigue_feature_contributions.csv",
                    mime="text/csv"
                )


            # ------------------------------------------------
            # 15. DISPLAY SUBMITTED INPUT VALUES
            # ------------------------------------------------

            with st.expander(
                "View submitted and validated input values"
            ):

                input_records = [
                    {
                        "Feature": feature,
                        "Description": feature_labels[feature],
                        "Value": result[
                            "validated_inputs"
                        ][feature],
                        "Unit": feature_units[feature]
                    }

                    for feature in feature_order
                ]

                st.dataframe(
                    pd.DataFrame(input_records),
                    hide_index=True,
                    use_container_width=True
                )


        # ----------------------------------------------------
        # 16. DOWNLOAD STRUCTURED PREDICTION RESULT
        # ----------------------------------------------------

        st.download_button(
            label="Download complete prediction result (JSON)",

            data=json.dumps(
                last_run,
                indent=2,
                ensure_ascii=False,
                allow_nan=False
            ).encode("utf-8"),

            file_name="fatigue_prediction_result.json",

            mime="application/json",

            use_container_width=True
        )


# ============================================================
# 17. MODEL PERFORMANCE TAB
# ============================================================

with performance_tab:

    st.header(
        "Official frozen model performance"
    )

    complete_holdout = (
        official_performance.loc[
            official_performance[
                "Evaluation Scope"
            ].eq("Complete revised holdout")
        ].iloc[0]
    )

    retained_holdout = (
        official_performance.loc[
            official_performance[
                "Evaluation Scope"
            ].eq("Retained original holdout")
        ].iloc[0]
    )

    st.subheader(
        "Complete revised holdout"
    )

    performance_columns = st.columns(3)

    with performance_columns[0]:

        st.metric(
            "MAE",
            f"{complete_holdout['MAE']:.2f} MPa"
        )

    with performance_columns[1]:

        st.metric(
            "RMSE",
            f"{complete_holdout['RMSE']:.2f} MPa"
        )

    with performance_columns[2]:

        st.metric(
            "R²",
            f"{complete_holdout['R2']:.4f}"
        )

    st.caption(
        "87 observations across 31 held-out composition groups."
    )

    st.subheader(
        "Retained original holdout"
    )

    retained_columns = st.columns(3)

    with retained_columns[0]:

        st.metric(
            "MAE",
            f"{retained_holdout['MAE']:.2f} MPa"
        )

    with retained_columns[1]:

        st.metric(
            "RMSE",
            f"{retained_holdout['RMSE']:.2f} MPa"
        )

    with retained_columns[2]:

        st.metric(
            "R²",
            f"{retained_holdout['R2']:.4f}"
        )

    st.caption(
        "75 observations across 28 composition groups."
    )

    st.divider()

    st.subheader(
        "Performance by evaluation scope"
    )

    performance_display_columns = [
        "Evaluation Scope",
        "Observations",
        "Composition Groups",
        "MAE",
        "RMSE",
        "R2",
        "Group MAE",
        "Group RMSE"
    ]

    available_performance_columns = [
        column

        for column in performance_display_columns

        if column in official_performance.columns
    ]

    st.dataframe(
        official_performance[
            available_performance_columns
        ],
        hide_index=True,
        use_container_width=True
    )

    st.warning(
        "The complete revised holdout includes 12 observations "
        "from three composition groups previously exposed "
        "during exploratory data analysis. It must not be "
        "described as a wholly untouched external validation "
        "dataset."
    )

    st.subheader(
        "Deployment verification"
    )

    verification_columns = st.columns(3)

    with verification_columns[0]:

        st.metric(
            "Boundary tests passed",
            "589/589"
        )

    with verification_columns[1]:

        st.metric(
            "Prediction comparisons",
            "1400/1400"
        )

    with verification_columns[2]:

        st.metric(
            "Final protected artifacts",
            "2568"
        )

    st.caption(
        "These are software integrity and reproducibility "
        "verification results, not additional independent "
        "predictive performance estimates."
    )

    st.subheader(
        "Frozen model configuration"
    )

    model_configuration_frame = pd.DataFrame([
        {"Parameter": "Algorithm", "Value": "RBF-SVR"},
        {"Parameter": "Candidate", "Value": "FC014"},
        {
            "Parameter": "Feature configuration",
            "Value": "Composition and Heat Treatment"
        },
        {"Parameter": "Original input features", "Value": "21"},
        {"Parameter": "Derived descriptors", "Value": "0"},
        {"Parameter": "Kernel", "Value": "RBF"},
        {"Parameter": "C", "Value": "10.0"},
        {"Parameter": "Epsilon", "Value": "0.025"},
        {"Parameter": "Gamma", "Value": "0.01"},
        {"Parameter": "Support vectors", "Value": "278"},
        {"Parameter": "Input standardization", "Value": "Enabled"},
        {"Parameter": "Target standardization", "Value": "Enabled"}
    ])

    st.dataframe(
        model_configuration_frame,
        hide_index=True,
        use_container_width=True
    )

    st.subheader(
        "Scientific limitations"
    )

    st.markdown(
        """
        - The model is based on a limited experimental dataset.
        - Treatment-regime representation is imbalanced.
        - Previously EDA-exposed holdout rows require explicit disclosure.
        - Predictions outside development ranges may be unreliable.
        - Composition, duration and cooling-rate units include working interpretations.
        - Microstructural and other unrecorded material variables are unavailable.
        - Local feature contributions do not establish physical causality.
        - Independent external validation has not been established.
        - Experimental verification is required before engineering use.
        """
    )


# ============================================================
# 18. INPUT GUIDE TAB
# ============================================================

with guide_tab:

    st.header(
        "Input definitions and treatment conventions"
    )

    st.write(
        "The selected model requires all 21 original inputs, "
        "consisting of nine composition features and twelve "
        "heat-treatment features."
    )

    st.subheader(
        "Complete input schema"
    )

    guide_columns = [
        column

        for column in [
            "Feature Order",
            "Feature",
            "Observed Minimum",
            "Observed Maximum",
            "Observed Mean",
            "Observed SD"
        ]

        if column in feature_schema_table.columns
    ]

    guide_frame = feature_schema_table[
        guide_columns
    ].copy()

    guide_frame.insert(
        2,
        "Description",
        guide_frame["Feature"].map(
            feature_labels
        )
    )

    guide_frame.insert(
        3,
        "Working Unit",
        guide_frame["Feature"].map(
            feature_units
        )
    )

    st.dataframe(
        guide_frame,
        hide_index=True,
        use_container_width=True
    )

    st.caption(
        "Observed minimum and maximum values describe the "
        "development dataset. They are not universal physical "
        "or engineering limits."
    )

    st.subheader(
        "Working units and ambiguities"
    )

    unit_records = []

    for feature_type, information in (
        schema["unit_conventions"].items()
    ):

        unit_records.append({
            "Feature type": feature_type,
            "Unit": information["unit"],
            "Status": information.get("status", ""),
            "Notes": information.get(
                "limitation",
                information.get("description", "")
            )
        })

    st.dataframe(
        pd.DataFrame(unit_records),
        hide_index=True,
        use_container_width=True
    )

    st.subheader(
        "Treatment regimes"
    )

    treatment_regime_frame = pd.DataFrame([
        {
            "Treatment regime": regime,
            "Definition": definition
        }

        for regime, definition in (
            schema["regime_definitions"].items()
        )
    ])

    st.dataframe(
        treatment_regime_frame,
        hide_index=True,
        use_container_width=True
    )

    st.markdown(
        "#### Treatment-regime development support"
    )

    st.dataframe(
        pd.DataFrame(
            schema["regime_support"]
        ),
        hide_index=True,
        use_container_width=True
    )

    with st.expander(
        "View observed treatment-recording conventions"
    ):

        st.dataframe(
            pd.DataFrame(
                schema["treatment_recording_conventions"]
            ),
            hide_index=True,
            use_container_width=True
        )

    st.subheader(
        "Input-handling policy"
    )

    st.markdown(
        """
        - All 21 input fields are required.
        - Missing or invalid values are rejected.
        - Values are not automatically converted between units.
        - Inputs are not clipped to development ranges.
        - Missing values are not automatically imputed.
        - Unrepresented treatment combinations generate warnings.
        - Applicability flags are reported explicitly.
        - No derived descriptors need to be entered.
        """
    )


# ============================================================
# 19. APPLICATION FOOTER
# ============================================================

st.divider()

st.caption(
    "Steel Fatigue Strength Prediction | "
    "Production and Industrial Engineering Minor Project | "
    "Frozen Model FC014 | "
    f"Application v{APP_VERSION}"
)
