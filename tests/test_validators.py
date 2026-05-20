import os
import sys
import tempfile
import pandas as pd
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(__file__)), 'src'))

from validators import (
    Validator,
    NotNullRule,
    UniqueRule,
    RangeRule,
    RegexRule,
    EnumRule,
    DateFormatRule,
    validate_data
)


class TestNotNullRule:
    """Tests for NotNullRule."""
    
    def test_not_null_rule_passes(self):
        """Test that not_null rule passes when no nulls."""
        data = {'id': [1, 2, 3, 4, 5]}
        df = pd.DataFrame(data)
        
        rule = NotNullRule(column='id')
        result = rule.validate(df)
        
        assert result['success'] == True
        assert result['passed_count'] == 5
        assert result['failed_count'] == 0
    
    def test_not_null_rule_fails(self):
        """Test that not_null rule fails when nulls exist."""
        data = {'id': [1, None, 3, None, 5]}
        df = pd.DataFrame(data)
        
        rule = NotNullRule(column='id')
        result = rule.validate(df)
        
        assert result['success'] == False
        assert result['passed_count'] == 3
        assert result['failed_count'] == 2


class TestUniqueRule:
    """Tests for UniqueRule."""
    
    def test_unique_rule_passes(self):
        """Test that unique rule passes when all values unique."""
        data = {'id': [1, 2, 3, 4, 5]}
        df = pd.DataFrame(data)
        
        rule = UniqueRule(column='id')
        result = rule.validate(df)
        
        assert result['success'] == True
        assert result['passed_count'] == 5
        assert result['failed_count'] == 0
    
    def test_unique_rule_fails(self):
        """Test that unique rule fails when duplicates exist."""
        data = {'id': [1, 2, 2, 3, 3, 3]}
        df = pd.DataFrame(data)
        
        rule = UniqueRule(column='id')
        result = rule.validate(df)
        
        assert result['success'] == False
        assert result['failed_count'] >= 2


class TestRangeRule:
    """Tests for RangeRule."""
    
    def test_range_rule_passes(self):
        """Test that range rule passes when values in range."""
        data = {'age': [20, 25, 30, 35, 40]}
        df = pd.DataFrame(data)
        
        rule = RangeRule(column='age', min=0, max=100)
        result = rule.validate(df)
        
        assert result['success'] == True
        assert result['passed_count'] == 5
        assert result['failed_count'] == 0
    
    def test_range_rule_fails(self):
        """Test that range rule fails when values out of range."""
        data = {'age': [20, 25, 150, 35, -5]}
        df = pd.DataFrame(data)
        
        rule = RangeRule(column='age', min=0, max=100)
        result = rule.validate(df)
        
        assert result['success'] == False
        assert result['passed_count'] == 3
        assert result['failed_count'] == 2
    
    def test_range_rule_with_only_min(self):
        """Test range rule with only min bound."""
        data = {'score': [50, 60, 70, 80, 90]}
        df = pd.DataFrame(data)
        
        rule = RangeRule(column='score', min=0)
        result = rule.validate(df)
        
        assert result['success'] == True
    
    def test_range_rule_with_only_max(self):
        """Test range rule with only max bound."""
        data = {'score': [50, 60, 70, 80, 90]}
        df = pd.DataFrame(data)
        
        rule = RangeRule(column='score', max=100)
        result = rule.validate(df)
        
        assert result['success'] == True


class TestRegexRule:
    """Tests for RegexRule."""
    
    def test_regex_rule_passes(self):
        """Test that regex rule passes when values match."""
        data = {'email': ['test@example.com', 'user123@gmail.com', 'a.b@c.org']}
        df = pd.DataFrame(data)
        
        pattern = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
        rule = RegexRule(column='email', pattern=pattern)
        result = rule.validate(df)
        
        assert result['success'] == True
        assert result['passed_count'] == 3
    
    def test_regex_rule_fails(self):
        """Test that regex rule fails when values don't match."""
        data = {'email': ['test@example.com', 'invalid-email', 'another.bad']}
        df = pd.DataFrame(data)
        
        pattern = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
        rule = RegexRule(column='email', pattern=pattern)
        result = rule.validate(df)
        
        assert result['success'] == False
        assert result['passed_count'] == 1
        assert result['failed_count'] == 2


class TestEnumRule:
    """Tests for EnumRule."""
    
    def test_enum_rule_passes(self):
        """Test that enum rule passes when values in enum."""
        data = {'status': ['active', 'inactive', 'pending', 'active']}
        df = pd.DataFrame(data)
        
        rule = EnumRule(column='status', values=['active', 'inactive', 'pending'])
        result = rule.validate(df)
        
        assert result['success'] == True
        assert result['passed_count'] == 4
    
    def test_enum_rule_fails(self):
        """Test that enum rule fails when values not in enum."""
        data = {'status': ['active', 'invalid', 'pending', 'unknown']}
        df = pd.DataFrame(data)
        
        rule = EnumRule(column='status', values=['active', 'inactive', 'pending'])
        result = rule.validate(df)
        
        assert result['success'] == False
        assert result['passed_count'] == 2
        assert result['failed_count'] == 2


class TestDateFormatRule:
    """Tests for DateFormatRule."""
    
    def test_date_format_rule_passes(self):
        """Test that date format rule passes when format matches."""
        data = {'created_at': ['2023-01-15', '2023-02-20', '2023-12-31']}
        df = pd.DataFrame(data)
        
        rule = DateFormatRule(column='created_at', format='%Y-%m-%d')
        result = rule.validate(df)
        
        assert result['success'] == True
        assert result['passed_count'] == 3
    
    def test_date_format_rule_fails(self):
        """Test that date format rule fails when format doesn't match."""
        data = {'created_at': ['2023-01-15', '01/15/2023', '2023-12-31']}
        df = pd.DataFrame(data)
        
        rule = DateFormatRule(column='created_at', format='%Y-%m-%d')
        result = rule.validate(df)
        
        assert result['success'] == False
        assert result['passed_count'] == 2
        assert result['failed_count'] == 1


class TestValidator:
    """Tests for Validator class."""
    
    def test_validator_with_multiple_rules(self):
        """Test validator with multiple rules."""
        data = {
            'id': [1, 2, 3, 4, 5],
            'age': [25, 30, 35, 40, 45],
            'status': ['active', 'inactive', 'active', 'pending', 'inactive']
        }
        df = pd.DataFrame(data)
        
        validator = Validator()
        validator.add_rule(NotNullRule(column='id'))
        validator.add_rule(UniqueRule(column='id'))
        validator.add_rule(RangeRule(column='age', min=0, max=100))
        validator.add_rule(EnumRule(column='status', values=['active', 'inactive', 'pending']))
        
        result = validator.validate(df)
        
        assert result['success'] == True
        assert result['total_rules'] == 4
        assert result['passed_rules'] == 4
        assert result['failed_rules'] == 0
    
    def test_validator_with_mixed_results(self):
        """Test validator with some rules passing and some failing."""
        data = {
            'id': [1, 2, 2, 4, 5],
            'age': [25, 30, 150, 40, -5],
            'status': ['active', 'invalid', 'active', 'pending', 'inactive']
        }
        df = pd.DataFrame(data)
        
        validator = Validator()
        validator.add_rule(NotNullRule(column='id'))
        validator.add_rule(UniqueRule(column='id'))
        validator.add_rule(RangeRule(column='age', min=0, max=100))
        validator.add_rule(EnumRule(column='status', values=['active', 'inactive', 'pending']))
        
        result = validator.validate(df)
        
        assert result['success'] == False
        assert result['total_rules'] == 4
        assert result['passed_rules'] == 1
        assert result['failed_rules'] == 3
    
    def test_load_rules_from_yaml(self):
        """Test loading rules from YAML file."""
        yaml_content = """rules:
  - column: id
    type: not_null
  - column: id
    type: unique
  - column: age
    type: range
    min: 0
    max: 100
"""
        temp_dir = tempfile.mkdtemp()
        yaml_path = os.path.join(temp_dir, 'rules.yaml')
        with open(yaml_path, 'w', encoding='utf-8') as f:
            f.write(yaml_content)
        
        try:
            validator = Validator()
            rules = validator.load_rules_from_yaml(yaml_path)
            
            assert len(rules) == 3
            assert rules[0].rule_type == 'not_null'
            assert rules[1].rule_type == 'unique'
            assert rules[2].rule_type == 'range'
        finally:
            import shutil
            shutil.rmtree(temp_dir, ignore_errors=True)


class TestValidateDataFunction:
    """Tests for validate_data convenience function."""
    
    def test_validate_data_returns_dict(self):
        """Test that validate_data returns a dictionary."""
        data = {'id': [1, 2, 3]}
        df = pd.DataFrame(data)
        
        rules = [NotNullRule(column='id')]
        result = validate_data(df, rules=rules)
        
        assert isinstance(result, dict)
        assert 'total_rules' in result
        assert 'generated_at' in result
