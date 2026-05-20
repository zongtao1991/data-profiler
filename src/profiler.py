import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime


class DataProfiler:
    """Data profiler for generating comprehensive statistics and insights."""
    
    def __init__(self):
        self.df: Optional[pd.DataFrame] = None
        self.metadata: Optional[Dict[str, Any]] = None
        
    def profile(
        self,
        df: pd.DataFrame,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Generate comprehensive data profile.
        
        Args:
            df: pandas DataFrame to profile
            metadata: Optional metadata from loader
        
        Returns:
            Dictionary containing complete profile information
        """
        self.df = df
        self.metadata = metadata or {}
        
        is_sampled = self.metadata.get('sampled', False)
        sample_size = self.metadata.get('sample_size')
        type_inference_based_on = self.metadata.get('type_inference_based_on')
        
        profile = {
            'basic_stats': self._get_basic_stats(),
            'missing_values': self._get_missing_values(),
            'data_types': self._get_data_types(),
            'column_stats': self._get_column_stats(),
            'outliers': self._detect_outliers(),
            'generated_at': datetime.now().isoformat(),
            'is_sampled': is_sampled,
            'sample_size': sample_size,
            'type_inference_based_on': type_inference_based_on
        }
        
        if is_sampled:
            profile['warning'] = (
                f"⚠️ 本统计基于采样数据（共 {sample_size} 行）。"
                f"类型推断基于 {type_inference_based_on} 行数据。"
                f"如需完整统计，请去掉 --sample 参数。"
            )
        
        return profile
    
    def _get_basic_stats(self) -> Dict[str, Any]:
        """Get basic statistics about the dataset."""
        df = self.df
        metadata = self.metadata
        
        memory_usage = df.memory_usage(deep=True).sum()
        
        stats = {
            'row_count': len(df),
            'column_count': len(df.columns),
            'total_cells': len(df) * len(df.columns),
            'memory_usage_bytes': memory_usage,
            'memory_usage_human': self._format_bytes(memory_usage),
            'duplicate_rows': int(df.duplicated().sum()),
            'file_size_bytes': metadata.get('file_size'),
            'file_format': metadata.get('file_format'),
            'encoding': metadata.get('encoding')
        }
        
        return stats
    
    def _get_missing_values(self) -> Dict[str, Any]:
        """Get missing value statistics."""
        df = self.df
        
        missing_count = df.isna().sum()
        missing_percent = (missing_count / len(df) * 100).round(2)
        
        total_missing = missing_count.sum()
        total_percent = (total_missing / (len(df) * len(df.columns)) * 100).round(2)
        
        by_column = {}
        for col in df.columns:
            by_column[col] = {
                'count': int(missing_count[col]),
                'percent': float(missing_percent[col])
            }
        
        return {
            'total_missing': int(total_missing),
            'total_percent': float(total_percent),
            'by_column': by_column,
            'columns_with_missing': [col for col in df.columns if missing_count[col] > 0]
        }
    
    def _get_data_types(self) -> Dict[str, Any]:
        """Get data type distribution."""
        df = self.df
        metadata = self.metadata
        
        inferred_types = metadata.get('column_types', {})
        type_distribution = {}
        
        for col, type_info in inferred_types.items():
            inferred_type = type_info.get('inferred_type', 'unknown')
            if inferred_type not in type_distribution:
                type_distribution[inferred_type] = []
            type_distribution[inferred_type].append(col)
        
        dtypes_summary = {}
        for col in df.columns:
            dtype = str(df[col].dtype)
            if dtype not in dtypes_summary:
                dtypes_summary[dtype] = []
            dtypes_summary[dtype].append(col)
        
        return {
            'inferred_types': inferred_types,
            'type_distribution': type_distribution,
            'pandas_dtypes': dtypes_summary
        }
    
    def _get_column_stats(self) -> Dict[str, Dict[str, Any]]:
        """Get detailed statistics for each column."""
        df = self.df
        metadata = self.metadata
        inferred_types = metadata.get('column_types', {})
        
        column_stats = {}
        
        for col in df.columns:
            col_data = df[col]
            type_info = inferred_types.get(col, {})
            inferred_type = type_info.get('inferred_type', 'unknown')
            
            stats = {
                'column_name': col,
                'inferred_type': inferred_type,
                'non_null_count': int(col_data.notna().sum()),
                'null_count': int(col_data.isna().sum()),
                'null_percent': float((col_data.isna().sum() / len(df) * 100).round(2)),
                'unique_count': int(col_data.nunique()),
                'unique_percent': float((col_data.nunique() / col_data.notna().sum() * 100).round(2) if col_data.notna().sum() > 0 else 0)
            }
            
            if inferred_type == 'numeric' and pd.api.types.is_numeric_dtype(col_data) and not pd.api.types.is_bool_dtype(col_data):
                stats.update(self._get_numeric_stats(col_data))
            elif inferred_type == 'categorical':
                stats.update(self._get_categorical_stats(col_data))
            elif inferred_type == 'date':
                stats.update(self._get_date_stats(col_data))
            elif inferred_type == 'boolean':
                stats.update(self._get_boolean_stats(col_data))
            else:
                stats.update(self._get_string_stats(col_data))
            
            column_stats[col] = stats
        
        return column_stats
    
    def _get_numeric_stats(self, col_data: pd.Series) -> Dict[str, Any]:
        """Get statistics for numeric columns."""
        valid_data = col_data.dropna()
        
        if len(valid_data) == 0:
            return {}
        
        stats = {
            'mean': float(valid_data.mean()) if not valid_data.empty else None,
            'median': float(valid_data.median()) if not valid_data.empty else None,
            'std': float(valid_data.std()) if not valid_data.empty else None,
            'min': float(valid_data.min()) if not valid_data.empty else None,
            'max': float(valid_data.max()) if not valid_data.empty else None,
            'sum': float(valid_data.sum()) if not valid_data.empty else None,
            'variance': float(valid_data.var()) if not valid_data.empty else None,
            'skewness': float(valid_data.skew()) if not valid_data.empty else None,
            'kurtosis': float(valid_data.kurtosis()) if not valid_data.empty else None,
            'percentiles': {
                'p25': float(valid_data.quantile(0.25)) if not valid_data.empty else None,
                'p50': float(valid_data.quantile(0.50)) if not valid_data.empty else None,
                'p75': float(valid_data.quantile(0.75)) if not valid_data.empty else None,
                'p90': float(valid_data.quantile(0.90)) if not valid_data.empty else None,
                'p99': float(valid_data.quantile(0.99)) if not valid_data.empty else None
            }
        }
        
        return stats
    
    def _get_categorical_stats(self, col_data: pd.Series) -> Dict[str, Any]:
        """Get statistics for categorical columns."""
        valid_data = col_data.dropna()
        
        if len(valid_data) == 0:
            return {}
        
        value_counts = valid_data.value_counts()
        top_10 = value_counts.head(10)
        
        stats = {
            'mode': str(value_counts.index[0]) if len(value_counts) > 0 else None,
            'mode_count': int(value_counts.iloc[0]) if len(value_counts) > 0 else None,
            'top_values': [
                {'value': str(val), 'count': int(count), 'percent': float(count / len(valid_data) * 100)}
                for val, count in top_10.items()
            ],
            'frequency_distribution': {
                str(val): int(count) for val, count in value_counts.items()
            }
        }
        
        return stats
    
    def _get_date_stats(self, col_data: pd.Series) -> Dict[str, Any]:
        """Get statistics for date columns."""
        valid_data = pd.to_datetime(col_data.dropna(), errors='coerce')
        valid_data = valid_data.dropna()
        
        if len(valid_data) == 0:
            return {}
        
        sorted_dates = valid_data.sort_values()
        intervals = sorted_dates.diff().dropna()
        
        stats = {
            'min_date': str(valid_data.min()) if not valid_data.empty else None,
            'max_date': str(valid_data.max()) if not valid_data.empty else None,
            'date_range_days': int((valid_data.max() - valid_data.min()).days) if not valid_data.empty else None,
            'average_interval_days': float(intervals.mean().days) if not intervals.empty else None,
            'interval_distribution': self._get_interval_distribution(intervals)
        }
        
        return stats
    
    def _get_interval_distribution(self, intervals: pd.Series) -> Dict[str, int]:
        """Get distribution of time intervals."""
        if intervals.empty:
            return {}
        
        distribution = {}
        for interval in intervals:
            days = interval.days
            if days < 1:
                key = 'less_than_1_day'
            elif days < 7:
                key = f'{days}_days'
            elif days < 30:
                key = f'{days // 7}_weeks'
            elif days < 365:
                key = f'{days // 30}_months'
            else:
                key = f'{days // 365}_years'
            
            if key not in distribution:
                distribution[key] = 0
            distribution[key] += 1
        
        return distribution
    
    def _get_boolean_stats(self, col_data: pd.Series) -> Dict[str, Any]:
        """Get statistics for boolean columns."""
        valid_data = col_data.dropna()
        
        if len(valid_data) == 0:
            return {}
        
        try:
            bool_series = valid_data.astype(bool)
        except:
            bool_series = valid_data.apply(lambda x: str(x).lower() in ('true', '1', 'yes', 't'))
        
        true_count = int(bool_series.sum())
        false_count = len(bool_series) - true_count
        
        stats = {
            'true_count': true_count,
            'false_count': false_count,
            'true_percent': float(true_count / len(bool_series) * 100) if len(bool_series) > 0 else 0,
            'false_percent': float(false_count / len(bool_series) * 100) if len(bool_series) > 0 else 0
        }
        
        return stats
    
    def _get_string_stats(self, col_data: pd.Series) -> Dict[str, Any]:
        """Get statistics for string columns."""
        valid_data = col_data.dropna().astype(str)
        
        if len(valid_data) == 0:
            return {}
        
        lengths = valid_data.str.len()
        
        stats = {
            'avg_length': float(lengths.mean()) if not lengths.empty else None,
            'min_length': int(lengths.min()) if not lengths.empty else None,
            'max_length': int(lengths.max()) if not lengths.empty else None,
            'median_length': float(lengths.median()) if not lengths.empty else None
        }
        
        return stats
    
    def _detect_outliers(self) -> Dict[str, Dict[str, Any]]:
        """
        Detect outliers using IQR method.
        Outliers are values outside [Q1 - 1.5*IQR, Q3 + 1.5*IQR]
        """
        df = self.df
        metadata = self.metadata
        inferred_types = metadata.get('column_types', {})
        
        outliers = {}
        
        for col in df.columns:
            type_info = inferred_types.get(col, {})
            inferred_type = type_info.get('inferred_type', 'unknown')
            
            if inferred_type != 'numeric' or not pd.api.types.is_numeric_dtype(df[col]) or pd.api.types.is_bool_dtype(df[col]):
                continue
            
            col_data = df[col].dropna()
            
            if len(col_data) == 0:
                continue
            
            q1 = col_data.quantile(0.25)
            q3 = col_data.quantile(0.75)
            iqr = q3 - q1
            
            lower_bound = q1 - 1.5 * iqr
            upper_bound = q3 + 1.5 * iqr
            
            outlier_mask = (col_data < lower_bound) | (col_data > upper_bound)
            outlier_values = col_data[outlier_mask]
            
            if len(outlier_values) > 0:
                outliers[col] = {
                    'method': 'IQR',
                    'q1': float(q1),
                    'q3': float(q3),
                    'iqr': float(iqr),
                    'lower_bound': float(lower_bound),
                    'upper_bound': float(upper_bound),
                    'outlier_count': int(len(outlier_values)),
                    'outlier_percent': float(len(outlier_values) / len(col_data) * 100),
                    'sample_outliers': [float(x) for x in outlier_values.head(10).tolist()]
                }
        
        return outliers
    
    def _format_bytes(self, bytes_val: int) -> str:
        """Format bytes to human-readable string."""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if bytes_val < 1024:
                return f"{bytes_val:.2f} {unit}"
            bytes_val /= 1024
        return f"{bytes_val:.2f} PB"


def profile_data(
    df: pd.DataFrame,
    metadata: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """Convenience function to profile data."""
    profiler = DataProfiler()
    return profiler.profile(df, metadata)
