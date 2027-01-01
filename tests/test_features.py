"""Tests for the shared feature-engineering contract."""

from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

from titanic.config import MODEL_FEATURES
from titanic.features import FeatureError, build_feature_frame


def raw_row(**overrides):
    row = {
        "Pclass": 1,
        "Sex": "female",
        "Age": 29.0,
        "Fare": 80.0,
        "SibSp": 1,
        "Parch": 0,
        "Embarked": "S",
    }
    row.update(overrides)
    return pd.DataFrame([row])


class FeatureEngineeringTests(unittest.TestCase):
    def test_output_columns_and_family_size(self):
        raw = pd.DataFrame(
            [
                {"Pclass": 1, "Sex": "female", "Age": 29.0, "Fare": 80.0, "SibSp": 1, "Parch": 0, "Embarked": "S"},
                {"Pclass": 3, "Sex": "male", "Age": 25.0, "Fare": 7.8, "SibSp": 2, "Parch": 3, "Embarked": "Q"},
            ]
        )
        features = build_feature_frame(raw)

        self.assertEqual(list(features.columns), MODEL_FEATURES)
        self.assertEqual(features["Sex"].tolist(), [0.0, 1.0])
        self.assertEqual(features["FamilySize"].tolist(), [2, 6])

    def test_sex_is_case_insensitive_and_trimmed(self):
        features = build_feature_frame(raw_row(Sex="  FEMALE "))
        self.assertEqual(features.loc[0, "Sex"], 0.0)

        features = build_feature_frame(raw_row(Sex="Male"))
        self.assertEqual(features.loc[0, "Sex"], 1.0)

    def test_optional_missing_values_are_preserved_for_the_imputer(self):
        raw = raw_row(Age=np.nan, Fare=np.nan, Embarked=np.nan)
        features = build_feature_frame(raw)

        self.assertTrue(np.isnan(features.loc[0, "Age"]))
        self.assertTrue(np.isnan(features.loc[0, "Fare"]))
        self.assertTrue(pd.isna(features.loc[0, "Embarked"]))

    def test_invalid_sex_raises_actionable_error(self):
        with self.assertRaises(FeatureError) as context:
            build_feature_frame(raw_row(Sex="unknown"))
        self.assertIn("male", str(context.exception))

    def test_missing_column_raises(self):
        raw = raw_row().drop(columns=["Embarked"])
        with self.assertRaises(FeatureError) as context:
            build_feature_frame(raw)
        self.assertIn("Embarked", str(context.exception))

    def test_non_numeric_family_counts_raise(self):
        with self.assertRaises(FeatureError):
            build_feature_frame(raw_row(SibSp="one"))

    def test_input_frame_is_not_mutated(self):
        raw = raw_row()
        original = raw.copy()
        build_feature_frame(raw)
        pd.testing.assert_frame_equal(raw, original)


if __name__ == "__main__":
    unittest.main()
