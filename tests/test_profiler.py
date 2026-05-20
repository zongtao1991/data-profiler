import os
import sys
import pandas as pd
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(__file__)), 'src'))

from profiler import DataProfiler, profile_data


class TestDataProfiler:
    """Tests for DataProfiler class."""
    
    def setup_method(self):
        """Setup test fixtures."""
        self.profiler = DataProfiler()
    
    def test_profile_basic_stats(self):
        """Test basic statistics generation."""
        data = {
            'id': [1, 2, 3, 4, 5],
            'name': ['Alice', 'Bob', 'Charlie', 'Diana', 'Eve'],
            'age': [25, 30, 35, 40, 45],
            'score': [95.5, 87.0, 92.3, 88.5, 91.0]
        }
        df = pd.DataFrame(data)
        
        result = self.profiler.profile(df)
        
        assert 'basic_stats' in result
        basic_stats = result['basic_stats']
        
        assert basic_stats['row_count'] == 5
        assert basic_stats['column_count'] == 4
        assert basic_stats['total_cells'] == 20
        assert 'memory_usage_bytes' in basic_stats
        assert 'memory_usage_human' in basic_stats
    
    def test_profile_missing_values(self):
        """Test missing value statistics."""
        data = {
            'id': [1, 2, 3, 4, 5],
            'name': ['Alice', None, 'Charlie', None, 'Eve'],
            'age': [25, 30, None, 40, None],
            'score': [95.5, None, None, None, 91.0]
        }
        df = pd.DataFrame(data)
        
        result = self.profiler.profile(df)
        
        assert 'missing_values' in result
        missing = result['missing_values']
        
        assert missing['total_missing'] == 7
        assert missing['total_percent'] == 35.0
        
        assert 'by_column' in missing
        by_col = missing['by_column']
        
        assert by_col['name']['count'] == 2
        assert by_col['age']['count'] == 2
        assert by_col['score']['count'] == 3
    
    def test_profile_column_stats(self):
        """Test column statistics generation."""
        data = {
            'id': [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
            'numeric': [10, 20, 30, 40, 50, 60, 70, 80, 90, 100],
            'categorical': ['A', 'B', 'A', 'B', 'A', 'B', 'A', 'B', 'A', 'B']
        }
        df = pd.DataFrame(data)
        
        metadata = {
            'column_types': {
                'id': {'inferred_type': 'numeric', 'confidence': 0.95},
                'numeric': {'inferred_type': 'numeric', 'confidence': 0.95},
                'categorical': {'inferred_type': 'categorical', 'confidence': 0.9}
            }
        }
        
        result = self.profiler.profile(df, metadata)
        
        assert 'column_stats' in result
        col_stats = result['column_stats']
        
        assert 'numeric' in col_stats
        numeric_stats = col_stats['numeric']
        
        assert numeric_stats['mean'] == 55.0
        assert numeric_stats['median'] == 55.0
        assert numeric_stats['min'] == 10
        assert numeric_stats['max'] == 100
        
        assert 'percentiles' in numeric_stats
        percentiles = numeric_stats['percentiles']
        assert percentiles['p25'] == 32.5
        assert percentiles['p50'] == 55.0
        assert percentiles['p75'] == 77.5
    
    def test_outlier_detection(self):
        """Test outlier detection using IQR method."""
        data = {
            'normal': [10, 12, 11, 13, 12, 11, 14, 10, 12, 11],
            'with_outliers': [10, 12, 11, 13, 12, 11, 14, 10, 100, 0]
        }
        df = pd.DataFrame(data)
        
        metadata = {
            'column_types': {
                'normal': {'inferred_type': 'numeric', 'confidence': 0.95},
                'with_outliers': {'inferred_type': 'numeric', 'confidence': 0.95}
            }
        }
        
        result = self.profiler.profile(df, metadata)
        
        assert 'outliers' in result
        outliers = result['outliers']
        
        assert 'normal' not in outliers
        assert 'with_outliers' in outliers
        
        outlier_info = outliers['with_outliers']
        assert outlier_info['outlier_count'] >= 1
        assert outlier_info['method'] == 'IQR'


class TestProfileDataFunction:
    """Tests for profile_data convenience function."""
    
    def test_profile_data_returns_dict(self):
        """Test that profile_data returns a dictionary."""
        data = {
            'id': [1, 2, 3],
            'name': ['Alice', 'Bob', 'Charlie']
        }
        df = pd.DataFrame(data)
        
        result = profile_data(df)
        
        assert isinstance(result, dict)
        assert 'basic_stats' in result
        assert 'generated_at' in result
