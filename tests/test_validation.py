"""Tests for single-passenger and batch input validation."""

from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

from titanic.validation import validate_passenger_frame


def valid_frame(**overrides):
    frame = pd.DataFrame(
        [
            {"Pclass": 1, "Sex": "female", "Age": 29, "Fare": 80.0, "SibSp": 1, "Parch": 0, "Embarked": "S"},
        ]
    )
    for column, value in overrides.items():
        frame[column] = value
    return frame


class ValidationTests(unittest.TestCase):
    def test_valid_row_is_normalised(self):
        frame = pd.DataFrame(
            [
                {"Pclass": " 2 ", "Sex": "FEMALE", "Age": "6.5", "Fare": " 26.0 ", "SibSp": "1", "Parch": "2", "Embarked": " c "},
            ]
        )
        result = validate_passenger_frame(frame)

        self.assertTrue(result.is_valid)
        assert result.frame is not None
        row = result.frame.iloc[0]
        self.assertEqual(row["Pclass"], 2)
        self.assertEqual(row["Sex"], "female")
        self.assertAlmostEqual(row["Age"], 6.5)
        self.assertAlmostEqual(row["Fare"], 26.0)
        self.assertEqual(row["SibSp"], 1)
        self.assertEqual(row["Parch"], 2)
        self.assertEqual(row["Embarked"], "C")
        self.assertEqual(result.total_rows, 1)

    def test_optional_blanks_are_allowed(self):
        frame = valid_frame(Age=[None], Fare=[None], Embarked=[None])
        result = validate_passenger_frame(frame)

        self.assertTrue(result.is_valid)
        assert result.frame is not None
        self.assertTrue(np.isnan(result.frame.loc[0, "Age"]))
        self.assertTrue(np.isnan(result.frame.loc[0, "Fare"]))
        self.assertTrue(pd.isna(result.frame.loc[0, "Embarked"]))

    def test_boundary_values_are_accepted(self):
        rows = [
            {"Pclass": 1, "Sex": "male", "Age": 0, "Fare": 0, "SibSp": 0, "Parch": 0, "Embarked": "S"},
            {"Pclass": 3, "Sex": "female", "Age": 100, "Fare": 1000, "SibSp": 10, "Parch": 10, "Embarked": "Q"},
        ]
        result = validate_passenger_frame(pd.DataFrame(rows))
        self.assertTrue(result.is_valid, msg=result.issues)

    def test_row_level_errors_are_collected_with_csv_row_numbers(self):
        frame = pd.DataFrame(
            [
                {"PassengerId": 1, "Pclass": 4, "Sex": "male", "Age": 22, "Fare": 7.25, "SibSp": 1, "Parch": 0, "Embarked": "S"},
                {"PassengerId": 2, "Pclass": 1, "Sex": "unknown", "Age": 30, "Fare": 80, "SibSp": 0, "Parch": 0, "Embarked": "C"},
                {"PassengerId": 3, "Pclass": 2, "Sex": "male", "Age": -5, "Fare": "abc", "SibSp": 0, "Parch": 0, "Embarked": "X"},
                {"PassengerId": 4, "Pclass": 1, "Sex": "female", "Age": 30, "Fare": 80, "SibSp": "", "Parch": 0, "Embarked": "S"},
                {"PassengerId": 5, "Pclass": 3, "Sex": "male", "Age": 25, "Fare": 7.8, "SibSp": 0, "Parch": 0, "Embarked": ""},
            ]
        )
        result = validate_passenger_frame(frame)

        self.assertFalse(result.is_valid)
        self.assertIsNone(result.frame)
        self.assertEqual(result.total_rows, 5)

        problems = {(issue.row, issue.column) for issue in result.issues}
        self.assertIn((2, "Pclass"), problems)  # row 1 of the data -> CSV line 2
        self.assertIn((3, "Sex"), problems)
        self.assertIn((4, "Age"), problems)
        self.assertIn((4, "Fare"), problems)
        self.assertIn((4, "Embarked"), problems)
        self.assertIn((5, "SibSp"), problems)
        # CSV line 6 (blank Embarked) is valid and should not produce an issue.
        self.assertNotIn(6, {issue.row for issue in result.issues})
        self.assertEqual(len(result.issues), 6)

        issues_frame = result.issues_frame()
        self.assertEqual(list(issues_frame.columns), ["CSV row", "Column", "Problem"])
        self.assertEqual(len(issues_frame), 6)

    def test_missing_required_columns_are_file_level_errors(self):
        frame = pd.DataFrame([{"PassengerId": 1, "Pclass": 1, "Sex": "female", "Age": 29}])
        result = validate_passenger_frame(frame)

        self.assertFalse(result.is_valid)
        self.assertEqual(len(result.issues), 1)
        issue = result.issues[0]
        self.assertIsNone(issue.row)
        self.assertEqual(issue.column, "File")
        self.assertIn("Fare", issue.message)
        self.assertIn("SibSp", issue.message)
        self.assertIn("Parch", issue.message)
        self.assertIn("Embarked", issue.message)

    def test_empty_file_is_rejected(self):
        result = validate_passenger_frame(pd.DataFrame(columns=["Pclass", "Sex", "Age", "Fare", "SibSp", "Parch", "Embarked"]))
        self.assertFalse(result.is_valid)
        self.assertIn("no passenger rows", result.issues[0].message)

    def test_row_limit_is_enforced(self):
        frame = pd.DataFrame(
            [
                {"Pclass": 1, "Sex": "female", "Age": 29, "Fare": 80, "SibSp": 0, "Parch": 0, "Embarked": "S"},
                {"Pclass": 2, "Sex": "male", "Age": 30, "Fare": 20, "SibSp": 0, "Parch": 0, "Embarked": "C"},
            ]
        )
        result = validate_passenger_frame(frame, max_rows=1)
        self.assertFalse(result.is_valid)
        self.assertIsNone(result.issues[0].row)
        self.assertIn("limit", result.issues[0].message)

    def test_duplicate_columns_are_rejected(self):
        columns = ["Pclass", "Pclass", "Sex", "Age", "Fare", "SibSp", "Parch", "Embarked"]
        values = [[1, 1, "female", 29, 80, 0, 0, "S"]]
        frame = pd.DataFrame(values, columns=columns)
        result = validate_passenger_frame(frame)
        self.assertFalse(result.is_valid)
        self.assertIn("Duplicate", result.issues[0].message)

    def test_extra_columns_are_ignored_by_validation(self):
        frame = valid_frame(PassengerId=[901], Name=["Ada Example"], Ticket=["TEST-1"], Cabin=[None])
        result = validate_passenger_frame(frame)
        self.assertTrue(result.is_valid)
        assert result.frame is not None
        self.assertEqual(
            list(result.frame.columns),
            ["Pclass", "Sex", "Age", "Fare", "SibSp", "Parch", "Embarked"],
        )

    def test_age_and_fare_upper_bounds(self):
        frame = pd.DataFrame(
            [
                {"Pclass": 1, "Sex": "male", "Age": 100.1, "Fare": 1000.1, "SibSp": 0, "Parch": 0, "Embarked": "S"},
            ]
        )
        result = validate_passenger_frame(frame)
        self.assertFalse(result.is_valid)
        columns = {issue.column for issue in result.issues}
        self.assertEqual(columns, {"Age", "Fare"})


if __name__ == "__main__":
    unittest.main()
