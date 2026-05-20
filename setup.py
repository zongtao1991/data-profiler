from setuptools import setup, find_packages

setup(
    name="data-profiler",
    version="0.1.0",
    packages=find_packages("src"),
    package_dir={"": "src"},
    install_requires=[
        "click>=8.0.0",
        "pandas>=1.3.0",
        "jinja2>=3.0.0",
        "chardet>=4.0.0",
        "pyyaml>=5.4.0",
    ],
    entry_points={
        "console_scripts": [
            "data-profiler=cli:cli",
        ],
    },
    package_data={
        "": ["templates/*.html"],
    },
    include_package_data=True,
    author="Data Profiler Team",
    description="A command-line tool for data quality analysis",
    python_requires=">=3.9",
)
