"""Concrete data quality check implementations."""

import re
import numpy as np
import pandas as pd
from typing import Dict, Any

from src.base import BaseCheck, CheckResult


class NotNullCheck(BaseCheck):
    def execute(self, df: pd.DataFrame) -> CheckResult:
        failing = int(df[self.column].isnull().sum())
        total = len(df)
        return CheckResult(
            rule_name=self.name, column=self.column, check_type="not_null",
            passed=failing == 0, total_rows=total, failing_rows=failing,
            pass_rate=self._compute_pass_rate(total, failing),
            details=f"{failing} null values found",
        )


class UniqueCheck(BaseCheck):
    def execute(self, df: pd.DataFrame) -> CheckResult:
        duplicates = int(df[self.column].duplicated().sum())
        total = len(df)
        return CheckResult(
            rule_name=self.name, column=self.column, check_type="unique",
            passed=duplicates == 0, total_rows=total, failing_rows=duplicates,
            pass_rate=self._compute_pass_rate(total, duplicates),
            details=f"{duplicates} duplicate values found",
        )


class GreaterThanCheck(BaseCheck):
    def execute(self, df: pd.DataFrame) -> CheckResult:
        threshold = self.rule_config["value"]
        series = pd.to_numeric(df[self.column], errors="coerce")
        failing = int((series <= threshold).sum() + series.isnull().sum())
        total = len(df)
        return CheckResult(
            rule_name=self.name, column=self.column, check_type="greater_than",
            passed=failing == 0, total_rows=total, failing_rows=failing,
            pass_rate=self._compute_pass_rate(total, failing),
            details=f"{failing} values not > {threshold}",
        )


class BetweenCheck(BaseCheck):
    def execute(self, df: pd.DataFrame) -> CheckResult:
        min_val = self.rule_config["min"]
        max_val = self.rule_config["max"]
        series = df[self.column]
        failing = int(((series < min_val) | (series > max_val)).sum())
        total = len(df)
        return CheckResult(
            rule_name=self.name, column=self.column, check_type="between",
            passed=failing == 0, total_rows=total, failing_rows=failing,
            pass_rate=self._compute_pass_rate(total, failing),
            details=f"{failing} values outside [{min_val}, {max_val}]",
        )


class RegexCheck(BaseCheck):
    def execute(self, df: pd.DataFrame) -> CheckResult:
        pattern = self.rule_config["pattern"]
        series = df[self.column].astype(str)
        mask = series.apply(lambda x: bool(re.match(pattern, x)))
        failing = int((~mask).sum())
        total = len(df)
        return CheckResult(
            rule_name=self.name, column=self.column, check_type="regex",
            passed=failing == 0, total_rows=total, failing_rows=failing,
            pass_rate=self._compute_pass_rate(total, failing),
            details=f"{failing} values don't match pattern",
        )


class TypeCheck(BaseCheck):
    def execute(self, df: pd.DataFrame) -> CheckResult:
        expected_type = self.rule_config["dtype"]
        actual_type = str(df[self.column].dtype)
        passed = actual_type == expected_type
        return CheckResult(
            rule_name=self.name, column=self.column, check_type="type",
            passed=passed, total_rows=len(df), failing_rows=0 if passed else len(df),
            pass_rate=1.0 if passed else 0.0,
            details=f"Expected {expected_type}, got {actual_type}",
        )


CHECK_REGISTRY = {
    "not_null": NotNullCheck,
    "unique": UniqueCheck,
    "greater_than": GreaterThanCheck,
    "between": BetweenCheck,
    "regex": RegexCheck,
    "type": TypeCheck,
}


def create_check(rule_config: Dict[str, Any]) -> BaseCheck:
    check_type = rule_config["check"]
    if check_type not in CHECK_REGISTRY:
        raise ValueError(f"Unknown check: {check_type}. Available: {list(CHECK_REGISTRY.keys())}")
    return CHECK_REGISTRY[check_type](rule_config)
