import pandas as pd
import re
import yaml
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime
import os


class ValidationRule:
    """Base class for validation rules."""
    
    rule_type: str = None
    
    def __init__(self, column: str, **kwargs):
        self.column = column
        self.params = kwargs
    
    def validate(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Validate the data and return results."""
        raise NotImplementedError("Subclasses must implement validate method")
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert rule to dictionary."""
        return {
            'column': self.column,
            'type': self.rule_type,
            **self.params
        }


class NotNullRule(ValidationRule):
    """Rule to check that a column has no null values."""
    
    rule_type = 'not_null'
    
    def validate(self, df: pd.DataFrame) -> Dict[str, Any]:
        if self.column not in df.columns:
            return {
                'success': False,
                'error': f"Column '{self.column}' not found in dataframe",
                'passed_count': 0,
                'failed_count': len(df),
                'failed_rows': []
            }
        
        col_data = df[self.column]
        null_mask = col_data.isna()
        null_count = null_mask.sum()
        passed_count = len(col_data) - null_count
        
        failed_indices = df[null_mask].index.tolist()
        
        return {
            'success': null_count == 0,
            'passed_count': int(passed_count),
            'failed_count': int(null_count),
            'failed_rows': failed_indices[:100],
            'failed_sample': [
                {'row': int(idx + 1), 'value': None}
                for idx in failed_indices[:10]
            ]
        }


class UniqueRule(ValidationRule):
    """Rule to check that a column has unique values."""
    
    rule_type = 'unique'
    
    def validate(self, df: pd.DataFrame) -> Dict[str, Any]:
        if self.column not in df.columns:
            return {
                'success': False,
                'error': f"Column '{self.column}' not found in dataframe",
                'passed_count': 0,
                'failed_count': len(df),
                'failed_rows': []
            }
        
        col_data = df[self.column].dropna()
        
        if len(col_data) == 0:
            return {
                'success': True,
                'passed_count': 0,
                'failed_count': 0,
                'failed_rows': []
            }
        
        duplicates = col_data[col_data.duplicated(keep=False)]
        
        if duplicates.empty:
            return {
                'success': True,
                'passed_count': int(len(col_data)),
                'failed_count': 0,
                'failed_rows': []
            }
        
        duplicate_values = duplicates.value_counts()
        failed_indices = df[df[self.column].isin(duplicates.index)].index.tolist()
        
        return {
            'success': False,
            'passed_count': int(len(col_data) - len(duplicates)),
            'failed_count': int(len(duplicates)),
            'failed_rows': failed_indices[:100],
            'duplicate_values': [
                {'value': str(val), 'count': int(count)}
                for val, count in duplicate_values.head(10).items()
            ],
            'failed_sample': [
                {'row': int(idx + 1), 'value': str(df[self.column].iloc[idx])}
                for idx in failed_indices[:10]
            ]
        }


class RangeRule(ValidationRule):
    """Rule to check that numeric values are within a specified range."""
    
    rule_type = 'range'
    
    def __init__(self, column: str, min: Optional[float] = None, max: Optional[float] = None, **kwargs):
        super().__init__(column, **kwargs)
        self.min_val = min
        self.max_val = max
    
    def validate(self, df: pd.DataFrame) -> Dict[str, Any]:
        if self.column not in df.columns:
            return {
                'success': False,
                'error': f"Column '{self.column}' not found in dataframe",
                'passed_count': 0,
                'failed_count': len(df),
                'failed_rows': []
            }
        
        col_data = pd.to_numeric(df[self.column], errors='coerce')
        valid_mask = col_data.notna()
        valid_data = col_data[valid_mask]
        
        if len(valid_data) == 0:
            return {
                'success': True,
                'passed_count': 0,
                'failed_count': 0,
                'failed_rows': []
            }
        
        if self.min_val is not None and self.max_val is not None:
            in_range_mask = (valid_data >= self.min_val) & (valid_data <= self.max_val)
        elif self.min_val is not None:
            in_range_mask = valid_data >= self.min_val
        elif self.max_val is not None:
            in_range_mask = valid_data <= self.max_val
        else:
            return {
                'success': True,
                'passed_count': int(len(valid_data)),
                'failed_count': 0,
                'failed_rows': [],
                'warning': 'No min or max specified for range rule'
            }
        
        passed_count = in_range_mask.sum()
        failed_count = len(valid_data) - passed_count
        
        failed_indices = valid_data[~in_range_mask].index.tolist()
        
        return {
            'success': failed_count == 0,
            'passed_count': int(passed_count),
            'failed_count': int(failed_count),
            'failed_rows': failed_indices[:100],
            'min': self.min_val,
            'max': self.max_val,
            'failed_sample': [
                {'row': int(idx + 1), 'value': float(valid_data.loc[idx])}
                for idx in failed_indices[:10]
            ]
        }


class RegexRule(ValidationRule):
    """Rule to check that values match a regular expression."""
    
    rule_type = 'regex'
    
    def __init__(self, column: str, pattern: str, **kwargs):
        super().__init__(column, **kwargs)
        self.pattern = pattern
        self.regex = re.compile(pattern)
    
    def validate(self, df: pd.DataFrame) -> Dict[str, Any]:
        if self.column not in df.columns:
            return {
                'success': False,
                'error': f"Column '{self.column}' not found in dataframe",
                'passed_count': 0,
                'failed_count': len(df),
                'failed_rows': []
            }
        
        col_data = df[self.column].dropna().astype(str)
        
        if len(col_data) == 0:
            return {
                'success': True,
                'passed_count': 0,
                'failed_count': 0,
                'failed_rows': []
            }
        
        matches_mask = col_data.str.fullmatch(self.pattern, na=False)
        
        passed_count = matches_mask.sum()
        failed_count = len(col_data) - passed_count
        
        failed_indices = col_data[~matches_mask].index.tolist()
        
        return {
            'success': failed_count == 0,
            'passed_count': int(passed_count),
            'failed_count': int(failed_count),
            'failed_rows': failed_indices[:100],
            'pattern': self.pattern,
            'failed_sample': [
                {'row': int(idx + 1), 'value': str(col_data.loc[idx])}
                for idx in failed_indices[:10]
            ]
        }


class EnumRule(ValidationRule):
    """Rule to check that values are in a specified list."""
    
    rule_type = 'enum'
    
    def __init__(self, column: str, values: List[Any], **kwargs):
        super().__init__(column, **kwargs)
        self.allowed_values = set(values)
        self.values_list = values
    
    def validate(self, df: pd.DataFrame) -> Dict[str, Any]:
        if self.column not in df.columns:
            return {
                'success': False,
                'error': f"Column '{self.column}' not found in dataframe",
                'passed_count': 0,
                'failed_count': len(df),
                'failed_rows': []
            }
        
        col_data = df[self.column].dropna()
        
        if len(col_data) == 0:
            return {
                'success': True,
                'passed_count': 0,
                'failed_count': 0,
                'failed_rows': []
            }
        
        in_enum_mask = col_data.isin(self.allowed_values)
        
        passed_count = in_enum_mask.sum()
        failed_count = len(col_data) - passed_count
        
        failed_indices = col_data[~in_enum_mask].index.tolist()
        invalid_values = col_data[~in_enum_mask].unique().tolist()
        
        return {
            'success': failed_count == 0,
            'passed_count': int(passed_count),
            'failed_count': int(failed_count),
            'failed_rows': failed_indices[:100],
            'allowed_values': self.values_list,
            'invalid_values': [str(v) for v in invalid_values[:10]],
            'failed_sample': [
                {'row': int(idx + 1), 'value': str(col_data.loc[idx])}
                for idx in failed_indices[:10]
            ]
        }


class DateFormatRule(ValidationRule):
    """Rule to check that dates match a specified format."""
    
    rule_type = 'date_format'
    
    def __init__(self, column: str, format: str, **kwargs):
        super().__init__(column, **kwargs)
        self.date_format = format
    
    def validate(self, df: pd.DataFrame) -> Dict[str, Any]:
        if self.column not in df.columns:
            return {
                'success': False,
                'error': f"Column '{self.column}' not found in dataframe",
                'passed_count': 0,
                'failed_count': len(df),
                'failed_rows': []
            }
        
        col_data = df[self.column].dropna().astype(str)
        
        if len(col_data) == 0:
            return {
                'success': True,
                'passed_count': 0,
                'failed_count': 0,
                'failed_rows': []
            }
        
        def check_date_format(value: str) -> bool:
            try:
                datetime.strptime(value, self.date_format)
                return True
            except (ValueError, TypeError):
                return False
        
        matches_mask = col_data.apply(check_date_format)
        
        passed_count = matches_mask.sum()
        failed_count = len(col_data) - passed_count
        
        failed_indices = col_data[~matches_mask].index.tolist()
        
        return {
            'success': failed_count == 0,
            'passed_count': int(passed_count),
            'failed_count': int(failed_count),
            'failed_rows': failed_indices[:100],
            'date_format': self.date_format,
            'failed_sample': [
                {'row': int(idx + 1), 'value': str(col_data.loc[idx])}
                for idx in failed_indices[:10]
            ]
        }


RULE_REGISTRY = {
    'not_null': NotNullRule,
    'unique': UniqueRule,
    'range': RangeRule,
    'regex': RegexRule,
    'enum': EnumRule,
    'date_format': DateFormatRule
}


class Validator:
    """Validator engine for executing validation rules."""
    
    def __init__(self):
        self.rules: List[ValidationRule] = []
    
    def load_rules_from_yaml(self, yaml_path: str) -> List[ValidationRule]:
        """Load validation rules from a YAML file."""
        if not os.path.exists(yaml_path):
            raise FileNotFoundError(f"Rules file not found: {yaml_path}")
        
        with open(yaml_path, 'r', encoding='utf-8') as f:
            rules_config = yaml.safe_load(f)
        
        if not rules_config or 'rules' not in rules_config:
            raise ValueError("Invalid rules file: 'rules' key not found")
        
        self.rules = []
        for rule_config in rules_config['rules']:
            rule = self._create_rule_from_config(rule_config)
            self.rules.append(rule)
        
        return self.rules
    
    def _create_rule_from_config(self, rule_config: Dict[str, Any]) -> ValidationRule:
        """Create a rule instance from configuration dict."""
        rule_type = rule_config.get('type')
        
        if rule_type not in RULE_REGISTRY:
            raise ValueError(f"Unknown rule type: {rule_type}. "
                           f"Available types: {list(RULE_REGISTRY.keys())}")
        
        rule_class = RULE_REGISTRY[rule_type]
        
        params = {k: v for k, v in rule_config.items() if k not in ['type', 'column']}
        
        return rule_class(column=rule_config['column'], **params)
    
    def add_rule(self, rule: ValidationRule):
        """Add a rule to the validator."""
        self.rules.append(rule)
    
    def validate(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Execute all validation rules against the dataframe.
        
        Args:
            df: pandas DataFrame to validate
        
        Returns:
            Dictionary containing validation results
        """
        results = {
            'total_rules': len(self.rules),
            'passed_rules': 0,
            'failed_rules': 0,
            'total_tests': 0,
            'passed_tests': 0,
            'failed_tests': 0,
            'rule_results': [],
            'generated_at': datetime.now().isoformat()
        }
        
        for rule in self.rules:
            rule_result = rule.validate(df)
            rule_result['rule_type'] = rule.rule_type
            rule_result['column'] = rule.column
            
            results['rule_results'].append(rule_result)
            
            if rule_result.get('success', False):
                results['passed_rules'] += 1
            else:
                results['failed_rules'] += 1
            
            results['total_tests'] += rule_result.get('passed_count', 0) + rule_result.get('failed_count', 0)
            results['passed_tests'] += rule_result.get('passed_count', 0)
            results['failed_tests'] += rule_result.get('failed_count', 0)
        
        if results['total_tests'] > 0:
            results['pass_rate_percent'] = round((results['passed_tests'] / results['total_tests']) * 100, 2)
        else:
            results['pass_rate_percent'] = 100.0
        
        results['success'] = results['failed_rules'] == 0
        
        return results


def validate_data(
    df: pd.DataFrame,
    rules_path: Optional[str] = None,
    rules: Optional[List[ValidationRule]] = None
) -> Dict[str, Any]:
    """Convenience function to validate data."""
    validator = Validator()
    
    if rules_path:
        validator.load_rules_from_yaml(rules_path)
    
    if rules:
        for rule in rules:
            validator.add_rule(rule)
    
    return validator.validate(df)
