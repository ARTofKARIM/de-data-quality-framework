# Data Quality Framework

A configurable data quality validation framework for automated data profiling, rule-based quality checks, and report generation. Designed for ETL pipeline integration and data governance workflows.

## Architecture

```
de-data-quality-framework/
├── src/
│   ├── base.py        # Abstract check classes and CheckResult dataclass
│   ├── checks.py      # NotNull, Unique, GreaterThan, Regex, Between, Type checks
│   ├── profiler.py    # Automated dataset profiling and statistics
│   ├── validator.py   # Validation engine with config-driven rule execution
│   └── reporter.py    # HTML and JSON report generation
├── config/
│   └── quality_rules.yaml  # Declarative quality rule definitions
├── tests/test_checks.py
└── main.py
```

## Quality Checks

| Check | Description | Example |
|-------|-------------|---------|
| not_null | No missing values | Primary keys |
| unique | No duplicates | IDs, emails |
| greater_than | Values above threshold | Amounts > 0 |
| between | Values in range | Dates, ages |
| regex | Pattern matching | Emails, phones |
| type | Data type validation | Numeric columns |

## Installation

```bash
git clone https://github.com/mouachiqab/de-data-quality-framework.git
cd de-data-quality-framework
pip install -r requirements.txt
```

## Usage

```bash
python main.py --data data/sales.csv --config config/quality_rules.yaml --report both --profile
```

## Technologies

- Python 3.9+, pandas, loguru, PyYAML, Jinja2, pytest












