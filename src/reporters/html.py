import os
from typing import Dict, Any, Optional
from datetime import datetime
from jinja2 import Environment, FileSystemLoader, select_autoescape
import html


class HTMLReporter:
    """HTML report generator using Jinja2 templates."""
    
    def __init__(self, template_path: Optional[str] = None):
        if template_path is None:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            template_path = os.path.join(os.path.dirname(os.path.dirname(current_dir)), 'templates')
        
        self.env = Environment(
            loader=FileSystemLoader(template_path),
            autoescape=select_autoescape(['html', 'xml'])
        )
        
        self.env.filters['format_bytes'] = self._format_bytes
        self.env.filters['format_percent'] = self._format_percent
        self.env.filters['format_number'] = self._format_number
        self.env.filters['generate_bar_chart'] = self._generate_bar_chart
        self.env.filters['escape_html'] = self._escape_html
    
    def _format_bytes(self, bytes_val: int) -> str:
        """Format bytes to human-readable string."""
        if bytes_val is None:
            return 'N/A'
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if bytes_val < 1024:
                return f"{bytes_val:.2f} {unit}"
            bytes_val /= 1024
        return f"{bytes_val:.2f} PB"
    
    def _format_percent(self, value: float) -> str:
        """Format percentage value."""
        if value is None:
            return 'N/A'
        return f"{value:.2f}%"
    
    def _format_number(self, value: Any, decimals: int = 4) -> str:
        """Format number with specified decimal places."""
        if value is None:
            return 'N/A'
        try:
            return f"{float(value):.{decimals}f}"
        except (ValueError, TypeError):
            return str(value)
    
    def _generate_bar_chart(
        self,
        data: Dict[str, int],
        max_width: int = 100
    ) -> Dict[str, Any]:
        """Generate data for bar chart visualization."""
        if not data:
            return {'items': [], 'max_value': 0}
        
        max_value = max(data.values()) if data else 0
        
        items = []
        for label, value in data.items():
            width = (value / max_value * max_width) if max_value > 0 else 0
            items.append({
                'label': str(label),
                'value': value,
                'width': width
            })
        
        return {
            'items': items,
            'max_value': max_value,
            'max_width': max_width
        }
    
    def _escape_html(self, value: Any) -> str:
        """Escape HTML to prevent XSS."""
        if value is None:
            return ''
        return html.escape(str(value))
    
    def generate_profile_report(
        self,
        profile: Dict[str, Any],
        validation_results: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Generate an HTML profile report.
        
        Args:
            profile: Profile data from profiler
            validation_results: Optional validation results
        
        Returns:
            HTML report as string
        """
        try:
            template = self.env.get_template('report.html')
        except:
            template = self._get_fallback_template()
        
        return template.render(
            profile=profile,
            validation_results=validation_results,
            report_type='profile',
            generated_at=datetime.now().isoformat()
        )
    
    def generate_comparison_report(self, comparison: Dict[str, Any]) -> str:
        """
        Generate an HTML comparison report.
        
        Args:
            comparison: Comparison data from comparator
        
        Returns:
            HTML report as string
        """
        try:
            template = self.env.get_template('report.html')
        except:
            template = self._get_fallback_comparison_template()
        
        return template.render(
            comparison=comparison,
            report_type='comparison',
            generated_at=datetime.now().isoformat()
        )
    
    def _get_fallback_template(self) -> str:
        """Get fallback template if file not found."""
        fallback_html = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Data Quality Report</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; line-height: 1.6; color: #333; max-width: 1200px; margin: 0 auto; padding: 20px; background: #f5f5f5; }
        .container { background: white; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); padding: 30px; }
        h1 { color: #2c3e50; border-bottom: 3px solid #3498db; padding-bottom: 10px; margin-bottom: 20px; }
        h2 { color: #34495e; margin-top: 30px; margin-bottom: 15px; padding-left: 10px; border-left: 4px solid #3498db; }
        h3 { color: #555; margin-top: 20px; margin-bottom: 10px; }
        table { width: 100%; border-collapse: collapse; margin: 15px 0; }
        th, td { padding: 12px 15px; text-align: left; border-bottom: 1px solid #ddd; }
        th { background-color: #f8f9fa; font-weight: 600; color: #2c3e50; }
        tr:hover { background-color: #f8f9fa; }
        .stat-card { display: inline-block; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; border-radius: 8px; margin: 10px; min-width: 150px; text-align: center; }
        .stat-value { font-size: 2em; font-weight: bold; }
        .stat-label { font-size: 0.9em; opacity: 0.9; }
        .success { color: #27ae60; }
        .warning { color: #f39c12; }
        .error { color: #e74c3c; }
        .bar-chart { margin: 15px 0; }
        .bar-item { display: flex; align-items: center; margin: 8px 0; }
        .bar-label { width: 150px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
        .bar-container { flex: 1; height: 25px; background: #eee; border-radius: 4px; overflow: hidden; margin: 0 10px; }
        .bar-fill { height: 100%; background: linear-gradient(90deg, #3498db, #2980b9); border-radius: 4px; transition: width 0.3s ease; }
        .bar-value { width: 80px; text-align: right; font-weight: 600; }
        .outlier-box { background: #fff3cd; border: 1px solid #ffc107; border-radius: 8px; padding: 15px; margin: 10px 0; }
        .validation-passed { background: #d4edda; border: 1px solid #28a745; border-radius: 8px; padding: 15px; margin: 10px 0; }
        .validation-failed { background: #f8d7da; border: 1px solid #dc3545; border-radius: 8px; padding: 15px; margin: 10px 0; }
        .section { margin-bottom: 30px; }
        .badge { display: inline-block; padding: 4px 10px; border-radius: 12px; font-size: 0.85em; font-weight: 600; }
        .badge-success { background: #d4edda; color: #155724; }
        .badge-warning { background: #fff3cd; color: #856404; }
        .badge-error { background: #f8d7da; color: #721c24; }
        .metadata { color: #7f8c8d; font-size: 0.9em; margin-bottom: 20px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>Data Quality Report</h1>
        <div class="metadata">Generated at: {{ generated_at }}</div>
        
        {% if profile.basic_stats %}
        <div class="section">
            <h2>Basic Statistics</h2>
            <div>
                <div class="stat-card">
                    <div class="stat-value">{{ profile.basic_stats.row_count }}</div>
                    <div class="stat-label">Rows</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">{{ profile.basic_stats.column_count }}</div>
                    <div class="stat-label">Columns</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">{{ profile.basic_stats.memory_usage_human }}</div>
                    <div class="stat-label">Memory</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">{{ profile.basic_stats.duplicate_rows }}</div>
                    <div class="stat-label">Duplicates</div>
                </div>
            </div>
            <table>
                <tr><th>Metric</th><th>Value</th></tr>
                <tr><td>File Format</td><td>{{ profile.basic_stats.file_format }}</td></tr>
                <tr><td>Encoding</td><td>{{ profile.basic_stats.encoding }}</td></tr>
            </table>
        </div>
        {% endif %}
        
        {% if profile.missing_values %}
        <div class="section">
            <h2>Missing Values</h2>
            <p>Total missing: <span class="{% if profile.missing_values.total_percent > 10 %}error{% elif profile.missing_values.total_percent > 5 %}warning{% else %}success{% endif %}">{{ profile.missing_values.total_missing }} ({{ profile.missing_values.total_percent }}%)</span></p>
            {% if profile.missing_values.by_column %}
            <table>
                <tr><th>Column</th><th>Missing Count</th><th>Missing Percent</th></tr>
                {% for col, stats in profile.missing_values.by_column.items() %}
                {% if stats.count > 0 %}
                <tr>
                    <td>{{ col|escape_html }}</td>
                    <td>{{ stats.count }}</td>
                    <td class="{% if stats.percent > 10 %}error{% elif stats.percent > 5 %}warning{% else %}success{% endif %}">{{ stats.percent }}%</td>
                </tr>
                {% endif %}
                {% endfor %}
            </table>
            {% endif %}
        </div>
        {% endif %}
        
        {% if profile.data_types %}
        <div class="section">
            <h2>Data Types</h2>
            <table>
                <tr><th>Column</th><th>Inferred Type</th><th>Confidence</th><th>Original Dtype</th></tr>
                {% for col, info in profile.data_types.inferred_types.items() %}
                <tr>
                    <td>{{ col|escape_html }}</td>
                    <td><span class="badge badge-success">{{ info.inferred_type }}</span></td>
                    <td>{{ (info.confidence * 100)|format_percent }}</td>
                    <td>{{ info.original_dtype }}</td>
                </tr>
                {% endfor %}
            </table>
        </div>
        {% endif %}
        
        {% if profile.column_stats %}
        <div class="section">
            <h2>Column Statistics</h2>
            {% for col, stats in profile.column_stats.items() %}
            <div class="section">
                <h3>{{ col|escape_html }}</h3>
                <table>
                    <tr><th>Metric</th><th>Value</th></tr>
                    <tr><td>Type</td><td>{{ stats.inferred_type }}</td></tr>
                    <tr><td>Non-null Count</td><td>{{ stats.non_null_count }}</td></tr>
                    <tr><td>Null Count</td><td>{{ stats.null_count }} ({{ stats.null_percent|format_percent }})</td></tr>
                    <tr><td>Unique Count</td><td>{{ stats.unique_count }} ({{ stats.unique_percent|format_percent }})</td></tr>
                </table>
                
                {% if stats.inferred_type == 'numeric' and stats.mean is not none %}
                <h4>Numeric Statistics</h4>
                <table>
                    <tr><th>Statistic</th><th>Value</th></tr>
                    <tr><td>Mean</td><td>{{ stats.mean|format_number }}</td></tr>
                    <tr><td>Median</td><td>{{ stats.median|format_number }}</td></tr>
                    <tr><td>Std Dev</td><td>{{ stats.std|format_number }}</td></tr>
                    <tr><td>Min</td><td>{{ stats.min|format_number(0) }}</td></tr>
                    <tr><td>Max</td><td>{{ stats.max|format_number(0) }}</td></tr>
                </table>
                {% endif %}
                
                {% if stats.top_values %}
                <h4>Top Values</h4>
                <div class="bar-chart">
                    {% for item in stats.top_values %}
                    <div class="bar-item">
                        <div class="bar-label">{{ item.value|escape_html }}</div>
                        <div class="bar-container">
                            <div class="bar-fill" style="width: {{ (item.percent / 100 * 100)|int }}%"></div>
                        </div>
                        <div class="bar-value">{{ item.count }} ({{ item.percent }}%)</div>
                    </div>
                    {% endfor %}
                </div>
                {% endif %}
            </div>
            {% endfor %}
        </div>
        {% endif %}
        
        {% if profile.outliers %}
        <div class="section">
            <h2>Outliers</h2>
            {% for col, info in profile.outliers.items() %}
            <div class="outlier-box">
                <h4>{{ col|escape_html }}</h4>
                <p><strong>Method:</strong> {{ info.method }}</p>
                <p><strong>Q1:</strong> {{ info.q1|format_number }}, <strong>Q3:</strong> {{ info.q3|format_number }}, <strong>IQR:</strong> {{ info.iqr|format_number }}</p>
                <p><strong>Range:</strong> [{{ info.lower_bound|format_number }}, {{ info.upper_bound|format_number }}]</p>
                <p><strong>Outlier Count:</strong> <span class="error">{{ info.outlier_count }} ({{ info.outlier_percent|format_percent }})</span></p>
                <p><strong>Sample Outliers:</strong> {{ info.sample_outliers }}</p>
            </div>
            {% endfor %}
        </div>
        {% else %}
        <div class="section">
            <h2>Outliers</h2>
            <p class="success">No outliers detected.</p>
        </div>
        {% endif %}
        
        {% if validation_results %}
        <div class="section">
            <h2>Validation Results</h2>
            <div class="stat-card" style="background: {% if validation_results.success %}linear-gradient(135deg, #27ae60 0%, #2ecc71 100%){% else %}linear-gradient(135deg, #e74c3c 0%, #c0392b 100%){% endif %}">
                <div class="stat-value">{{ validation_results.pass_rate_percent }}%</div>
                <div class="stat-label">Pass Rate</div>
            </div>
            <table>
                <tr><th>Metric</th><th>Value</th></tr>
                <tr><td>Total Rules</td><td>{{ validation_results.total_rules }}</td></tr>
                <tr><td>Passed</td><td class="success">{{ validation_results.passed_rules }}</td></tr>
                <tr><td>Failed</td><td class="error">{{ validation_results.failed_rules }}</td></tr>
            </table>
            
            {% for result in validation_results.rule_results %}
            <div class="{% if result.success %}validation-passed{% else %}validation-failed{% endif %}">
                <h4>{{ result.rule_type|escape_html }} - {{ result.column|escape_html }} 
                    {% if result.success %}<span class="badge badge-success">PASSED</span>{% else %}<span class="badge badge-error">FAILED</span>{% endif %}
                </h4>
                <p>Passed: {{ result.passed_count }}, Failed: {{ result.failed_count }}</p>
                {% if not result.success and result.failed_sample %}
                <table>
                    <tr><th>Row</th><th>Value</th></tr>
                    {% for sample in result.failed_sample %}
                    <tr>
                        <td>{{ sample.row }}</td>
                        <td>{{ sample.value|escape_html if sample.value is not none else 'NULL' }}</td>
                    </tr>
                    {% endfor %}
                </table>
                {% endif %}
            </div>
            {% endfor %}
        </div>
        {% endif %}
    </div>
</body>
</html>
"""
        return self.env.from_string(fallback_html)
    
    def _get_fallback_comparison_template(self) -> str:
        """Get fallback comparison template."""
        fallback_html = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Data Comparison Report</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; line-height: 1.6; color: #333; max-width: 1200px; margin: 0 auto; padding: 20px; background: #f5f5f5; }
        .container { background: white; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); padding: 30px; }
        h1 { color: #2c3e50; border-bottom: 3px solid #9b59b6; padding-bottom: 10px; margin-bottom: 20px; }
        h2 { color: #34495e; margin-top: 30px; margin-bottom: 15px; padding-left: 10px; border-left: 4px solid #9b59b6; }
        h3 { color: #555; margin-top: 20px; margin-bottom: 10px; }
        table { width: 100%; border-collapse: collapse; margin: 15px 0; }
        th, td { padding: 12px 15px; text-align: left; border-bottom: 1px solid #ddd; }
        th { background-color: #f8f9fa; font-weight: 600; color: #2c3e50; }
        tr:hover { background-color: #f8f9fa; }
        .diff-positive { color: #27ae60; }
        .diff-negative { color: #e74c3c; }
        .section { margin-bottom: 30px; }
        .metadata { color: #7f8c8d; font-size: 0.9em; margin-bottom: 20px; }
        .alert { padding: 15px; border-radius: 8px; margin: 10px 0; }
        .alert-warning { background: #fff3cd; border: 1px solid #ffc107; }
        .alert-success { background: #d4edda; border: 1px solid #28a745; }
    </style>
</head>
<body>
    <div class="container">
        <h1>Data Comparison Report</h1>
        <div class="metadata">Generated at: {{ generated_at }}</div>
        
        {% if comparison.has_differences %}
        <div class="alert alert-warning">
            <strong>⚠️ Differences detected between files</strong>
        </div>
        {% else %}
        <div class="alert alert-success">
            <strong>✅ No significant differences detected</strong>
        </div>
        {% endif %}
        
        <div class="section">
            <h2>File Information</h2>
            <table>
                <tr><th>Metric</th><th>File 1</th><th>File 2</th></tr>
                <tr><td>Row Count</td><td>{{ comparison.file1_info.row_count }}</td><td>{{ comparison.file2_info.row_count }}</td></tr>
                <tr><td>Column Count</td><td>{{ comparison.file1_info.column_count }}</td><td>{{ comparison.file2_info.column_count }}</td></tr>
                <tr><td>File Format</td><td>{{ comparison.file1_info.file_format }}</td><td>{{ comparison.file2_info.file_format }}</td></tr>
                <tr><td>Encoding</td><td>{{ comparison.file1_info.encoding }}</td><td>{{ comparison.file2_info.encoding }}</td></tr>
            </table>
        </div>
        
        {% if comparison.structural_differences %}
        <div class="section">
            <h2>Structural Differences</h2>
            {% if comparison.structural_differences.has_differences %}
                {% if comparison.structural_differences.columns_only_in_file1 %}
                <p><strong>Columns only in File 1:</strong> {{ comparison.structural_differences.columns_only_in_file1|join(', ')|escape_html }}</p>
                {% endif %}
                {% if comparison.structural_differences.columns_only_in_file2 %}
                <p><strong>Columns only in File 2:</strong> {{ comparison.structural_differences.columns_only_in_file2|join(', ')|escape_html }}</p>
                {% endif %}
                {% if comparison.structural_differences.type_differences %}
                <h3>Type Differences</h3>
                <table>
                    <tr><th>Column</th><th>File 1 Type</th><th>File 2 Type</th></tr>
                    {% for diff in comparison.structural_differences.type_differences %}
                    <tr>
                        <td>{{ diff.column|escape_html }}</td>
                        <td>{{ diff.type_file1 }}</td>
                        <td>{{ diff.type_file2 }}</td>
                    </tr>
                    {% endfor %}
                </table>
                {% endif %}
            {% else %}
            <p class="diff-positive">No structural differences detected.</p>
            {% endif %}
        </div>
        {% endif %}
        
        {% if comparison.metric_differences %}
        <div class="section">
            <h2>Metric Differences</h2>
            <h3>Row Count</h3>
            <table>
                <tr><th>File 1</th><th>File 2</th><th>Difference</th><th>Change</th></tr>
                <tr>
                    <td>{{ comparison.metric_differences.row_count.file1 }}</td>
                    <td>{{ comparison.metric_differences.row_count.file2 }}</td>
                    <td class="{% if comparison.metric_differences.row_count.difference > 0 %}diff-positive{% elif comparison.metric_differences.row_count.difference < 0 %}diff-negative{% endif %}">{{ comparison.metric_differences.row_count.difference|stringformat:"+d" }}</td>
                    <td class="{% if comparison.metric_differences.row_count.change_percent > 0 %}diff-positive{% elif comparison.metric_differences.row_count.change_percent < 0 %}diff-negative{% endif %}">{{ comparison.metric_differences.row_count.change_percent }}%</td>
                </tr>
            </table>
            
            <h3>Missing Values</h3>
            <table>
                <tr><th>Metric</th><th>File 1</th><th>File 2</th><th>Difference</th></tr>
                <tr>
                    <td>Count</td>
                    <td>{{ comparison.metric_differences.missing_values.count_file1 }}</td>
                    <td>{{ comparison.metric_differences.missing_values.count_file2 }}</td>
                    <td></td>
                </tr>
                <tr>
                    <td>Rate</td>
                    <td>{{ comparison.metric_differences.missing_values.rate_file1 }}%</td>
                    <td>{{ comparison.metric_differences.missing_values.rate_file2 }}%</td>
                    <td class="{% if comparison.metric_differences.missing_values.rate_difference > 0 %}diff-negative{% elif comparison.metric_differences.missing_values.rate_difference < 0 %}diff-positive{% endif %}">{{ comparison.metric_differences.missing_values.rate_difference }}%</td>
                </tr>
            </table>
        </div>
        {% endif %}
    </div>
</body>
</html>
"""
        return self.env.from_string(fallback_html)
    
    def save_report(self, content: str, output_path: str):
        """Save report to file."""
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)


def generate_html_profile_report(
    profile: Dict[str, Any],
    validation_results: Optional[Dict[str, Any]] = None,
    output_path: Optional[str] = None,
    template_path: Optional[str] = None
) -> str:
    """Convenience function to generate HTML profile report."""
    reporter = HTMLReporter(template_path)
    content = reporter.generate_profile_report(profile, validation_results)
    
    if output_path:
        reporter.save_report(content, output_path)
    
    return content


def generate_html_comparison_report(
    comparison: Dict[str, Any],
    output_path: Optional[str] = None,
    template_path: Optional[str] = None
) -> str:
    """Convenience function to generate HTML comparison report."""
    reporter = HTMLReporter(template_path)
    content = reporter.generate_comparison_report(comparison)
    
    if output_path:
        reporter.save_report(content, output_path)
    
    return content
