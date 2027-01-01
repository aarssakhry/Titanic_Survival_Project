"""Contract, inference and artifact tests against the trained bundle."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from titanic.artifacts import ArtifactError, load_bundle
from titanic.config import (
    BUNDLE_PATH,
    COMPARISON_CSV_PATH,
    METRICS_PATH,
    MODEL_FEATURES,
    MODEL_NAMES,
    SCHEMA_VERSION,
)
from titanic.features import build_feature_frame
from titanic.inference import predict_batch, predict_passenger
from titanic.validation import validate_passenger_frame

CONTESTED_PROFILE = {
    "Pclass": 1,
    "Sex": "male",
    "Age": 25.0,
    "Fare": 8.0,
    "SibSp": 0,
    "Parch": 0,
    "Embarked": "S",
}
FIRST_CLASS_LADY = {
    "Pclass": 1,
    "Sex": "female",
    "Age": 29.0,
    "Fare": 80.0,
    "SibSp": 1,
    "Parch": 0,
    "Embarked": "S",
}
THIRD_CLASS_GENTLEMAN = {
    "Pclass": 3,
    "Sex": "male",
    "Age": 25.0,
    "Fare": 7.8,
    "SibSp": 0,
    "Parch": 0,
    "Embarked": "S",
}
EXPECTED_BATCH_COLUMNS = [
    "lr_survival_probability",
    "lr_prediction",
    "rf_survival_probability",
    "rf_prediction",
    "recommended_model",
    "recommended_prediction",
    "models_agree",
]


class ProductionBundleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not BUNDLE_PATH.exists():
            raise AssertionError(
                "Production bundle not found. Run 'python titanic_group_project.py' before the tests."
            )
        cls.bundle = load_bundle(BUNDLE_PATH)

    # ------------------------------------------------------------------
    # Bundle contract
    # ------------------------------------------------------------------
    def test_bundle_contract(self):
        bundle = self.bundle
        self.assertEqual(bundle["schema_version"], SCHEMA_VERSION)
        self.assertEqual(list(bundle["model_features"]), MODEL_FEATURES)
        self.assertEqual(set(bundle["models"].keys()), set(MODEL_NAMES))
        self.assertIn(bundle["recommended_model"], MODEL_NAMES)
        for name in MODEL_NAMES:
            pipeline = bundle["models"][name]
            self.assertEqual(list(pipeline.named_steps.keys()), ["prep", "model"])
            self.assertTrue(hasattr(pipeline, "predict_proba"))

    def test_recommended_model_is_selected_by_cv_f1(self):
        metrics = self.bundle["metrics"]
        expected = max(MODEL_NAMES, key=lambda name: metrics[name]["cv"]["f1_mean"])
        self.assertEqual(self.bundle["recommended_model"], expected)

    def test_dataset_summary_and_metrics_are_sane(self):
        dataset = self.bundle["dataset"]
        self.assertEqual(dataset["rows"], 891)
        self.assertEqual(dataset["survived"] + dataset["not_survived"], dataset["rows"])
        self.assertEqual(dataset["train_rows"] + dataset["test_rows"], dataset["rows"])
        self.assertEqual(dataset["train_rows"], 712)
        self.assertEqual(dataset["test_rows"], 179)
        self.assertAlmostEqual(dataset["survival_rate"], 342 / 891, places=6)

        for name in MODEL_NAMES:
            model_metrics = self.bundle["metrics"][name]
            for metric_name, value in model_metrics["test"].items():
                self.assertGreaterEqual(value, 0.0, msg=f"{name} {metric_name}")
                self.assertLessEqual(value, 1.0, msg=f"{name} {metric_name}")
            matrix = model_metrics["confusion_matrix"]
            self.assertEqual(
                matrix["tn"] + matrix["fp"] + matrix["fn"] + matrix["tp"],
                dataset["test_rows"],
            )
            self.assertGreaterEqual(len(model_metrics["roc_curve"]["fpr"]), 2)
            self.assertEqual(
                len(model_metrics["roc_curve"]["fpr"]),
                len(model_metrics["roc_curve"]["tpr"]),
            )
            self.assertGreater(len(model_metrics["drivers"]), 0)
            self.assertGreater(len(model_metrics["best_params"]), 0)

    def test_training_metadata_does_not_embed_local_paths(self):
        training = self.bundle["training"]
        self.assertNotIn("dataset_path", training)
        self.assertEqual(training["dataset_file"], "train.csv")
        report = json.loads(Path(METRICS_PATH).read_text(encoding="utf-8"))
        self.assertNotIn("dataset_path", report["training"])
        self.assertNotIn("AMIRAH", json.dumps(report))

    def test_report_exports_match_bundle(self):
        report = json.loads(Path(METRICS_PATH).read_text(encoding="utf-8"))
        self.assertEqual(report["recommended_model"], self.bundle["recommended_model"])
        self.assertEqual(report["dataset"]["rows"], self.bundle["dataset"]["rows"])

        comparison = pd.read_csv(COMPARISON_CSV_PATH, index_col="Model")
        self.assertEqual(set(comparison.index), set(MODEL_NAMES))
        recommended = comparison.index[comparison["Recommended"]].tolist()
        self.assertEqual(recommended, [self.bundle["recommended_model"]])
        for name in MODEL_NAMES:
            test_f1 = comparison.loc[name, "F1-Score"]
            self.assertAlmostEqual(test_f1, self.bundle["metrics"][name]["test"]["f1"] * 100, places=1)

    # ------------------------------------------------------------------
    # Single prediction
    # ------------------------------------------------------------------
    def test_single_prediction_matches_fitted_pipelines(self):
        clean = validate_passenger_frame(pd.DataFrame([FIRST_CLASS_LADY]))
        self.assertTrue(clean.is_valid)
        assert clean.frame is not None
        features = build_feature_frame(clean.frame)

        result = predict_passenger(self.bundle, FIRST_CLASS_LADY)
        for name in MODEL_NAMES:
            pipeline = self.bundle["models"][name]
            classes = list(pipeline.named_steps["model"].classes_)
            expected = float(pipeline.predict_proba(features)[0, classes.index(1)])
            actual = result["models"][name]["survival_probability"]
            self.assertAlmostEqual(actual, expected, places=10)
            self.assertEqual(result["models"][name]["will_survive"], expected >= 0.5)
            self.assertEqual(result["models"][name]["prediction"], int(expected >= 0.5))

    def test_single_prediction_result_shape(self):
        result = predict_passenger(self.bundle, FIRST_CLASS_LADY)
        self.assertEqual(set(result["models"].keys()), set(MODEL_NAMES))
        self.assertEqual(result["recommended_model"], self.bundle["recommended_model"])
        self.assertEqual(result["submitted"]["FamilySize"], 2)
        self.assertEqual(result["submitted"]["Sex"], "female")
        self.assertEqual(result["submitted"]["Pclass"], 1)
        self.assertEqual(result["label"], result["recommended"]["label"])
        self.assertEqual(result["agree"], result["models"]["Logistic Regression"]["label"] == result["models"]["Random Forest"]["label"])

    def test_showcase_presets_behave_as_documented(self):
        lady = predict_passenger(self.bundle, FIRST_CLASS_LADY)
        gentleman = predict_passenger(self.bundle, THIRD_CLASS_GENTLEMAN)
        contested = predict_passenger(self.bundle, CONTESTED_PROFILE)

        self.assertTrue(lady["agree"])
        self.assertTrue(lady["will_survive"])
        self.assertTrue(gentleman["agree"])
        self.assertFalse(gentleman["will_survive"])
        # The third preset is explicitly designed to show a split verdict.
        self.assertFalse(contested["agree"])
        self.assertEqual(
            contested["models"]["Logistic Regression"]["label"],
            "Survived",
        )
        self.assertEqual(
            contested["models"]["Random Forest"]["label"],
            "Did not survive",
        )

    def test_invalid_passenger_raises_clear_error(self):
        bad = dict(FIRST_CLASS_LADY, Sex="robot")
        with self.assertRaises(ValueError) as context:
            predict_passenger(self.bundle, bad)
        self.assertIn("Sex", str(context.exception))

        bad = dict(FIRST_CLASS_LADY, Pclass=7)
        with self.assertRaises(ValueError) as context:
            predict_passenger(self.bundle, bad)
        self.assertIn("Pclass", str(context.exception))

    # ------------------------------------------------------------------
    # Batch prediction
    # ------------------------------------------------------------------
    def test_batch_prediction_columns_and_consistency(self):
        raw = pd.DataFrame(
            [
                FIRST_CLASS_LADY,
                THIRD_CLASS_GENTLEMAN,
                CONTESTED_PROFILE,
                {"Pclass": 2, "Sex": "male", "Age": None, "Fare": None, "SibSp": 1, "Parch": 2, "Embarked": None},
                {"Pclass": 3, "Sex": "female", "Age": 22, "Fare": 7.25, "SibSp": 1, "Parch": 1, "Embarked": "Q"},
            ]
        )
        validation = validate_passenger_frame(raw)
        self.assertTrue(validation.is_valid)
        assert validation.frame is not None

        output = predict_batch(self.bundle, validation.frame)
        self.assertEqual(list(output.columns), EXPECTED_BATCH_COLUMNS)
        self.assertEqual(len(output), len(raw))
        self.assertTrue(output.index.equals(validation.frame.index))

        recommended = self.bundle["recommended_model"]
        rec_slug = "lr" if recommended == "Logistic Regression" else "rf"
        self.assertTrue((output["recommended_model"] == recommended).all())
        self.assertTrue((output["recommended_prediction"] == output[f"{rec_slug}_prediction"]).all())

        np.testing.assert_array_equal(
            output["models_agree"].to_numpy(),
            (output["lr_prediction"] == output["rf_prediction"]).to_numpy(),
        )
        for slug in ("lr", "rf"):
            probabilities = output[f"{slug}_survival_probability"]
            self.assertTrue(probabilities.between(0.0, 1.0).all())
            expected_labels = np.where(probabilities >= 0.5, "Survived", "Did not survive")
            np.testing.assert_array_equal(output[f"{slug}_prediction"].to_numpy(), expected_labels)

        # The contested showcase must disagree; the row with missing values must
        # still be scored via the fitted imputers.
        self.assertFalse(bool(output.loc[2, "models_agree"]))
        self.assertFalse(pd.isna(output.loc[3, "lr_survival_probability"]))
        self.assertFalse(pd.isna(output.loc[3, "rf_survival_probability"]))
        self.assertIn(output.loc[3, "lr_prediction"], ("Survived", "Did not survive"))
        self.assertIn(output.loc[3, "rf_prediction"], ("Survived", "Did not survive"))

    def test_batch_with_single_row_matches_single_prediction(self):
        raw = pd.DataFrame([CONTESTED_PROFILE])
        validation = validate_passenger_frame(raw)
        assert validation.frame is not None
        batch = predict_batch(self.bundle, validation.frame).iloc[0]
        single = predict_passenger(self.bundle, CONTESTED_PROFILE)

        self.assertAlmostEqual(batch["lr_survival_probability"], single["models"]["Logistic Regression"]["survival_probability"], places=4)
        self.assertAlmostEqual(batch["rf_survival_probability"], single["models"]["Random Forest"]["survival_probability"], places=4)
        self.assertEqual(batch["lr_prediction"], single["models"]["Logistic Regression"]["label"])
        self.assertEqual(batch["rf_prediction"], single["models"]["Random Forest"]["label"])


class ArtifactErrorTests(unittest.TestCase):
    def test_missing_bundle_has_actionable_message(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ArtifactError) as context:
                load_bundle(Path(tmp) / "does_not_exist.joblib")
        self.assertIn("No trained model bundle", str(context.exception))
        self.assertIn("titanic_group_project.py", str(context.exception))

    def test_corrupt_bundle_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "corrupt.joblib"
            path.write_bytes(b"this is not a valid joblib model")
            with self.assertRaises(ArtifactError) as context:
                load_bundle(path)
        self.assertIn("could not be loaded", str(context.exception))

    def test_invalid_bundles_are_rejected(self):
        if not BUNDLE_PATH.exists():
            self.skipTest("Production bundle not available")
        base = load_bundle(BUNDLE_PATH)

        cases = []
        schema_copy = dict(base)
        schema_copy["schema_version"] = 999
        cases.append((schema_copy, "schema version"))

        feature_copy = dict(base)
        feature_copy["model_features"] = ["Sex"]
        cases.append((feature_copy, "different input features"))

        missing_model = dict(base)
        missing_model["models"] = dict(base["models"])
        missing_model["models"].pop("Random Forest")
        cases.append((missing_model, "missing the Random Forest"))

        bad_recommended = dict(base)
        bad_recommended["recommended_model"] = "Magic Forest"
        cases.append((bad_recommended, "recommended model"))

        bad_metrics = dict(base)
        bad_metrics["metrics"] = dict(base["metrics"])
        bad_metrics["metrics"].pop("Logistic Regression")
        cases.append((bad_metrics, "evaluation data"))

        with tempfile.TemporaryDirectory() as tmp:
            for index, (bundle_copy, expected_text) in enumerate(cases):
                path = Path(tmp) / f"case_{index}.joblib"
                joblib.dump(bundle_copy, path)
                with self.subTest(expected_text=expected_text):
                    with self.assertRaises(ArtifactError) as context:
                        load_bundle(path)
                    self.assertIn(expected_text, str(context.exception))


if __name__ == "__main__":
    unittest.main()
