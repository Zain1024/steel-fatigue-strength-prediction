# Third-party material and attribution

This project builds on published experimental steel fatigue data and scientific research. The original project authors do not claim ownership of third-party data, research publications, or software libraries.

| Material | Attribution / source |
| --- | --- |
| Original experimental fatigue data | NIMS MatNavi, Japan; dataset copy associated with [qq-shu/Fatigue-Dataset](https://github.com/qq-shu/Fatigue-Dataset) |
| Dataset-related study | Agrawal et al. (2014), [10.1186/2193-9772-3-8](https://doi.org/10.1186/2193-9772-3-8) |
| Interpretable fatigue-strength study | He, Ouyang and Qian (2021), [10.1063/5.0045561](https://doi.org/10.1063/5.0045561) |
| Associated research code | [qq-shu/project_sisso](https://github.com/qq-shu/project_sisso) |
| Python and runtime libraries | Python, NumPy, pandas, SciPy, scikit-learn, joblib, cloudpickle, packaging, threadpoolctl, and Streamlit; see their respective project licenses |
| Research and visualization libraries | See imports and recorded environment metadata in the research notebooks; each dependency retains its own license |

## Rights and reuse

Any license granted for this project's original software does not relicense third-party experimental data, referenced publications, third-party software, or material derived from them where separate restrictions apply. The dataset repository being publicly accessible is not itself proof of a redistribution license. Consult the applicable source terms, including the [NIMS MatNavi portal](https://mits.nims.go.jp/) and the original publisher, before reusing or redistributing third-party material.

The project includes a third-party reference PDF under `references/`. Consult the publisher's article-level license and retain required attribution. The copyright status of the underlying dataset, any data-bearing processed artifacts, and trained-model redistribution must be considered separately from the software license. This notice is not a grant of rights in those materials or a determination that redistribution is permitted.

For source provenance, field definitions and working unit discrepancies, consult [documentation/data_dictionary.md](documentation/data_dictionary.md).

## Scientific-use notice

The model is intended for research and education. Its output is not an engineering design allowable, safety certification, causal finding, or calibrated individual prediction interval. Independent experimental and engineering verification is required before engineering use.
