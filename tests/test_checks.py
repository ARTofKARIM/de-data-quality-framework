"""Unit tests for data quality checks."""

import unittest
import pandas as pd
from src.checks import NotNullCheck, UniqueCheck, GreaterThanCheck, RegexCheck


class TestNotNullCheck(unittest.TestCase):
    def test_all_present(self):
        df = pd.DataFrame({"id": [1, 2, 3]})
        check = NotNullCheck({"name": "test", "column": "id", "check": "not_null"})
        result = check.execute(df)
        self.assertTrue(result.passed)

    def test_has_nulls(self):
        df = pd.DataFrame({"id": [1, None, 3]})
        check = NotNullCheck({"name": "test", "column": "id", "check": "not_null"})
        result = check.execute(df)
        self.assertFalse(result.passed)
        self.assertEqual(result.failing_rows, 1)


class TestUniqueCheck(unittest.TestCase):
    def test_all_unique(self):
        df = pd.DataFrame({"id": [1, 2, 3]})
        check = UniqueCheck({"name": "test", "column": "id", "check": "unique"})
        result = check.execute(df)
        self.assertTrue(result.passed)

    def test_has_duplicates(self):
        df = pd.DataFrame({"id": [1, 1, 3]})
        check = UniqueCheck({"name": "test", "column": "id", "check": "unique"})
        result = check.execute(df)
        self.assertFalse(result.passed)


class TestGreaterThanCheck(unittest.TestCase):
    def test_all_positive(self):
        df = pd.DataFrame({"amount": [10, 20, 30]})
        check = GreaterThanCheck({"name": "test", "column": "amount", "check": "greater_than", "value": 0})
        result = check.execute(df)
        self.assertTrue(result.passed)

    def test_has_negative(self):
        df = pd.DataFrame({"amount": [-5, 20, 30]})
        check = GreaterThanCheck({"name": "test", "column": "amount", "check": "greater_than", "value": 0})
        result = check.execute(df)
        self.assertFalse(result.passed)


class TestRegexCheck(unittest.TestCase):
    def test_valid_emails(self):
        df = pd.DataFrame({"email": ["a@b.com", "x@y.org"]})
        check = RegexCheck({"name": "test", "column": "email", "check": "regex", "pattern": r"^[\w.+-]+@[\w-]+\.[\w.]+$"})
        result = check.execute(df)
        self.assertTrue(result.passed)


if __name__ == "__main__":
    unittest.main()
