"""Quality report generation module."""

import os
import json
from typing import List
from datetime import datetime
from src.base import CheckResult


class QualityReporter:
    """Generates quality reports in multiple formats."""

    def __init__(self, output_dir="reports/"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def generate_html(self, results: List[CheckResult], summary: dict, dataset_name="dataset"):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        rows_html = ""
        for r in results:
            color = "#d4edda" if r.passed else "#f8d7da"
            rows_html += f"""<tr style="background:{color}">
                <td>{r.rule_name}</td><td>{r.column}</td><td>{r.check_type}</td>
                <td>{"PASS" if r.passed else "FAIL"}</td><td>{r.pass_rate:.1%}</td>
                <td>{r.failing_rows}/{r.total_rows}</td><td>{r.details}</td></tr>"""

        html = f"""<!DOCTYPE html><html><head><title>Quality Report</title>
        <style>body{{font-family:Arial;margin:20px}}table{{border-collapse:collapse;width:100%}}
        td,th{{border:1px solid #ddd;padding:8px;text-align:left}}th{{background:#4CAF50;color:white}}
        .summary{{background:#f5f5f5;padding:15px;border-radius:5px;margin:15px 0}}</style></head>
        <body><h1>Data Quality Report: {dataset_name}</h1><p>Generated: {timestamp}</p>
        <div class="summary"><h2>Summary</h2>
        <p>Total Checks: {summary['total_checks']} | Passed: {summary['passed']} | Failed: {summary['failed']}</p>
        <p>Overall Pass Rate: {summary['overall_pass_rate']:.1%} | Status: {summary['status']}</p></div>
        <table><tr><th>Rule</th><th>Column</th><th>Check</th><th>Status</th><th>Pass Rate</th>
        <th>Failing</th><th>Details</th></tr>{rows_html}</table></body></html>"""

        path = os.path.join(self.output_dir, f"quality_report_{dataset_name}.html")
        with open(path, "w") as f:
            f.write(html)
        print(f"HTML report saved: {path}")

    def generate_json(self, results: List[CheckResult], summary: dict, dataset_name="dataset"):
        report = {
            "timestamp": datetime.now().isoformat(),
            "dataset": dataset_name,
            "summary": summary,
            "checks": [
                {"rule": r.rule_name, "column": r.column, "type": r.check_type,
                 "passed": r.passed, "pass_rate": r.pass_rate, "failing": r.failing_rows,
                 "total": r.total_rows, "details": r.details}
                for r in results
            ],
        }
        path = os.path.join(self.output_dir, f"quality_report_{dataset_name}.json")
        with open(path, "w") as f:
            json.dump(report, f, indent=2)
        print(f"JSON report saved: {path}")
