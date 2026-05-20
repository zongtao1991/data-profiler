import pandas as pd
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime


class DataComparator:
    """Comparator for comparing two data files."""
    
    def __init__(self):
        pass
    
    def compare(
        self,
        df1: pd.DataFrame,
        df2: pd.DataFrame,
        metadata1: Optional[Dict[str, Any]] = None,
        metadata2: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Compare two dataframes and generate a comparison report.
        
        Args:
            df1: First dataframe (baseline)
            df2: Second dataframe (comparison)
            metadata1: Metadata from first file
            metadata2: Metadata from second file
        
        Returns:
            Dictionary containing comparison results
        """
        metadata1 = metadata1 or {}
        metadata2 = metadata2 or {}
        
        comparison = {
            'file1_info': self._get_file_info(df1, metadata1, 'file1'),
            'file2_info': self._get_file_info(df2, metadata2, 'file2'),
            'structural_differences': self._compare_structure(df1, df2, metadata1, metadata2),
            'metric_differences': self._compare_metrics(df1, df2),
            'column_comparison': self._compare_columns(df1, df2),
            'generated_at': datetime.now().isoformat()
        }
        
        comparison['has_differences'] = (
            comparison['structural_differences']['has_differences'] or
            comparison['metric_differences']['has_differences']
        )
        
        return comparison
    
    def _get_file_info(
        self,
        df: pd.DataFrame,
        metadata: Dict[str, Any],
        label: str
    ) -> Dict[str, Any]:
        """Get basic file information."""
        return {
            'label': label,
            'row_count': len(df),
            'column_count': len(df.columns),
            'columns': list(df.columns),
            'file_path': metadata.get('file_path'),
            'file_format': metadata.get('file_format'),
            'encoding': metadata.get('encoding'),
            'file_size_bytes': metadata.get('file_size')
        }
    
    def _compare_structure(
        self,
        df1: pd.DataFrame,
        df2: pd.DataFrame,
        metadata1: Dict[str, Any],
        metadata2: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Compare structural differences (columns, types)."""
        cols1 = set(df1.columns)
        cols2 = set(df2.columns)
        
        columns_only_in_1 = list(cols1 - cols2)
        columns_only_in_2 = list(cols2 - cols1)
        common_columns = list(cols1 & cols2)
        
        type_info1 = metadata1.get('column_types', {})
        type_info2 = metadata2.get('column_types', {})
        
        type_differences = []
        for col in common_columns:
            type1 = type_info1.get(col, {}).get('inferred_type', 'unknown')
            type2 = type_info2.get(col, {}).get('inferred_type', 'unknown')
            
            if type1 != type2:
                type_differences.append({
                    'column': col,
                    'type_file1': type1,
                    'type_file2': type2
                })
        
        has_differences = (
            len(columns_only_in_1) > 0 or
            len(columns_only_in_2) > 0 or
            len(type_differences) > 0
        )
        
        return {
            'has_differences': has_differences,
            'columns_only_in_file1': columns_only_in_1,
            'columns_only_in_file2': columns_only_in_2,
            'common_columns': common_columns,
            'type_differences': type_differences,
            'column_count_file1': len(cols1),
            'column_count_file2': len(cols2)
        }
    
    def _compare_metrics(
        self,
        df1: pd.DataFrame,
        df2: pd.DataFrame
    ) -> Dict[str, Any]:
        """Compare metrics like row count, missing rates, etc."""
        row_count1 = len(df1)
        row_count2 = len(df2)
        row_count_diff = row_count2 - row_count1
        row_count_change_pct = (row_count_diff / row_count1 * 100) if row_count1 > 0 else 0
        
        missing_count1 = df1.isna().sum().sum()
        missing_count2 = df2.isna().sum().sum()
        
        total_cells1 = row_count1 * len(df1.columns)
        total_cells2 = row_count2 * len(df2.columns)
        
        missing_rate1 = (missing_count1 / total_cells1 * 100) if total_cells1 > 0 else 0
        missing_rate2 = (missing_count2 / total_cells2 * 100) if total_cells2 > 0 else 0
        missing_rate_diff = missing_rate2 - missing_rate1
        
        duplicate_count1 = int(df1.duplicated().sum())
        duplicate_count2 = int(df2.duplicated().sum())
        
        duplicate_rate1 = (duplicate_count1 / row_count1 * 100) if row_count1 > 0 else 0
        duplicate_rate2 = (duplicate_count2 / row_count2 * 100) if row_count2 > 0 else 0
        
        has_differences = (
            row_count1 != row_count2 or
            missing_rate1 != missing_rate2 or
            duplicate_count1 != duplicate_count2
        )
        
        return {
            'has_differences': has_differences,
            'row_count': {
                'file1': row_count1,
                'file2': row_count2,
                'difference': row_count_diff,
                'change_percent': round(row_count_change_pct, 2)
            },
            'missing_values': {
                'count_file1': int(missing_count1),
                'count_file2': int(missing_count2),
                'rate_file1': round(missing_rate1, 2),
                'rate_file2': round(missing_rate2, 2),
                'rate_difference': round(missing_rate_diff, 2)
            },
            'duplicates': {
                'count_file1': duplicate_count1,
                'count_file2': duplicate_count2,
                'rate_file1': round(duplicate_rate1, 2),
                'rate_file2': round(duplicate_rate2, 2)
            }
        }
    
    def _compare_columns(
        self,
        df1: pd.DataFrame,
        df2: pd.DataFrame
    ) -> Dict[str, Dict[str, Any]]:
        """Compare individual columns in detail."""
        cols1 = set(df1.columns)
        cols2 = set(df2.columns)
        common_columns = list(cols1 & cols2)
        
        column_comparison = {}
        
        for col in common_columns:
            col1 = df1[col]
            col2 = df2[col]
            
            comparison = {
                'column_name': col,
                'null_count': {
                    'file1': int(col1.isna().sum()),
                    'file2': int(col2.isna().sum())
                },
                'null_percent': {
                    'file1': float(col1.isna().sum() / len(col1) * 100) if len(col1) > 0 else 0,
                    'file2': float(col2.isna().sum() / len(col2) * 100) if len(col2) > 0 else 0
                },
                'unique_count': {
                    'file1': int(col1.nunique()),
                    'file2': int(col2.nunique())
                }
            }
            
            if pd.api.types.is_numeric_dtype(col1) and pd.api.types.is_numeric_dtype(col2):
                valid1 = col1.dropna()
                valid2 = col2.dropna()
                
                if len(valid1) > 0 and len(valid2) > 0:
                    comparison['numeric_stats'] = {
                        'mean': {
                            'file1': float(valid1.mean()),
                            'file2': float(valid2.mean())
                        },
                        'median': {
                            'file1': float(valid1.median()),
                            'file2': float(valid2.median())
                        },
                        'std': {
                            'file1': float(valid1.std()),
                            'file2': float(valid2.std())
                        },
                        'min': {
                            'file1': float(valid1.min()),
                            'file2': float(valid2.min())
                        },
                        'max': {
                            'file1': float(valid1.max()),
                            'file2': float(valid2.max())
                        }
                    }
            
            column_comparison[col] = comparison
        
        return column_comparison


def compare_data(
    df1: pd.DataFrame,
    df2: pd.DataFrame,
    metadata1: Optional[Dict[str, Any]] = None,
    metadata2: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """Convenience function to compare two dataframes."""
    comparator = DataComparator()
    return comparator.compare(df1, df2, metadata1, metadata2)
