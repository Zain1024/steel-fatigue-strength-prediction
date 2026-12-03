"""Physics-guided descriptors, version fe_v1.

Composition assumed wt%; TT in Celsius; Tt assumed minutes.
HJP uses C_HJ=20 and zero for inactive tempering.
Empirical descriptors are not experimentally validated fatigue laws.
"""

import numpy as np
import pandas as pd


COMPOSITION_FEATURES = [
    "C", "Si", "Mn", "P", "S",
    "Ni", "Cr", "Cu", "Mo"
]

DERIVED_FEATURES = [
    "Carbon_Equivalent_CET",
    "Hollomon_Jaffe_Parameter",
    "Martensite_Start_Temperature",
    "Total_Recorded_Alloying_Content"
]

REQUIRED_INPUTS = COMPOSITION_FEATURES + ["TT", "Tt"]


def calculate_derived_features(X):

    """Return four descriptors, preserving row IDs and input values."""

    if not X.columns.is_unique:
        raise ValueError("Duplicate input columns.")

    if not set(REQUIRED_INPUTS).issubset(X.columns):
        raise ValueError("Missing equation inputs.")

    v = X[REQUIRED_INPUTS].astype("float64")

    if not np.isfinite(v.to_numpy()).all():
        raise ValueError("Nonfinite equation inputs.")

    if not v[COMPOSITION_FEATURES].ge(0).all().all():
        raise ValueError("Negative composition.")

    if not v["Tt"].ge(0).all():
        raise ValueError("Negative tempering duration.")

    active = v["Tt"].gt(0)

    temperature_k = v.loc[active, "TT"] + 273.15

    duration_h = v.loc[active, "Tt"] / 60.0

    if not temperature_k.gt(0).all():
        raise ValueError("Invalid absolute tempering temperature.")

    hjp = pd.Series(
        0.0,
        index=X.index,
        dtype="float64"
    )

    hjp.loc[active] = (
        temperature_k
        * (20.0 + np.log10(duration_h))
    )

    result = pd.DataFrame(index=X.index)

    result[DERIVED_FEATURES[0]] = (
        v["C"]
        + (v["Mn"] + v["Mo"]) / 10
        + (v["Cr"] + v["Cu"]) / 20
        + v["Ni"] / 40
    )

    result[DERIVED_FEATURES[1]] = hjp

    result[DERIVED_FEATURES[2]] = (
        539.0
        - 423.0 * v["C"]
        - 30.4 * v["Mn"]
        - 17.7 * v["Ni"]
        - 12.1 * v["Cr"]
        - 7.5 * v["Mo"]
    )

    result[DERIVED_FEATURES[3]] = (
        v[COMPOSITION_FEATURES].sum(axis=1)
    )

    if not np.isfinite(result.to_numpy()).all():
        raise ValueError("Nonfinite derived features.")

    return result[DERIVED_FEATURES]
