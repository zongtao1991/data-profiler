import os
import re
from typing import Any, Optional, List, Dict
from datetime import datetime


def format_bytes(bytes_val: int) -> str:
    """Format bytes to human-readable string."""
    if bytes_val is None:
        return 'N/A'
    
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_val < 1024:
            return f"{bytes_val:.2f} {unit}"
        bytes_val /= 1024
    return f"{bytes_val:.2f} PB"


def format_percent(value: float, decimals: int = 2) -> str:
    """Format percentage value."""
    if value is None:
        return 'N/A'
    return f"{value:.{decimals}f}%"


def format_number(value: Any, decimals: int = 4) -> str:
    """Format number with specified decimal places."""
    if value is None:
        return 'N/A'
    try:
        return f"{float(value):.{decimals}f}"
    except (ValueError, TypeError):
        return str(value)


def safe_escape(value: Any) -> str:
    """Safely escape value for HTML/Markdown output."""
    if value is None:
        return ''
    
    value_str = str(value)
    
    value_str = value_str.replace('&', '&amp;')
    value_str = value_str.replace('<', '&lt;')
    value_str = value_str.replace('>', '&gt;')
    value_str = value_str.replace('"', '&quot;')
    value_str = value_str.replace("'", '&#39;')
    
    return value_str


def detect_file_encoding(file_path: str, sample_size: int = 100000) -> tuple:
    """
    Detect file encoding using chardet.
    Returns (encoding, confidence)
    """
    import chardet
    
    with open(file_path, 'rb') as f:
        raw_data = f.read(sample_size)
        result = chardet.detect(raw_data)
        encoding = result['encoding'] if result['encoding'] else 'utf-8'
        confidence = result['confidence']
        
        if confidence < 0.7:
            encoding = 'utf-8'
        
        return encoding, confidence


def detect_csv_delimiter(file_path: str, encoding: str) -> str:
    """Detect CSV delimiter."""
    import csv
    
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


def is_valid_email(email: str) -> bool:
    """Check if string is a valid email."""
    if not email:
        return False
    
    pattern = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
    return bool(re.match(pattern, str(email)))


def is_valid_date(date_str: str, date_format: str = '%Y-%m-%d') -> bool:
    """Check if string is a valid date."""
    try:
        datetime.strptime(str(date_str), date_format)
        return True
    except (ValueError, TypeError):
        return False


def get_file_size_human(file_path: str) -> str:
    """Get file size in human-readable format."""
    if not os.path.exists(file_path):
        return 'N/A'
    
    size = os.path.getsize(file_path)
    return format_bytes(size)


def ensure_dir(dir_path: str):
    """Ensure directory exists."""
    if not os.path.exists(dir_path):
        os.makedirs(dir_path)


def sanitize_filename(filename: str) -> str:
    """Sanitize filename for safe use in all OS."""
    filename = str(filename)
    filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
    filename = filename.strip('. ')
    if not filename:
        filename = 'untitled'
    return filename
