import os
import re
import chardet
import pandas as pd
import csv
import json
from typing import Optional, Iterator, Tuple, Dict, Any, List


class DataLoader:
    """Data loader for CSV, JSON, and JSON Lines files with automatic detection."""
    
    DEFAULT_NA_VALUES = ["", "N/A", "NA", "null", "NULL", "--", "nan", "NaN"]
    
    def __init__(self):
        self.file_path: Optional[str] = None
        self.encoding: Optional[str] = None
        self.encoding_confidence: float = 1.0
        self.delimiter: Optional[str] = None
        self.file_format: Optional[str] = None
        
    def detect_encoding(self, file_path: str, sample_size: int = 100000) -> Tuple[str, float]:
        """Detect file encoding using chardet."""
        with open(file_path, 'rb') as f:
            raw_data = f.read(sample_size)
            result = chardet.detect(raw_data)
            encoding = result['encoding'] if result['encoding'] else 'utf-8'
            confidence = result['confidence']
            
            if confidence < 0.7:
                encoding = 'utf-8'
                print(f"Warning: Encoding detection confidence ({confidence:.2f}) is low. Falling back to UTF-8.")
            
            return encoding, confidence
    
    def detect_csv_delimiter(self, file_path: str, encoding: str) -> str:
        """Detect CSV delimiter (comma, tab, semicolon)."""
        with open(file_path, 'r', encoding=encoding, errors='replace') as f:
            sample = f.read(10000)
            sniffer = csv.Sniffer()
            try:
                dialect = sniffer.sniff(sample)
                return dialect.delimiter
            except csv.Error:
                comma_count = sample.count(',')
                tab_count = sample.count('\t')
                semicolon_count = sample.count(';')
                
                if tab_count > comma_count and tab_count > semicolon_count:
                    return '\t'
                elif semicolon_count > comma_count:
                    return ';'
                else:
                    return ','
    
    def detect_file_format(self, file_path: str) -> str:
        """Detect file format from extension or content."""
        ext = os.path.splitext(file_path)[1].lower()
        
        if ext == '.csv':
            return 'csv'
        elif ext == '.json':
            with open(file_path, 'rb') as f:
                first_char = f.read(1).decode('utf-8', errors='ignore').strip()
                if first_char == '[':
                    return 'json'
                else:
                    return 'jsonl'
        elif ext in ('.jsonl', '.ndjson'):
            return 'jsonl'
        else:
            with open(file_path, 'rb') as f:
                first_line = f.readline().decode('utf-8', errors='ignore').strip()
                try:
                    json.loads(first_line)
                    return 'jsonl'
                except json.JSONDecodeError:
                    if ',' in first_line or ';' in first_line or '\t' in first_line:
                        return 'csv'
                    else:
                        raise ValueError(f"Unable to detect file format for {file_path}")
    
    def load_csv(
        self,
        file_path: str,
        encoding: str,
        delimiter: str,
        sample: Optional[int] = None,
        chunk: Optional[int] = None
    ) -> pd.DataFrame:
        """Load CSV file with options for sampling and chunking."""
        if chunk:
            chunks = pd.read_csv(
                file_path,
                encoding=encoding,
                delimiter=delimiter,
                na_values=self.DEFAULT_NA_VALUES,
                keep_default_na=True,
                chunksize=chunk
            )
            if sample:
                result = []
                total_rows = 0
                for chunk_df in chunks:
                    if total_rows + len(chunk_df) > sample:
                        result.append(chunk_df.head(sample - total_rows))
                        break
                    result.append(chunk_df)
                    total_rows += len(chunk_df)
                return pd.concat(result, ignore_index=True)
            return pd.concat(chunks, ignore_index=True)
        else:
            df = pd.read_csv(
                file_path,
                encoding=encoding,
                delimiter=delimiter,
                na_values=self.DEFAULT_NA_VALUES,
                keep_default_na=True,
                nrows=sample
            )
            return df
    
    def load_json(
        self,
        file_path: str,
        encoding: str,
        sample: Optional[int] = None
    ) -> pd.DataFrame:
        """Load JSON file (array format)."""
        with open(file_path, 'r', encoding=encoding, errors='replace') as f:
            data = json.load(f)
        
        if sample:
            data = data[:sample]
        
        df = pd.DataFrame(data)
        for na_val in self.DEFAULT_NA_VALUES:
            df = df.replace(na_val, pd.NA)
        
        return df
    
    def load_jsonl(
        self,
        file_path: str,
        encoding: str,
        sample: Optional[int] = None,
        chunk: Optional[int] = None
    ) -> pd.DataFrame:
        """Load JSON Lines file."""
        data = []
        with open(file_path, 'r', encoding=encoding, errors='replace') as f:
            for i, line in enumerate(f):
                line = line.strip()
                if not line:
                    continue
                
                try:
                    record = json.loads(line)
                    data.append(record)
                    
                    if sample and len(data) >= sample:
                        break
                except json.JSONDecodeError:
                    continue
        
        df = pd.DataFrame(data)
        for na_val in self.DEFAULT_NA_VALUES:
            df = df.replace(na_val, pd.NA)
        
        return df
    
    def _is_phone_number(self, value: Any) -> bool:
        """Check if value is a phone number (1开头的11位连续数字)."""
        if value is None or pd.isna(value):
            return False
        
        value_str = str(value).strip()
        
        phone_pattern = r'^1\d{10}$'
        if re.match(phone_pattern, value_str):
            return True
        
        phone_pattern_with_space = r'^1\d{2}\s?\d{4}\s?\d{4}$'
        if re.match(phone_pattern_with_space, value_str):
            return True
        
        return False
    
    def infer_column_types(self, df: pd.DataFrame) -> Dict[str, Dict[str, Any]]:
        """Infer data types for each column with confidence scores."""
        type_info = {}
        
        for col in df.columns:
            col_data = df[col].dropna()
            
            if len(col_data) == 0:
                type_info[col] = {
                    'inferred_type': 'unknown',
                    'confidence': 0.0,
                    'original_dtype': str(df[col].dtype)
                }
                continue
            
            phone_count = sum(self._is_phone_number(val) for val in col_data.head(100))
            phone_ratio = phone_count / min(len(col_data), 100)
            
            if phone_ratio > 0.8:
                type_info[col] = {
                    'inferred_type': 'string',
                    'confidence': 0.95,
                    'original_dtype': str(df[col].dtype),
                    'is_phone_number': True
                }
                continue
            
            if pd.api.types.is_bool_dtype(col_data):
                type_info[col] = {
                    'inferred_type': 'boolean',
                    'confidence': 0.95,
                    'original_dtype': str(df[col].dtype)
                }
                continue
            
            is_numeric = pd.api.types.is_numeric_dtype(col_data)
            
            if is_numeric:
                type_info[col] = {
                    'inferred_type': 'numeric',
                    'confidence': 0.95,
                    'original_dtype': str(df[col].dtype)
                }
                continue
            
            try:
                date_series = pd.to_datetime(col_data, errors='coerce')
                valid_dates = date_series.notna().sum()
                date_ratio = valid_dates / len(col_data)
                
                if date_ratio > 0.8:
                    type_info[col] = {
                        'inferred_type': 'date',
                        'confidence': date_ratio,
                        'original_dtype': str(df[col].dtype)
                    }
                    continue
            except (TypeError, ValueError):
                pass
            
            unique_ratio = col_data.nunique() / len(col_data)
            if unique_ratio < 0.1:
                type_info[col] = {
                    'inferred_type': 'categorical',
                    'confidence': 1.0 - unique_ratio,
                    'original_dtype': str(df[col].dtype)
                }
                continue
            
            bool_values = {'true', 'false', '1', '0', 'yes', 'no', 't', 'f'}
            is_bool = all(str(val).lower() in bool_values for val in col_data.head(100))
            
            if is_bool:
                type_info[col] = {
                    'inferred_type': 'boolean',
                    'confidence': 0.9,
                    'original_dtype': str(df[col].dtype)
                }
                continue
            
            type_info[col] = {
                'inferred_type': 'string',
                'confidence': 0.8,
                'original_dtype': str(df[col].dtype)
            }
        
        return type_info
    
    def _load_for_type_inference(
        self,
        file_path: str,
        encoding: str,
        file_format: str,
        sample_size: int = 10000
    ) -> pd.DataFrame:
        """
        Load a sample of data for type inference.
        Loads up to sample_size rows (or all if smaller) to ensure accurate type inference.
        """
        if file_format == 'csv':
            return self.load_csv(file_path, encoding, self.delimiter, sample=sample_size, chunk=None)
        elif file_format == 'json':
            return self.load_json(file_path, encoding, sample=sample_size)
        elif file_format == 'jsonl':
            return self.load_jsonl(file_path, encoding, sample=sample_size, chunk=None)
        else:
            raise ValueError(f"Unsupported file format: {file_format}")
    
    def load(
        self,
        file_path: str,
        encoding: Optional[str] = None,
        sample: Optional[int] = None,
        chunk: Optional[int] = None,
        file_format: Optional[str] = None
    ) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Load data file with automatic detection.
        
        Note: Type inference is decoupled from sampling.
        Type inference is always based on a sufficiently large sample
        (up to 10000 rows) before row sampling is applied.
        
        Args:
            file_path: Path to the file
            encoding: Force encoding (skip detection)
            sample: Number of rows to sample
            chunk: Chunk size for streaming
            file_format: Force file format (csv, json, jsonl)
        
        Returns:
            Tuple of (DataFrame, metadata dict)
        """
        self.file_path = file_path
        
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        if encoding:
            self.encoding = encoding
            self.encoding_confidence = 1.0
        else:
            self.encoding, self.encoding_confidence = self.detect_encoding(file_path)
        
        if file_format:
            self.file_format = file_format
        else:
            self.file_format = self.detect_file_format(file_path)
        
        if self.file_format == 'csv':
            self.delimiter = self.detect_csv_delimiter(file_path, self.encoding)
        
        type_inference_sample = self._load_for_type_inference(
            file_path, self.encoding, self.file_format, sample_size=10000
        )
        column_types = self.infer_column_types(type_inference_sample)
        
        if self.file_format == 'csv':
            df = self.load_csv(file_path, self.encoding, self.delimiter, sample, chunk)
        elif self.file_format == 'json':
            df = self.load_json(file_path, self.encoding, sample)
        elif self.file_format == 'jsonl':
            df = self.load_jsonl(file_path, self.encoding, sample, chunk)
        else:
            raise ValueError(f"Unsupported file format: {self.file_format}")
        
        file_size = os.path.getsize(file_path)
        
        metadata = {
            'file_path': file_path,
            'file_size': file_size,
            'encoding': self.encoding,
            'encoding_confidence': self.encoding_confidence,
            'file_format': self.file_format,
            'delimiter': self.delimiter,
            'row_count': len(df),
            'column_count': len(df.columns),
            'column_types': column_types,
            'sampled': sample is not None,
            'sample_size': sample,
            'type_inference_based_on': len(type_inference_sample)
        }
        
        return df, metadata


def load_data(
    file_path: str,
    encoding: Optional[str] = None,
    sample: Optional[int] = None,
    chunk: Optional[int] = None,
    file_format: Optional[str] = None
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """Convenience function to load data."""
    loader = DataLoader()
    return loader.load(file_path, encoding, sample, chunk, file_format)
