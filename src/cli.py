import click
import os
import sys
from typing import Optional

# Add src directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from loader import load_data
from profiler import profile_data
from validators import validate_data
from comparators import compare_data
from reporters.markdown import generate_markdown_profile_report, generate_markdown_comparison_report
from reporters.html import generate_html_profile_report, generate_html_comparison_report


def get_template_path() -> str:
    """Get the path to the templates directory."""
    cli_dir = os.path.dirname(os.path.abspath(__file__))
    src_dir = os.path.dirname(cli_dir)
    template_path = os.path.join(src_dir, 'templates')
    return template_path


def output_report(content: str, output_path: Optional[str] = None):
    """Output report to file or stdout."""
    if output_path:
        output_dir = os.path.dirname(output_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)
        click.echo(f"Report saved to: {output_path}")
    else:
        click.echo(content)


@click.group()
@click.version_option(version='0.1.0', prog_name='data-profiler')
def cli():
    """Data Profiler - A command-line tool for data quality analysis."""
    pass


@cli.command()
@click.argument('file', type=click.Path(exists=True, readable=True))
@click.option('--format', '-f', 'report_format', type=click.Choice(['md', 'html']), default='md', help='Report format (default: md)')
@click.option('--output', '-o', 'output_path', type=click.Path(), help='Output path (default: stdout)')
@click.option('--sample', '-s', type=int, help='Number of rows to sample (default: all)')
@click.option('--chunk', '-c', type=int, help='Chunk size for streaming large files')
@click.option('--rules', '-r', 'rules_path', type=click.Path(exists=True, readable=True), help='Validation rules file (YAML)')
@click.option('--encoding', '-e', help='Force encoding (skip auto-detection)')
@click.option('--file-format', 'force_format', type=click.Choice(['csv', 'json', 'jsonl']), help='Force file format')
def profile(
    file: str,
    report_format: str,
    output_path: Optional[str],
    sample: Optional[int],
    chunk: Optional[int],
    rules_path: Optional[str],
    encoding: Optional[str],
    force_format: Optional[str]
):
    """Analyze data quality and generate a report.
    
    FILE: Path to the data file (CSV/JSON/JSON Lines)
    """
    try:
        click.echo(f"Loading data from: {file}")
        
        df, metadata = load_data(
            file_path=file,
            encoding=encoding,
            sample=sample,
            chunk=chunk,
            file_format=force_format
        )
        
        click.echo(f"Loaded {len(df)} rows and {len(df.columns)} columns")
        click.echo(f"File format: {metadata.get('file_format', 'N/A')}")
        click.echo(f"Encoding: {metadata.get('encoding', 'N/A')}")
        
        click.echo("Profiling data...")
        profile_result = profile_data(df, metadata)
        
        validation_results = None
        if rules_path:
            click.echo(f"Running validation with rules from: {rules_path}")
            validation_results = validate_data(df, rules_path=rules_path)
        
        click.echo("Generating report...")
        template_path = get_template_path()
        
        if report_format == 'md':
            report = generate_markdown_profile_report(profile_result, validation_results)
        else:
            report = generate_html_profile_report(profile_result, validation_results, template_path=template_path)
        
        output_report(report, output_path)
        
        if validation_results:
            if validation_results.get('success'):
                click.echo(click.style("All validation rules passed!", fg='green'))
            else:
                click.echo(click.style(f"Validation failed: {validation_results.get('failed_rules', 0)} rules failed", fg='red'))
        
    except Exception as e:
        click.echo(click.style(f"Error: {str(e)}", fg='red'), err=True)
        sys.exit(1)


@cli.command()
@click.argument('file', type=click.Path(exists=True, readable=True))
@click.option('--rules', '-r', 'rules_path', type=click.Path(exists=True, readable=True), required=True, help='Validation rules file (YAML)')
@click.option('--format', '-f', 'report_format', type=click.Choice(['md', 'html']), default='md', help='Report format (default: md)')
@click.option('--output', '-o', 'output_path', type=click.Path(), help='Output path (default: stdout)')
@click.option('--sample', '-s', type=int, help='Number of rows to sample (default: all)')
@click.option('--encoding', '-e', help='Force encoding (skip auto-detection)')
@click.option('--file-format', 'force_format', type=click.Choice(['csv', 'json', 'jsonl']), help='Force file format')
def validate(
    file: str,
    rules_path: str,
    report_format: str,
    output_path: Optional[str],
    sample: Optional[int],
    encoding: Optional[str],
    force_format: Optional[str]
):
    """Run validation rules on a data file.
    
    FILE: Path to the data file (CSV/JSON/JSON Lines)
    """
    try:
        click.echo(f"Loading data from: {file}")
        
        df, metadata = load_data(
            file_path=file,
            encoding=encoding,
            sample=sample,
            file_format=force_format
        )
        
        click.echo(f"Loaded {len(df)} rows and {len(df.columns)} columns")
        click.echo(f"Running validation with rules from: {rules_path}")
        
        validation_results = validate_data(df, rules_path=rules_path)
        
        click.echo("Generating validation report...")
        template_path = get_template_path()
        
        if report_format == 'md':
            report = generate_markdown_profile_report({}, validation_results)
        else:
            report = generate_html_profile_report({}, validation_results, template_path=template_path)
        
        output_report(report, output_path)
        
        if validation_results.get('success'):
            click.echo(click.style("All validation rules passed!", fg='green'))
            sys.exit(0)
        else:
            click.echo(click.style(f"Validation failed: {validation_results.get('failed_rules', 0)} rules failed", fg='red'))
            click.echo(click.style(f"Pass rate: {validation_results.get('pass_rate_percent', 0):.2f}%", fg='yellow'))
            sys.exit(1)
        
    except Exception as e:
        click.echo(click.style(f"Error: {str(e)}", fg='red'), err=True)
        sys.exit(1)


@cli.command()
@click.argument('file1', type=click.Path(exists=True, readable=True))
@click.argument('file2', type=click.Path(exists=True, readable=True))
@click.option('--format', '-f', 'report_format', type=click.Choice(['md', 'html']), default='md', help='Report format (default: md)')
@click.option('--output', '-o', 'output_path', type=click.Path(), help='Output path (default: stdout)')
@click.option('--sample', '-s', type=int, help='Number of rows to sample (default: all)')
@click.option('--encoding', '-e', help='Force encoding (skip auto-detection)')
@click.option('--file-format', 'force_format', type=click.Choice(['csv', 'json', 'jsonl']), help='Force file format for both files')
def compare(
    file1: str,
    file2: str,
    report_format: str,
    output_path: Optional[str],
    sample: Optional[int],
    encoding: Optional[str],
    force_format: Optional[str]
):
    """Compare two data files and generate a difference report.
    
    FILE1: Path to the first data file (baseline)
    FILE2: Path to the second data file (comparison)
    """
    try:
        click.echo(f"Loading file 1: {file1}")
        df1, metadata1 = load_data(
            file_path=file1,
            encoding=encoding,
            sample=sample,
            file_format=force_format
        )
        click.echo(f"File 1: {len(df1)} rows, {len(df1.columns)} columns")
        
        click.echo(f"Loading file 2: {file2}")
        df2, metadata2 = load_data(
            file_path=file2,
            encoding=encoding,
            sample=sample,
            file_format=force_format
        )
        click.echo(f"File 2: {len(df2)} rows, {len(df2.columns)} columns")
        
        click.echo("Comparing files...")
        comparison_result = compare_data(df1, df2, metadata1, metadata2)
        
        click.echo("Generating comparison report...")
        template_path = get_template_path()
        
        if report_format == 'md':
            report = generate_markdown_comparison_report(comparison_result)
        else:
            report = generate_html_comparison_report(comparison_result, template_path=template_path)
        
        output_report(report, output_path)
        
        if comparison_result.get('has_differences'):
            click.echo(click.style("Differences detected between files", fg='yellow'))
        else:
            click.echo(click.style("No significant differences detected", fg='green'))
        
    except Exception as e:
        click.echo(click.style(f"Error: {str(e)}", fg='red'), err=True)
        sys.exit(1)


if __name__ == '__main__':
    cli()
