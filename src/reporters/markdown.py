import os
from typing import Dict, Any, Optional
from datetime import datetime


class MarkdownReporter:
    """Markdown report generator."""
    
    def __init__(self):
        pass
    
    def generate_profile_report(
        self,
        profile: Dict[str, Any],
        validation_results: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Generate a Markdown profile report.
        
        Args:
            profile: Profile data from profiler
            validation_results: Optional validation results
        
        Returns:
            Markdown report as string
        """
        lines = []
        
        lines.append("# Data Quality Report")
        lines.append("")
        lines.append(f"Generated at: {profile.get('generated_at', 'N/A')}")
        lines.append("")
        
        lines.append("## Basic Statistics")
        lines.append("")
        basic = profile.get('basic_stats', {})
        lines.append("| Metric | Value |")
        lines.append("|--------|-------|")
        lines.append(f"| Row Count | {basic.get('row_count', 'N/A')} |")
        lines.append(f"| Column Count | {basic.get('column_count', 'N/A')} |")
        lines.append(f"| Total Cells | {basic.get('total_cells', 'N/A')} |")
        lines.append(f"| Memory Usage | {basic.get('memory_usage_human', 'N/A')} |")
        lines.append(f"| Duplicate Rows | {basic.get('duplicate_rows', 'N/A')} |")
        lines.append(f"| File Format | {basic.get('file_format', 'N/A')} |")
        lines.append(f"| Encoding | {basic.get('encoding', 'N/A')} |")
        lines.append("")
        
        lines.append("## Missing Values")
        lines.append("")
        missing = profile.get('missing_values', {})
        lines.append(f"Total missing cells: {missing.get('total_missing', 0)} ({missing.get('total_percent', 0):.2f}%)")
        lines.append("")
        
        if missing.get('by_column'):
            lines.append("### By Column")
            lines.append("")
            lines.append("| Column | Missing Count | Missing Percent |")
            lines.append("|--------|---------------|-----------------|")
            for col, stats in missing['by_column'].items():
                if stats['count'] > 0:
                    lines.append(f"| {col} | {stats['count']} | {stats['percent']:.2f}% |")
            lines.append("")
        
        lines.append("## Data Types")
        lines.append("")
        data_types = profile.get('data_types', {})
        inferred = data_types.get('inferred_types', {})
        
        lines.append("### Inferred Types")
        lines.append("")
        lines.append("| Column | Inferred Type | Confidence | Original Dtype |")
        lines.append("|--------|---------------|------------|----------------|")
        for col, type_info in inferred.items():
            lines.append(f"| {col} | {type_info.get('inferred_type', 'N/A')} | {type_info.get('confidence', 0):.2f} | {type_info.get('original_dtype', 'N/A')} |")
        lines.append("")
        
        lines.append("## Column Statistics")
        lines.append("")
        column_stats = profile.get('column_stats', {})
        
        for col, stats in column_stats.items():
            lines.append(f"### {col}")
            lines.append("")
            lines.append(f"- Type: {stats.get('inferred_type', 'N/A')}")
            lines.append(f"- Non-null count: {stats.get('non_null_count', 'N/A')}")
            lines.append(f"- Null count: {stats.get('null_count', 'N/A')} ({stats.get('null_percent', 0):.2f}%)")
            lines.append(f"- Unique count: {stats.get('unique_count', 'N/A')} ({stats.get('unique_percent', 0):.2f}%)")
            lines.append("")
            
            if stats.get('inferred_type') == 'numeric' and 'mean' in stats:
                lines.append("#### Numeric Statistics")
                lines.append("")
                lines.append("| Statistic | Value |")
                lines.append("|-----------|-------|")
                lines.append(f"| Mean | {stats.get('mean', 'N/A'):.4f} |")
                lines.append(f"| Median | {stats.get('median', 'N/A'):.4f} |")
                lines.append(f"| Std Dev | {stats.get('std', 'N/A'):.4f} |")
                lines.append(f"| Min | {stats.get('min', 'N/A')} |")
                lines.append(f"| Max | {stats.get('max', 'N/A')} |")
                lines.append("")
                
                percentiles = stats.get('percentiles', {})
                if percentiles:
                    lines.append("#### Percentiles")
                    lines.append("")
                    lines.append("| Percentile | Value |")
                    lines.append("|------------|-------|")
                    for p in ['p25', 'p50', 'p75', 'p90', 'p99']:
                        if p in percentiles:
                            lines.append(f"| {p.upper()} | {percentiles[p]:.4f} |")
                    lines.append("")
            
            if stats.get('inferred_type') == 'categorical' and 'top_values' in stats:
                lines.append("#### Top Values")
                lines.append("")
                lines.append("| Value | Count | Percent |")
                lines.append("|-------|-------|---------|")
                for item in stats.get('top_values', []):
                    lines.append(f"| {item['value']} | {item['count']} | {item['percent']:.2f}% |")
                lines.append("")
            
            if stats.get('inferred_type') == 'date' and 'min_date' in stats:
                lines.append("#### Date Statistics")
                lines.append("")
                lines.append(f"- Min Date: {stats.get('min_date', 'N/A')}")
                lines.append(f"- Max Date: {stats.get('max_date', 'N/A')}")
                lines.append(f"- Date Range: {stats.get('date_range_days', 'N/A')} days")
                lines.append(f"- Average Interval: {stats.get('average_interval_days', 'N/A')} days")
                lines.append("")
        
        lines.append("## Outliers")
        lines.append("")
        outliers = profile.get('outliers', {})
        
        if not outliers:
            lines.append("No outliers detected.")
            lines.append("")
        else:
            for col, outlier_info in outliers.items():
                lines.append(f"### {col}")
                lines.append("")
                lines.append(f"- Method: {outlier_info.get('method', 'N/A')}")
                lines.append(f"- Q1: {outlier_info.get('q1', 'N/A')}")
                lines.append(f"- Q3: {outlier_info.get('q3', 'N/A')}")
                lines.append(f"- IQR: {outlier_info.get('iqr', 'N/A')}")
                lines.append(f"- Lower Bound: {outlier_info.get('lower_bound', 'N/A')}")
                lines.append(f"- Upper Bound: {outlier_info.get('upper_bound', 'N/A')}")
                lines.append(f"- Outlier Count: {outlier_info.get('outlier_count', 0)} ({outlier_info.get('outlier_percent', 0):.2f}%)")
                lines.append(f"- Sample Outliers: {outlier_info.get('sample_outliers', [])}")
                lines.append("")
        
        if validation_results:
            lines.append("## Validation Results")
            lines.append("")
            
            lines.append(f"Total Rules: {validation_results.get('total_rules', 0)}")
            lines.append(f"Passed Rules: {validation_results.get('passed_rules', 0)}")
            lines.append(f"Failed Rules: {validation_results.get('failed_rules', 0)}")
            lines.append(f"Pass Rate: {validation_results.get('pass_rate_percent', 0):.2f}%")
            lines.append("")
            
            for rule_result in validation_results.get('rule_results', []):
                status = "✅ PASSED" if rule_result.get('success') else "❌ FAILED"
                lines.append(f"### {rule_result.get('rule_type', 'N/A')} - {rule_result.get('column', 'N/A')} [{status}]")
                lines.append("")
                lines.append(f"- Passed: {rule_result.get('passed_count', 0)}")
                lines.append(f"- Failed: {rule_result.get('failed_count', 0)}")
                
                if not rule_result.get('success') and rule_result.get('failed_sample'):
                    lines.append("")
                    lines.append("#### Failed Samples:")
                    lines.append("")
                    lines.append("| Row | Value |")
                    lines.append("|-----|-------|")
                    for sample in rule_result['failed_sample']:
                        val = sample.get('value', 'N/A')
                        val_str = str(val) if val is not None else 'NULL'
                        lines.append(f"| {sample.get('row', 'N/A')} | {val_str} |")
                lines.append("")
        
        return "\n".join(lines)
    
    def generate_comparison_report(self, comparison: Dict[str, Any]) -> str:
        """
        Generate a Markdown comparison report.
        
        Args:
            comparison: Comparison data from comparator
        
        Returns:
            Markdown report as string
        """
        lines = []
        
        lines.append("# Data Comparison Report")
        lines.append("")
        lines.append(f"Generated at: {comparison.get('generated_at', 'N/A')}")
        lines.append("")
        
        if comparison.get('has_differences'):
            lines.append("⚠️ **Differences detected between files**")
        else:
            lines.append("✅ **No significant differences detected**")
        lines.append("")
        
        lines.append("## File Information")
        lines.append("")
        lines.append("| Metric | File 1 | File 2 |")
        lines.append("|--------|--------|--------|")
        
        file1 = comparison.get('file1_info', {})
        file2 = comparison.get('file2_info', {})
        
        lines.append(f"| Row Count | {file1.get('row_count', 'N/A')} | {file2.get('row_count', 'N/A')} |")
        lines.append(f"| Column Count | {file1.get('column_count', 'N/A')} | {file2.get('column_count', 'N/A')} |")
        lines.append(f"| File Format | {file1.get('file_format', 'N/A')} | {file2.get('file_format', 'N/A')} |")
        lines.append(f"| Encoding | {file1.get('encoding', 'N/A')} | {file2.get('encoding', 'N/A')} |")
        lines.append("")
        
        lines.append("## Structural Differences")
        lines.append("")
        structural = comparison.get('structural_differences', {})
        
        if structural.get('has_differences'):
            cols1 = structural.get('columns_only_in_file1', [])
            cols2 = structural.get('columns_only_in_file2', [])
            type_diffs = structural.get('type_differences', [])
            
            if cols1:
                lines.append(f"**Columns only in File 1:** {', '.join(cols1)}")
                lines.append("")
            
            if cols2:
                lines.append(f"**Columns only in File 2:** {', '.join(cols2)}")
                lines.append("")
            
            if type_diffs:
                lines.append("**Type Differences:**")
                lines.append("")
                lines.append("| Column | File 1 Type | File 2 Type |")
                lines.append("|--------|-------------|-------------|")
                for diff in type_diffs:
                    lines.append(f"| {diff.get('column')} | {diff.get('type_file1')} | {diff.get('type_file2')} |")
                lines.append("")
        else:
            lines.append("No structural differences detected.")
            lines.append("")
        
        lines.append("## Metric Differences")
        lines.append("")
        metrics = comparison.get('metric_differences', {})
        
        row_count = metrics.get('row_count', {})
        lines.append("### Row Count")
        lines.append(f"- File 1: {row_count.get('file1', 'N/A')}")
        lines.append(f"- File 2: {row_count.get('file2', 'N/A')}")
        lines.append(f"- Difference: {row_count.get('difference', 0):+d} ({row_count.get('change_percent', 0):+.2f}%)")
        lines.append("")
        
        missing = metrics.get('missing_values', {})
        lines.append("### Missing Values")
        lines.append(f"- File 1: {missing.get('count_file1', 0)} cells ({missing.get('rate_file1', 0):.2f}%)")
        lines.append(f"- File 2: {missing.get('count_file2', 0)} cells ({missing.get('rate_file2', 0):.2f}%)")
        lines.append(f"- Rate Difference: {missing.get('rate_difference', 0):+.2f}%")
        lines.append("")
        
        duplicates = metrics.get('duplicates', {})
        lines.append("### Duplicates")
        lines.append(f"- File 1: {duplicates.get('count_file1', 0)} rows ({duplicates.get('rate_file1', 0):.2f}%)")
        lines.append(f"- File 2: {duplicates.get('count_file2', 0)} rows ({duplicates.get('rate_file2', 0):.2f}%)")
        lines.append("")
        
        lines.append("## Column Comparison")
        lines.append("")
        col_comparison = comparison.get('column_comparison', {})
        
        for col, stats in col_comparison.items():
            lines.append(f"### {col}")
            lines.append("")
            
            null_count = stats.get('null_count', {})
            null_pct = stats.get('null_percent', {})
            unique_count = stats.get('unique_count', {})
            
            lines.append("| Metric | File 1 | File 2 |")
            lines.append("|--------|--------|--------|")
            lines.append(f"| Null Count | {null_count.get('file1', 'N/A')} | {null_count.get('file2', 'N/A')} |")
            lines.append(f"| Null % | {null_pct.get('file1', 0):.2f}% | {null_pct.get('file2', 0):.2f}% |")
            lines.append(f"| Unique Count | {unique_count.get('file1', 'N/A')} | {unique_count.get('file2', 'N/A')} |")
            lines.append("")
            
            num_stats = stats.get('numeric_stats', {})
            if num_stats:
                lines.append("#### Numeric Statistics")
                lines.append("")
                lines.append("| Statistic | File 1 | File 2 |")
                lines.append("|-----------|--------|--------|")
                lines.append(f"| Mean | {num_stats.get('mean', {}).get('file1', 'N/A'):.4f} | {num_stats.get('mean', {}).get('file2', 'N/A'):.4f} |")
                lines.append(f"| Median | {num_stats.get('median', {}).get('file1', 'N/A'):.4f} | {num_stats.get('median', {}).get('file2', 'N/A'):.4f} |")
                lines.append(f"| Std Dev | {num_stats.get('std', {}).get('file1', 'N/A'):.4f} | {num_stats.get('std', {}).get('file2', 'N/A'):.4f} |")
                lines.append(f"| Min | {num_stats.get('min', {}).get('file1', 'N/A')} | {num_stats.get('min', {}).get('file2', 'N/A')} |")
                lines.append(f"| Max | {num_stats.get('max', {}).get('file1', 'N/A')} | {num_stats.get('max', {}).get('file2', 'N/A')} |")
                lines.append("")
        
        return "\n".join(lines)
    
    def save_report(self, content: str, output_path: str):
        """Save report to file."""
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)


def generate_markdown_profile_report(
    profile: Dict[str, Any],
    validation_results: Optional[Dict[str, Any]] = None,
    output_path: Optional[str] = None
) -> str:
    """Convenience function to generate Markdown profile report."""
    reporter = MarkdownReporter()
    content = reporter.generate_profile_report(profile, validation_results)
    
    if output_path:
        reporter.save_report(content, output_path)
    
    return content


def generate_markdown_comparison_report(
    comparison: Dict[str, Any],
    output_path: Optional[str] = None
) -> str:
    """Convenience function to generate Markdown comparison report."""
    reporter = MarkdownReporter()
    content = reporter.generate_comparison_report(comparison)
    
    if output_path:
        reporter.save_report(content, output_path)
    
    return content
