# Data Quality Report

Generated at: 2026-05-05T01:29:55.284561

## Basic Statistics

| Metric | Value |
|--------|-------|
| Row Count | 10 |
| Column Count | 8 |
| Total Cells | 80 |
| Memory Usage | 3.03 KB |
| Duplicate Rows | 0 |
| File Format | csv |
| Encoding | ascii |

## Missing Values

Total missing cells: 1 (1.25%)

### By Column

| Column | Missing Count | Missing Percent |
|--------|---------------|-----------------|
| age | 1 | 10.00% |

## Data Types

### Inferred Types

| Column | Inferred Type | Confidence | Original Dtype |
|--------|---------------|------------|----------------|
| id | numeric | 0.95 | int64 |
| name | string | 0.80 | object |
| age | numeric | 0.95 | float64 |
| email | string | 0.80 | object |
| score | numeric | 0.95 | float64 |
| status | string | 0.80 | object |
| created_at | date | 1.00 | object |
| is_active | boolean | 0.95 | bool |

## Column Statistics

### id

- Type: numeric
- Non-null count: 10
- Null count: 0 (0.00%)
- Unique count: 10 (100.00%)

#### Numeric Statistics

| Statistic | Value |
|-----------|-------|
| Mean | 5.5000 |
| Median | 5.5000 |
| Std Dev | 3.0277 |
| Min | 1.0 |
| Max | 10.0 |

#### Percentiles

| Percentile | Value |
|------------|-------|
| P25 | 3.2500 |
| P50 | 5.5000 |
| P75 | 7.7500 |
| P90 | 9.1000 |
| P99 | 9.9100 |

### name

- Type: string
- Non-null count: 10
- Null count: 0 (0.00%)
- Unique count: 10 (100.00%)

### age

- Type: numeric
- Non-null count: 9
- Null count: 1 (10.00%)
- Unique count: 9 (100.00%)

#### Numeric Statistics

| Statistic | Value |
|-----------|-------|
| Mean | 31.7778 |
| Median | 30.0000 |
| Std Dev | 6.8880 |
| Min | 22.0 |
| Max | 45.0 |

#### Percentiles

| Percentile | Value |
|------------|-------|
| P25 | 28.0000 |
| P50 | 30.0000 |
| P75 | 35.0000 |
| P90 | 39.4000 |
| P99 | 44.4400 |

### email

- Type: string
- Non-null count: 10
- Null count: 0 (0.00%)
- Unique count: 10 (100.00%)

### score

- Type: numeric
- Non-null count: 10
- Null count: 0 (0.00%)
- Unique count: 10 (100.00%)

#### Numeric Statistics

| Statistic | Value |
|-----------|-------|
| Mean | 89.7800 |
| Median | 90.2500 |
| Std Dev | 6.1919 |
| Min | 78.5 |
| Max | 99.0 |

#### Percentiles

| Percentile | Value |
|------------|-------|
| P25 | 87.3750 |
| P50 | 90.2500 |
| P75 | 93.9500 |
| P90 | 95.8500 |
| P99 | 98.6850 |

### status

- Type: string
- Non-null count: 10
- Null count: 0 (0.00%)
- Unique count: 3 (30.00%)

### created_at

- Type: date
- Non-null count: 10
- Null count: 0 (0.00%)
- Unique count: 10 (100.00%)

#### Date Statistics

- Min Date: 2023-01-15 00:00:00
- Max Date: 2023-10-25 00:00:00
- Date Range: 283 days
- Average Interval: 31.0 days

### is_active

- Type: boolean
- Non-null count: 10
- Null count: 0 (0.00%)
- Unique count: 2 (20.00%)

## Outliers

No outliers detected.
