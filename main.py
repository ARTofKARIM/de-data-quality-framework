"""Entry point for data quality validation."""

import argparse
import pandas as pd
from loguru import logger
from src.validator import DataValidator
from src.profiler import DataProfiler
from src.reporter import QualityReporter


def main():
    parser = argparse.ArgumentParser(description="Data Quality Framework")
    parser.add_argument("--data", required=True, help="Path to CSV dataset")
    parser.add_argument("--config", default="config/quality_rules.yaml")
    parser.add_argument("--report", choices=["html", "json", "both"], default="both")
    parser.add_argument("--profile", action="store_true", help="Generate data profile")
    args = parser.parse_args()

    df = pd.read_csv(args.data)
    logger.info(f"Loaded dataset: {df.shape[0]} rows, {df.shape[1]} columns")

    if args.profile:
        profiler = DataProfiler()
        profile = profiler.profile_dataset(df)
        logger.info(f"Profile: {profile['overview']}")

    validator = DataValidator(args.config)
    results = validator.validate(df)
    summary = validator.summary()

    reporter = QualityReporter()
    dataset_name = args.data.split("/")[-1].replace(".csv", "")
    if args.report in ["html", "both"]:
        reporter.generate_html(results, summary, dataset_name)
    if args.report in ["json", "both"]:
        reporter.generate_json(results, summary, dataset_name)

    print(f"\nQuality Summary: {summary['status']}")
    print(f"  Passed: {summary['passed']}/{summary['total_checks']}")
    print(f"  Overall: {summary['overall_pass_rate']:.1%}")
    return 0 if validator.meets_thresholds() else 1


if __name__ == "__main__":
    exit(main())
