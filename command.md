# Titanic Survival Predictor - command cheat sheet (uv)

# 1. Navigate to the project
cd "C:\Users\AMIRAH ARISSA\OneDrive\Desktop\Titanic_Survival_Project"

# 2. Install uv (once per machine, only if `uv` is not recognized yet)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
#    macOS / Linux:
#    curl -LsSf https://astral.sh/uv/install.sh | sh
#
#    Note for this workspace: uv 0.14.0 is installed at %USERPROFILE%\.local\bin\uv.exe
#    and added to the user PATH. Open a new terminal if `uv` is not recognized yet,
#    or call the full path: & "$env:USERPROFILE\.local\bin\uv.exe" sync

# 3. Install the exact locked dependencies into .venv
#    (creates .venv or updates the existing one; usually just a few seconds warm)
uv sync
#    Strict variants: `uv sync --locked` (lockfile must already be up to date)
#    or `uv sync --frozen` (install from uv.lock without re-resolving).

# 4. Check the environment
uv run python --version
uv run python -c "import streamlit, sklearn, pandas, numpy, joblib; print(streamlit.__version__, sklearn.__version__, pandas.__version__, numpy.__version__, joblib.__version__)"

# 5. Train and evaluate both models, then write artifacts/
#    (needs data/train.csv; takes about 50 seconds)
uv run python titanic_group_project.py

# 6. Run the automated test suite (37 tests)
uv run python -m unittest discover -s tests -v

# 7. Launch the Streamlit app
uv run streamlit run app.py
#    Open http://localhost:8501 if the browser does not open automatically.

# 8. Stop the app with Ctrl + C in the terminal

# Optional: activate the virtual environment instead of prefixing `uv run`
# .\.venv\Scripts\Activate.ps1
# python -m unittest discover -s tests -v
# streamlit run app.py
# deactivate

# Notes:
# - Add or change dependencies with:
#     uv add package==version
#     uv lock
#   uv updates pyproject.toml and uv.lock together. Then update requirements.txt
#   as well, because Streamlit Community Cloud installs from requirements.txt.
# - Refresh the lockfile without changing pyproject.toml:
#     uv lock --upgrade        (or `uv lock --check` to verify it is current)
# - Useful training options:
#     uv run python titanic_group_project.py --data path\to\train.csv --output-dir artifacts
