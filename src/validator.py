"""Main validation engine for running quality checks."""

import yaml
import pandas as pd
from typing import List, Dict
from loguru import logger

from src.base import CheckResult
from src.checks import create_check


class DataValidator:
    """Orchestrates data quality validation from config."""

    def __init__(self, config_path="config/quality_rules.yaml"):
        with open(config_path, "r") as f:
            self.config = yaml.safe_load(f)
        self.results: List[CheckResult] = []

    def validate(self, df: pd.DataFrame) -> List[CheckResult]:
        self.results = []
        rules = self.config.get("rules", [])
        logger.info(f"Running {len(rules)} quality checks on {len(df)} rows")

        for rule in rules:
            col = rule.get("column")
            if col and col not in df.columns:
                logger.warning(f"Column '{col}' not found, skipping rule '{rule['name']}'")
                continue
            try:
                check = create_check(rule)
                result = check.execute(df)
                self.results.append(result)
                status = "PASS" if result.passed else "FAIL"
                logger.info(f"  [{status}] {result.rule_name}: {result.details} ({result.pass_rate:.1%})")
            except Exception as e:
                logger.error(f"  [ERROR] {rule['name']}: {e}")
        return self.results

    def summary(self) -> Dict:
        total = len(self.results)
        passed = sum(1 for r in self.results if r.passed)
        failed = total - passed
        avg_rate = sum(r.pass_rate for r in self.results) / total if total > 0 else 0
        return {
            "total_checks": total,
            "passed": passed,
            "failed": failed,
            "overall_pass_rate": round(avg_rate, 4),
            "status": "HEALTHY" if failed == 0 else "ISSUES_FOUND",
        }

    def meets_thresholds(self) -> bool:
        thresholds = self.config.get("thresholds", {})
        for result in self.results:
            if result.check_type == "not_null":
                if result.pass_rate < thresholds.get("completeness", 0.95):
                    return False
            elif result.check_type == "unique":
                if result.pass_rate < thresholds.get("uniqueness", 0.99):
                    return False
        return True
