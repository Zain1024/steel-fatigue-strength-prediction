# Deployment guide | Steel Fatigue Strength Prediction

[← Project README](README.md) · [Technical research guide](RESEARCH.md) · [Original frozen runtime documentation](deployment/README.md)

This guide is written for a first-time user. You will download the project, create an isolated Python environment, check the trained model and launch the application in your browser. **You do not need to train the model, run the research notebooks, purchase cloud services, or use a GPU.**

## Start here

| Step | What you will do |
| --- | --- |
| [1. Install the prerequisites](#1-before-you-begin) | Python, Git and Git LFS |
| [2. Download the project](#2-download-the-project) | Clone the repository and retrieve the large files |
| [3. Create an environment](#3-create-the-python-environment) | Install the recorded dependencies without modifying system Python |
| [4. Verify the model](#4-verify-the-downloaded-model) | Run the independent smoke test |
| [5. Launch the application](#5-launch-the-streamlit-application) | Open the local browser interface |
| [6. Make a prediction](#6-make-your-first-prediction) | Load a reference example and interpret the result |

**Optional:** [Python API](#7-use-the-predictor-directly-from-python-optional) · [Docker](#8-optional-container-deployment) · [Online hosting](#9-optional-online-hosting) · [Troubleshooting](#10-troubleshooting) · [Integrity](#11-preserve-the-research-snapshot)

## 1. Before you begin

| Requirement | Details |
| --- | --- |
| Python | **Exactly 3.12.10**, not merely 3.12. The predictor explicitly checks the patch version. |
| Git | Downloads the repository and records its version history. |
| Git LFS | Downloads the two large explained-model CSV files in their original form. |
| Browser | Any modern browser to display the Streamlit interface. |
| Storage | Several GB of free storage recommended for the repository, Python environment and download caches. |
| Internet | Needed for downloads and installation; local inference subsequently runs on your computer. |

The original application and smoke test passed on Windows with Python 3.12.10 and Streamlit 1.68.0. During preparation of this guide, a fresh Linux x86-64 environment using the same Python patch and requirements also passed dependency compatibility checks, the independent smoke test, and automated Streamlit startup and reference-prediction checks (519.75 MPa). macOS, Docker and Community Cloud deployment have not been independently verified.

**Important:** Install software from the official links below. Do not run unfamiliar model files downloaded from untrusted sources: Python serialized models may execute code when loaded. Use the original frozen repository and its recorded fingerprints.

### 1.1 Install Python

1. Open the [official Python 3.12.10 release page](https://www.python.org/downloads/release/python-31210/).
2. On Windows, choose the appropriate installer (typically Windows installer, 64-bit). Run it and select **Add python.exe to PATH** if presented. Keep the Python launcher option enabled.
3. On macOS, choose the official macOS installer appropriate for your machine. On Linux, the exact patch release may not be available from your system's package manager; use an exact-version installation method you trust or the optional container procedure in Section 8.
4. Close any previously open terminal windows, then open a new one.
5. Check the version:

**Windows PowerShell**

```powershell
py -3.12 --version
```

**macOS/Linux Terminal**

```bash
python3.12 --version
```

The expected line is:

```text
Python 3.12.10
```

If the output reports a different patch release, stop. Install or select the exact 3.12.10 interpreter. Do not edit the predictor's version check. Use the explicit executable path if multiple Python installations are present.

### 1.2 Install Git and Git LFS

1. Download [Git](https://git-scm.com/downloads) for your operating system and install it.
2. Download [Git LFS](https://git-lfs.com/) and install it if it was not already included with Git.
3. Open a new terminal (Windows: search for **PowerShell** in Start; macOS/Linux: open **Terminal**). Enter these commands one at a time, pressing Enter after each:

```bash
git --version
git lfs version
git lfs install
```

You should see version information and a successful initialization message. The GitHub Desktop app is optional. It is not required for cloning, running or testing the deployment.

## 2. Download the project

Choose a folder where you want to keep the project. For example:

**Windows PowerShell**

```powershell
cd "$HOME\Desktop"
```

**macOS/Linux Terminal**

```bash
cd "$HOME"
```

Run the following commands on either platform:

```bash
git clone https://github.com/Zain1024/steel-fatigue-strength-prediction.git
cd steel-fatigue-strength-prediction
git lfs pull
git lfs ls-files
git lfs fsck
```

The public repository does not normally require signing in to clone. If the folder already exists, do not clone over it; open that folder instead, or choose a different destination for a fresh copy.

The LFS listing should contain:

- `results/explainability_analysis/xai_pfi_fold_repetitions.csv`
- `results/explainability_analysis/xai_sensitivity_scenario_predictions.csv`

A successful integrity check displays `Git LFS fsck OK`. The two files total approximately 239 MB (decimal). Git LFS files may otherwise appear as small pointer text files rather than their actual contents. Git downloads the repository folders and history; LFS supplies the stored large file contents.

Avoid downloading only the ZIP from GitHub for a full research archive, because Git LFS objects may not be included in the ZIP.

If you are following this guide from the documentation ZIP, copy the contents of `ADD_TO_PROJECT/` into the cloned project folder now. The root `requirements.txt` should sit beside `app.py` before you create the environment.

### Check that you are in the right folder

**Windows**

```powershell
Get-ChildItem -Name
```

**macOS/Linux**

```bash
ls
```

You should see `app.py`, `data`, `models`, `src`, `deployment`, `notebooks`, `results`, `documentation`, and the root documentation files. Run the rest of the commands from this root directory, not from inside `deployment/`.

## 3. Create the Python environment

A virtual environment keeps this project's packages separate from other Python software on your computer. You only need to create it once per clone.

### Windows — PowerShell

```powershell
py -3.12 -m venv .venv_app
.\.venv_app\Scripts\python.exe --version
.\.venv_app\Scripts\python.exe -m pip install -r requirements.txt
.\.venv_app\Scripts\python.exe -m pip check
```

Use the full virtual-environment executable in the commands above; activation is not required and there is no need to change Windows execution-policy settings.

### macOS and Linux — Terminal

With Python 3.12.10 confirmed:

```bash
python3.12 -m venv .venv_app
./.venv_app/bin/python --version
./.venv_app/bin/python -m pip install -r requirements.txt
./.venv_app/bin/python -m pip check
```

Do not continue unless the environment reports Python 3.12.10. On both platforms the final command should report:

```text
No broken requirements found.
```

The root [requirements.txt](requirements.txt) includes the existing [frozen runtime requirements](deployment/requirements-runtime.txt) and pins Streamlit 1.68.0, the version verified in the original app environment. The frozen prediction runtime consists of cloudpickle, joblib, NumPy, packaging, pandas, scikit-learn, SciPy and threadpoolctl at precisely recorded versions; pip resolves remaining application dependencies.

If a package is unavailable for your operating system or architecture, stop and use a compatible environment. Do not replace package pins or relax fingerprint/version verification simply to start the app.

## 4. Verify the downloaded model

The original independent smoke test is supplied with the repository. It checks the exported deployment fingerprints, representative predictions and explanations, invalid-input handling, domain warnings and runtime-state isolation.

**Windows**

```powershell
.\.venv_app\Scripts\python.exe -B deployment\smoke_test.py
```

**macOS/Linux**

```bash
./.venv_app/bin/python -B deployment/smoke_test.py
```

Expect a JSON result that includes `"status": "PASS"`, `"additional_model_fits": 0`, and `"additional_official_holdout_predictions": 0`. This loads and tests the existing model. It neither retrains it nor reruns the official holdout evaluation.

Before proceeding, resolve any failures. Key frozen files required by the system include:

| Path | Purpose |
| --- | --- |
| `data/deployment_final_config.json` | Final readiness configuration |
| `data/deployment_runtime_v1.json` | Frozen inference configuration and references |
| `data/final_model_selection_config.json` | Final model selection metadata |
| `src/fatigue_predictor.py` | Standalone prediction module |
| `models/final_svr_pipeline.joblib` | Trained RBF-SVR pipeline |
| `results/deployment/` | Exported verification evidence |

Keep the original relative paths and contents. Their integrity checks are intentional.

## 5. Launch the Streamlit application

Use the same terminal and project root.

**Windows**

```powershell
.\.venv_app\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1
```

**macOS/Linux**

```bash
./.venv_app/bin/python -m streamlit run app.py --server.address 127.0.0.1
```

If Streamlit asks for an optional email address during first launch, you can leave it blank and press Enter.

Streamlit normally opens a browser window automatically. If not, copy the local URL printed in your terminal into your browser's address bar, usually:

```text
http://127.0.0.1:8501
```

The address 127.0.0.1 (localhost) means your own computer. The port identifies the local application. This command does not publish the application on the internet.

The sidebar should report **Verified frozen model loaded**. The Model performance tab should show the frozen holdout results, as in this actual application screenshot:

![Actual Streamlit model performance tab](docs/assets/application-preview.png)

Leave the terminal running during use. To stop the server, return to the terminal and press **Ctrl+C**. To restart later, open a terminal in the project root and repeat only the launch command. Reinstalling the dependencies is unnecessary unless you recreate or change the environment.

## 6. Make your first prediction

1. In the sidebar, choose the **TH + T** reference regime.
2. Select **Load reference example**. The app populates the 21 material and process values from an authentic development observation.
3. Open the **Prediction** tab if necessary and scroll to the prediction button.
4. Keep **Generate local feature explanation** checked if you want contributions.
5. Click **Predict fatigue strength**.
6. The frozen reference example should display approximately **519.75 MPa** and a **Within reference** domain status.
7. To inspect another example, choose **C + D + T** or **None of four**, load it and submit again.

### Expected reference predictions

| Regime | Prediction | Status |
| --- | ---: | --- |
| TH + T | 519.75 MPa | Prediction generated |
| C + D + T | 1,022.07 MPa | Prediction with warnings |
| None of four | 244.80 MPa | Prediction with warnings |

These are fitted-model predictions for genuine development reference cases, not measured test accuracy.

### Entering your own material data

- Supply all 21 numerical inputs using the displayed units and the [data dictionary](documentation/data_dictionary.md). Composition, duration and cooling-rate units have conflicting published interpretations. The app follows the project's working conventions for these labels, including minutes for duration. No automatic conversion or imputation is performed.
- Refer to the **Input guide** tab for observed ranges and treatment conventions.
- Enter a zero duration for an inactive treatment where the dataset convention applies. Other associated values are not automatically forced to zero.
- Do not use the observed minima/maxima as universal physical limits.
- Click the prediction button again after changing a field. Displayed results correspond to the last submitted inputs, not necessarily the edited form.

### Understand the result

The model estimates rotating-bending fatigue strength at 10⁷ cycles, in MPa. It does not directly estimate fatigue life, tensile strength or hardness.

| Result or warning | Meaning |
| --- | --- |
| Within reference | No empirical distance or range violation detected. Accuracy is not guaranteed. |
| Distance flagged | Input combination is unusually distant from development examples. |
| Range flagged | One or more values lie outside their observed development range. |
| Both flagged | Distance and range checks both triggered. |
| Reliability warning | Limited or unrepresented treatment support or other documented issues. |
| Input error | No numerical prediction generated when inputs are rejected. |

Eligible local explanations show signed feature contributions relative to a development reference baseline. Add them to the baseline to recover the model prediction. The TH + T reference case illustrates how to read the explanation.

![For the TH plus T reference, the contributions reduce the 595.54 MPa baseline by 75.79 MPa to give 519.75 MPa.](docs/assets/explanation-reconstruction.png)

Feature contributions describe this model prediction. The app provides empirical domain warnings and aggregate holdout results.

An intentionally out-of-range example:

![Application range and distance warnings](docs/assets/application-domain-warning.png)

The **Model performance** tab shows previously frozen evaluation results. No new model training or official holdout evaluation occurs when you open that tab.

Use **Download complete prediction result (JSON)** to save all structured prediction details. Where local explanations are available, the feature contribution table can also be downloaded. Store these downloads outside the frozen project directories if you wish to preserve the original experiment inventory.

## 7. Use the predictor directly from Python (optional)

From the repository root, create a separate script outside the protected project files or start your virtual environment's Python interpreter. Enter:

```python
from src.fatigue_predictor import load_predictor

predictor = load_predictor()
example = predictor.get_examples()["TH + T"]["inputs"]
result = predictor.predict(example)

print(result["prediction_mpa"])
print(result["prediction_status"])

if result["prediction_generated"]:
    print(result["applicability"])
```

To start the interactive interpreter:

**Windows**

```powershell
.\.venv_app\Scripts\python.exe
```

**macOS/Linux**

```bash
./.venv_app/bin/python
```

At the Python prompt enter `exit()` to leave. Further API methods are described in [deployment/README.md](deployment/README.md).

## 8. Optional container deployment

If you cannot install the exact Python patch locally, a container can provide a controlled runtime. These commands are an optional **candidate deployment path**, not a claim of verified Docker execution for this release. The native Linux environment was tested separately.

1. Install Docker using the [official installation guide](https://docs.docker.com/get-docker/) and start Docker.
2. Complete the Git clone and LFS download in Section 2.
3. From the project root, start an interactive container with the exact Python image. The project folder is mounted read-only and no original project files are edited.

**Windows PowerShell**

```powershell
docker run --rm -it -p 127.0.0.1:8501:8501 --mount "type=bind,source=$($PWD.Path),target=/project,readonly" -w /project python:3.12.10-slim bash
```

**macOS/Linux**

```bash
docker run --rm -it -p 127.0.0.1:8501:8501 --mount "type=bind,source=$(pwd),target=/project,readonly" -w /project python:3.12.10-slim bash
```

4. Inside the container's Bash terminal, verify the version, install dependencies and run the smoke test:

```bash
python --version
python -m pip install -r requirements.txt
python -m pip check
python -B deployment/smoke_test.py
```

5. Only if the smoke test passes, launch the app **inside the container**:

```bash
python -B -m streamlit run app.py --server.address 0.0.0.0 --server.port 8501
```

6. Visit http://127.0.0.1:8501 in your normal browser. The host port is bound to loopback by the Docker command; the in-container address allows the forwarded connection.
7. Stop with Ctrl+C and type `exit`. The temporary container is removed automatically. The next new container will require installing dependencies again.

Package and image availability depends on platform and architecture; if the tag is unavailable, package installation fails or smoke verification fails, do not change the frozen runtime to work around it.

## 9. Optional online hosting

**Current status: Local Windows and native Linux x86-64 execution verified; a hosted public application has not been established.**

Streamlit Community Cloud is an option only if its environment can satisfy this project's runtime constraints exactly. Review the [official deployment guide](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy), [dependency configuration](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies), and [file organization](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/file-organization).

1. Make sure the repository's data and research material may be used with the intended hosting provider, and check account storage/resource limits.
2. Ensure the root `requirements.txt` and `app.py` are committed, with all verified model and runtime artifacts present.
3. Visit [Streamlit Community Cloud](https://share.streamlit.io/) and sign in with a GitHub account that can access the repository.
4. Select the option to create an app from GitHub. Enter repository `Zain1024/steel-fatigue-strength-prediction`, branch `main`, and entrypoint `app.py` (or your authorized fork).
5. Open advanced settings and inspect the Python version options. **The predictor requires exactly 3.12.10.** A generic 3.12 choice might provision a different patch version and fail startup. If the provider cannot guarantee 3.12.10, use a controlled container-based host instead; do not remove the version guard.
6. Start deployment only if all requirements can be met. Read the build and server logs; ensure the frozen model is verified and the reference prediction matches Section 6.
7. Before sharing any public URL, test an invalid input, a domain-flagged input, reference predictions, explanations and downloads. Review the host's operating limits, access settings and privacy policy; do not send confidential material data to a public service.

For a controlled container-based host, provision a trusted environment with Python 3.12.10, the declared dependencies, and all required frozen files. Run the original smoke test before exposing the service. Configure the provider's HTTPS termination, access control, resource limits and port routing using its official documentation. A successful local or container smoke test alone does not establish that an internet-facing service is securely deployed.

## 10. Troubleshooting

| Symptom | What to do |
| --- | --- |
| `git` is not recognized | Install Git from its official site, close and reopen the terminal, and run `git --version`. |
| `git lfs` is not recognized | Install Git LFS, reopen the terminal, then run `git lfs install`. |
| LFS files contain pointer text | Run `git lfs pull` from the project root and `git lfs fsck`. Do not edit the CSVs. |
| Python is missing or wrong | Select the exact Python 3.12.10 interpreter before creating the virtual environment. |
| `No module named streamlit` | Install `requirements.txt` using the same virtual environment executable that launches Streamlit. |
| PowerShell activation is blocked | Use the explicit `.venv_app\Scripts\python.exe` commands above; no policy change is needed. |
| Package version mismatch | Reinstall the declared dependencies in a fresh Python 3.12.10 virtual environment. |
| Missing files or fingerprint mismatch | Restore the authentic files from a clean clone; preserve line endings and content. Do not recompute recorded hashes or substitute a model. |
| Wrong directory | Navigate to the directory containing `app.py` before running commands. |
| Port 8501 in use | Add `--server.port 8502` to the local launch command and open http://127.0.0.1:8502. |
| Browser does not open | Copy the local URL from the terminal manually. Keep the terminal/server running. |
| Predictions have warnings | Review the input guide and applicability status. Warnings are not software failures; they must be considered when interpreting outputs. |
| Cloud deployment fails on exact Python version | Use the verified local environment or a controlled host capable of the exact patch and package versions. |

## 11. Preserve the research snapshot

The original frozen research and deployment snapshot is recorded by commit `c5d0f105871224cf63d5ad99cf0b0922084e7aab`. The model and readiness configuration were fingerprinted before documentation was added.

Expected SHA-256 for selected original files:

| File | SHA-256 |
| --- | --- |
| `models/final_svr_pipeline.joblib` | `bdc3b76badaaebc2dc2eec0993278ef257bdc1b090b2e5f1efa9e20cce62ab4f` |
| `data/deployment_final_config.json` | `798da1e04e6ac7d0a35549798adfc8a8673bf5f3c71f02ff9fe27bfc425831f4` |
| `app.py` | `784bb350fe7d13487d62e6edad0cedc2e898a880771dbb59d1630f1adae57e33` |

On Windows, use `Get-FileHash -Algorithm SHA256 models/final_svr_pipeline.joblib` to compare a hash. On Linux use `sha256sum models/final_svr_pipeline.joblib`, or on macOS `shasum -a 256 models/final_svr_pipeline.joblib`.

The original notebooks and experiment files are available for audit. If undertaking new scientific experiments, work in an independent copy rather than overwriting the frozen artifacts.

See the [README](README.md) for scientific results and limitations, and the [third-party notices](THIRD_PARTY_NOTICES.md) for attribution.
