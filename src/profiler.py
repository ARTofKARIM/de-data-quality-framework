"""Data profiling module for automated dataset analysis."""

import pandas as pd
import numpy as np
from typing import Dict, Any


class DataProfiler:
    """Generates comprehensive statistical profiles of datasets."""

    def __init__(self):
        self.profile = {}

    def profile_dataset(self, df: pd.DataFrame) -> Dict[str, Any]:
        self.profile = {
            "overview": self._overview(df),
            "columns": {col: self._profile_column(df[col]) for col in df.columns},
            "correlations": self._correlations(df),
        }
        return self.profile

    def _overview(self, df: pd.DataFrame) -> Dict:
        return {
            "rows": len(df),
            "columns": len(df.columns),
            "memory_mb": round(df.memory_usage(deep=True).sum() / 1e6, 2),
            "duplicates": int(df.duplicated().sum()),
            "total_missing": int(df.isnull().sum().sum()),
            "missing_pct": round(df.isnull().sum().sum() / (len(df) * len(df.columns)) * 100, 2),
        }

    def _profile_column(self, series: pd.Series) -> Dict:
        profile = {
            "dtype": str(series.dtype),
            "count": int(series.count()),
            "missing": int(series.isnull().sum()),
            "missing_pct": round(series.isnull().mean() * 100, 2),
            "unique": int(series.nunique()),
        }
        if pd.api.types.is_numeric_dtype(series):
            profile.update({
                "mean": round(float(series.mean()), 4),
                "std": round(float(series.std()), 4),
                "min": float(series.min()),
                "max": float(series.max()),
                "median": float(series.median()),
                "q25": float(series.quantile(0.25)),
                "q75": float(series.quantile(0.75)),
                "skew": round(float(series.skew()), 4),
                "zeros": int((series == 0).sum()),
            })
        elif pd.api.types.is_string_dtype(series) or pd.api.types.is_object_dtype(series):
            profile.update({
                "avg_length": round(series.dropna().str.len().mean(), 2),
                "max_length": int(series.dropna().str.len().max()) if len(series.dropna()) > 0 else 0,
                "top_values": series.value_counts().head(5).to_dict(),
            })
        return profile

    def _correlations(self, df: pd.DataFrame) -> Dict:
        numeric = df.select_dtypes(include=[np.number])
        if numeric.shape[1] < 2:
            return {}
        corr = numeric.corr()
        high_corr = []
        for i in range(len(corr.columns)):
            for j in range(i + 1, len(corr.columns)):
                val = corr.iloc[i, j]
                if abs(val) > 0.7:
                    high_corr.append({
                        "col1": corr.columns[i],
                        "col2": corr.columns[j],
                        "correlation": round(val, 4),
                    })
        return {"high_correlations": high_corr}
