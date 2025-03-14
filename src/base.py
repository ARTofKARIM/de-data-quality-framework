"""Base classes for data quality checks."""

from abc import ABC, abstractmethod
import pandas as pd
from typing import Any, Dict
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class CheckResult:
    """Result of a single data quality check."""
    rule_name: str
    column: str
    check_type: str
    passed: bool
    total_rows: int
    failing_rows: int
    pass_rate: float
    details: str = ""
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


class BaseCheck(ABC):
    """Abstract base class for quality checks."""

    def __init__(self, rule_config: Dict[str, Any]):
        self.rule_config = rule_config
        self.name = rule_config.get("name", "unnamed")
        self.column = rule_config.get("column")

    @abstractmethod
    def execute(self, df: pd.DataFrame) -> CheckResult:
        pass

    def _compute_pass_rate(self, total: int, failing: int) -> float:
        if total == 0:
            return 1.0
        return (total - failing) / total
