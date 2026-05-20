import os
import sys
import tempfile
import pandas as pd
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(__file__)), 'src'))

from loader import DataLoader, load_data


class TestDataLoader:
    """Tests for DataLoader class."""
    
    def setup_method(self):
        """Setup test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.loader = DataLoader()
    
    def teardown_method(self):
        """Clean up test fixtures."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_load_csv_basic(self):
        """Test loading a basic CSV file."""
        csv_content = """id,name,age,score
1,Alice,25,95.5
2,Bob,30,87.0
3,Charlie,35,92.3
"""
        csv_path = os.path.join(self.temp_dir, 'test.csv')
        with open(csv_path, 'w', encoding='utf-8') as f:
            f.write(csv_content)
        
        df, metadata = self.loader.load(csv_path)
        
        assert len(df) == 3
        assert len(df.columns) == 4
        assert 'id' in df.columns
        assert 'name' in df.columns
        assert 'age' in df.columns
        assert 'score' in df.columns
        
        assert metadata['row_count'] == 3
        assert metadata['column_count'] == 4
        assert metadata['file_format'] == 'csv'
    
    def test_load_json_basic(self):
        """Test loading a basic JSON file."""
        json_content = '''[
            {"id": 1, "name": "Alice", "age": 25},
            {"id": 2, "name": "Bob", "age": 30},
            {"id": 3, "name": "Charlie", "age": 35}
        ]'''
        json_path = os.path.join(self.temp_dir, 'test.json')
        with open(json_path, 'w', encoding='utf-8') as f:
            f.write(json_content)
        
        df, metadata = self.loader.load(json_path)
        
        assert len(df) == 3
        assert len(df.columns) == 3
        assert metadata['file_format'] == 'json'
    
    def test_load_jsonl_basic(self):
        """Test loading a basic JSON Lines file."""
        jsonl_content = '''{"id": 1, "name": "Alice", "age": 25}
{"id": 2, "name": "Bob", "age": 30}
{"id": 3, "name": "Charlie", "age": 35}

{"id": 4, "name": "Diana", "age": 28}
'''
        jsonl_path = os.path.join(self.temp_dir, 'test.jsonl')
        with open(jsonl_path, 'w', encoding='utf-8') as f:
            f.write(jsonl_content)
        
        df, metadata = self.loader.load(jsonl_path)
        
        assert len(df) == 4
        assert metadata['file_format'] == 'jsonl'
    
    def test_sampling(self):
        """Test sampling functionality."""
        csv_content = """id,name
1,Alice
2,Bob
3,Charlie
4,Diana
5,Eve
"""
        csv_path = os.path.join(self.temp_dir, 'test.csv')
        with open(csv_path, 'w', encoding='utf-8') as f:
            f.write(csv_content)
        
        df, metadata = self.loader.load(csv_path, sample=3)
        
        assert len(df) == 3
        assert metadata['sampled'] == True
        assert metadata['sample_size'] == 3
    
    def test_missing_values_handling(self):
        """Test that various missing value indicators are recognized."""
        csv_content = """id,value,notes
1,10,hello
2,N/A,world
3,,foo
4,null,bar
5,--,baz
"""
        csv_path = os.path.join(self.temp_dir, 'test.csv')
        with open(csv_path, 'w', encoding='utf-8') as f:
            f.write(csv_content)
        
        df, metadata = self.loader.load(csv_path)
        
        null_count = df['value'].isna().sum()
        assert null_count == 4
    
    def test_infer_column_types(self):
        """Test column type inference."""
        csv_content = """id,name,age,score,created_at,status,is_active
1,Alice,25,95.5,2023-01-15,active,true
2,Bob,30,87.0,2023-02-20,inactive,false
3,Charlie,35,92.3,2023-03-10,pending,true
"""
        csv_path = os.path.join(self.temp_dir, 'test.csv')
        with open(csv_path, 'w', encoding='utf-8') as f:
            f.write(csv_content)
        
        df, metadata = self.loader.load(csv_path)
        column_types = metadata['column_types']
        
        assert 'id' in column_types
        assert 'name' in column_types
        assert 'age' in column_types
        assert 'score' in column_types


class TestLoadDataFunction:
    """Tests for load_data convenience function."""
    
    def setup_method(self):
        self.temp_dir = tempfile.mkdtemp()
    
    def teardown_method(self):
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_load_data_returns_tuple(self):
        """Test that load_data returns a tuple of (df, metadata)."""
        csv_content = """id,name
1,Alice
"""
        csv_path = os.path.join(self.temp_dir, 'test.csv')
        with open(csv_path, 'w', encoding='utf-8') as f:
            f.write(csv_content)
        
        result = load_data(csv_path)
        
        assert isinstance(result, tuple)
        assert len(result) == 2
        assert isinstance(result[0], pd.DataFrame)
        assert isinstance(result[1], dict)
