"""Training-script tests (CLI behaviour and a fast synthetic end-to-end run)."""

from __future__ import annotations

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np
import pandas as pd
import sklearn

import titanic_group_project as training
from titanic.artifacts import load_bundle
from titanic.config import MODEL_FEATURES, MODEL_NAMES, RAW_FEATURES
from titanic.inference import predict_passenger


def make_synthetic_dataset(rows: int = 180, seed: int = 11) -> pd.DataFrame:
    """Small, linearly separable-ish dataset with valid values and extra columns."""

    rng = np.random.default_rng(seed)
    sex = rng.choice(["male", "female"], rows)
    pclass = rng.integers(1, 4, rows)
    age = np.round(rng.uniform(4.0, 75.0, rows), 1)
    fare = np.round(rng.uniform(5.0, 120.0, rows), 2)
    sibsp = rng.integers(0, 4, rows)
    parch = rng.integers(0, 3, rows)
    embarked = rng.choice(["S", "C", "Q"], rows, p=[0.7, 0.2, 0.1])

    score = (
        1.7 * (sex == "female")
        - 0.55 * (pclass - 2)
        - 0.02 * (age - 30)
        + 0.005 * (fare - 30)
    )
    survival_probability = 1.0 / (1.0 + np.exp(-score))
    survived = (rng.random(rows) < survival_probability).astype(int)

    return pd.DataFrame(
        {
            "PassengerId": np.arange(1, rows + 1),
            "Survived": survived,
            "Pclass": pclass,
            "Name": [f"Passenger {index}" for index in range(rows)],
            "Sex": sex,
            "Age": age,
            "SibSp": sibsp,
            "Parch": parch,
            "Ticket": [f"T-{index}" for index in range(rows)],
            "Fare": fare,
            "Cabin": None,
            "Embarked": embarked,
        }
    )


class TrainingConfigTests(unittest.TestCase):
    def test_parameter_grids_match_the_original_assignment(self):
        self.assertEqual(
            training.parameter_grid("Random Forest"),
            {
                "model__n_estimators": [100, 300],
                "model__max_depth": [5, 7, 10],
                "model__class_weight": [None, "balanced"],
            },
        )
        self.assertEqual(
            training.parameter_grid("Logistic Regression"),
            {
                "model__C": [0.01, 0.1, 1, 10],
                "model__class_weight": [None, "balanced"],
            },
        )
        with self.assertRaises(ValueError):
            training.parameter_grid("Unknown Model")

    def test_split_settings_match_the_original_assignment(self):
        from titanic.config import CV_FOLDS, RANDOM_STATE, TEST_SIZE

        self.assertEqual(RANDOM_STATE, 42)
        self.assertAlmostEqual(TEST_SIZE, 0.2)
        self.assertEqual(CV_FOLDS, 5)

    def test_pipeline_contains_preprocessing_and_model(self):
        for name in MODEL_NAMES:
            pipeline = training.build_pipeline(name)
            self.assertEqual(list(pipeline.named_steps.keys()), ["prep", "model"])
            transformer = pipeline.named_steps["prep"]
            self.assertEqual(
                [step[0] for step in transformer.transformers],
                ["num", "binary", "cat"],
            )


class TrainingDataTests(unittest.TestCase):
    def test_missing_training_file_explains_what_to_do(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileNotFoundError) as context:
                training.load_training_data(Path(tmp) / "missing.csv")
        self.assertIn("train.csv", str(context.exception))
        self.assertIn("Kaggle", str(context.exception))

    def test_missing_columns_and_bad_target_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "missing.csv"
            pd.DataFrame([{"Pclass": 1, "Sex": "female"}]).to_csv(missing, index=False)
            with self.assertRaises(ValueError) as context:
                training.load_training_data(missing)
            self.assertIn("missing required column", str(context.exception))

            bad_target = Path(tmp) / "bad_target.csv"
            frame = make_synthetic_dataset(40, seed=3)
            frame.loc[0, "Survived"] = 2
            frame.to_csv(bad_target, index=False)
            with self.assertRaises(ValueError) as context:
                training.load_training_data(bad_target)
            self.assertIn("Survived", str(context.exception))

    def test_real_training_data_if_present(self):
        from titanic.config import DATA_PATH

        if not DATA_PATH.exists():
            self.skipTest("data/train.csv is not present")
        frame = training.load_training_data(DATA_PATH)
        self.assertEqual(len(frame), 891)
        self.assertEqual(int(frame["Survived"].sum()), 342)
        self.assertTrue(set(RAW_FEATURES).issubset(frame.columns))

    def test_cli_returns_error_code_for_missing_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr):
                code = training.main(
                    ["--data", str(Path(tmp) / "nope.csv"), "--output-dir", str(Path(tmp) / "out")]
                )
            self.assertEqual(code, 1)
            self.assertIn("Training failed", stderr.getvalue())
            self.assertFalse((Path(tmp) / "out" / "titanic_bundle.joblib").exists())


class SyntheticEndToEndTests(unittest.TestCase):
    """Exercise the whole training path quickly with patched small grids."""

    def _small_grid(self, model_name: str):
        if model_name == "Random Forest":
            return {"model__n_estimators": [20], "model__max_depth": [3]}
        return {"model__C": [1.0]}

    def test_train_save_load_and_predict(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            data_path = tmp_path / "synthetic.csv"
            output_dir = tmp_path / "artifacts"
            frame = make_synthetic_dataset()
            self.assertGreater(int(frame["Survived"].sum()), 20)
            self.assertGreater(int((1 - frame["Survived"]).sum()), 20)
            frame.to_csv(data_path, index=False)

            with mock.patch.object(training, "parameter_grid", side_effect=self._small_grid), mock.patch.object(
                training, "CV_FOLDS", 3
            ):
                bundle = training.train_and_save(data_path=data_path, output_dir=output_dir)

            # Saved files and returned bundle.
            bundle_path = output_dir / "titanic_bundle.joblib"
            metrics_path = output_dir / "metrics.json"
            comparison_path = output_dir / "model_comparison.csv"
            self.assertTrue(bundle_path.exists())
            self.assertTrue(metrics_path.exists())
            self.assertTrue(comparison_path.exists())
            self.assertEqual(sorted(path.name for path in output_dir.iterdir()), sorted([bundle_path.name, metrics_path.name, comparison_path.name]))

            self.assertEqual(bundle["schema_version"], 1)
            self.assertEqual(list(bundle["model_features"]), MODEL_FEATURES)
            self.assertEqual(bundle["dataset"]["rows"], 180)
            self.assertEqual(bundle["dataset"]["train_rows"] + bundle["dataset"]["test_rows"], 180)
            self.assertEqual(bundle["training"]["cv_folds"], 3)
            self.assertEqual(bundle["training"]["dataset_file"], "synthetic.csv")
            self.assertEqual(bundle["training"]["library_versions"]["scikit-learn"], sklearn.__version__)
            self.assertNotIn(str(tmp_path), json.dumps(bundle["training"]))

            metrics = bundle["metrics"]
            self.assertEqual(set(metrics.keys()), set(MODEL_NAMES))
            best_cv = max(metrics[name]["cv"]["f1_mean"] for name in MODEL_NAMES)
            self.assertAlmostEqual(metrics[bundle["recommended_model"]]["cv"]["f1_mean"], best_cv)
            for name in MODEL_NAMES:
                for value in metrics[name]["test"].values():
                    self.assertGreaterEqual(value, 0.0)
                    self.assertLessEqual(value, 1.0)
                self.assertIn("n_estimators" if name == "Random Forest" else "C", metrics[name]["best_params"])

            report = json.loads(metrics_path.read_text(encoding="utf-8"))
            self.assertEqual(report["recommended_model"], bundle["recommended_model"])
            self.assertNotIn(str(tmp_path), metrics_path.read_text(encoding="utf-8"))
            comparison = pd.read_csv(comparison_path)
            self.assertEqual(len(comparison), 2)
            self.assertEqual(int(comparison["Recommended"].sum()), 1)

            loaded = load_bundle(bundle_path)
            result = predict_passenger(
                loaded,
                {"Pclass": 1, "Sex": "female", "Age": 29, "Fare": 80, "SibSp": 1, "Parch": 0, "Embarked": "S"},
            )
            self.assertEqual(set(result["models"].keys()), set(MODEL_NAMES))
            for model_result in result["models"].values():
                self.assertGreaterEqual(model_result["survival_probability"], 0.0)
                self.assertLessEqual(model_result["survival_probability"], 1.0)
                self.assertIn(model_result["label"], ("Survived", "Did not survive"))


if __name__ == "__main__":
    unittest.main()
