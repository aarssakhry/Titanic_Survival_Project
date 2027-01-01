# Titanic Survival Predictor - command cheat sheet

# 1. Navigate to the project
cd "C:\Users\AMIRAH ARISSA\OneDrive\Desktop\Titanic_Survival_Project"

# 2. Activate the virtual environment
.\.venv\Scripts\Activate.ps1

#    If PowerShell blocks activation, skip it and call the interpreter directly:
#    .\.venv\Scripts\python.exe -m streamlit run app.py
#    (Use the same prefix for every "python -m ..." command below.)

# 3. Check the environment (Python 3.12.10, Streamlit 1.69.0, scikit-learn 1.6.1)
python --version
python -m pip list

# 4. Install the pinned direct dependencies
python -m pip install -r requirements.txt

# 5. Train and evaluate both models, then write artifacts/
#    (needs data/train.csv; takes about 50 seconds)
python titanic_group_project.py

# 6. Run the automated test suite (39 tests)
python -m unittest discover -s tests -v

# 7. Launch the Streamlit app
python -m streamlit run app.py
#    Open http://localhost:8501 if the browser does not open automatically.

# 8. Stop the app with Ctrl + C in the terminal

# 9. Leave the virtual environment
deactivate

# Notes:
# - Requirements are pinned direct dependencies; edit requirements.txt manually
#   instead of running "pip freeze > requirements.txt" (which dumps the whole env).
# - After changing dependencies, retrain with step 5 so the bundle matches the
#   installed scikit-learn/pandas versions.
# - Useful training options:
#     python titanic_group_project.py --data path\to\train.csv --output-dir artifacts
