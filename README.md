# Data Profiler — 数据质量分析 CLI 工具

**技术栈:** Python

---


### 项目概述

一个命令行工具，用于快速分析数据文件（CSV/JSON/JSON Lines）的质量，自动生成可读的数据质量报告。面向数据工程师和分析师，在数据入库或 ETL 前快速体检。

### 功能需求

### 1. 数据加载（loader.py）

- 支持 CSV、JSON（数组）、JSON Lines 三种格式
- 自动检测文件编码（chardet），confidence < 0.7 时回退 UTF-8 并打印警告
- CSV 自动检测分隔符（逗号/制表符/分号）
- 自动推断数据类型（数值/日期/分类/布尔）
- 大文件支持：`--sample N` 采样前 N 行，`--chunk N` 流式读取（每次 N 行）

### 2. 数据分析（profiler.py）

- **基本统计**：行数、列数、内存占用、文件大小
- **缺失值统计**：每列缺失数量和缺失率
- **数据类型分布**：各列推断类型及置信度
- **数值列统计**：均值、中位数、标准差、最小值、最大值、P25/P75/P90/P99
- **分类列统计**：唯一值数量、Top 10 频率分布
- **日期列统计**：时间范围、间隔分布
- **异常值检测**：IQR 方法（Q1 - 1.5×IQR ~ Q3 + 1.5×IQR 之外的值）

### 3. 数据验证（validators.py）

- 支持 YAML 格式的验证规则配置
- 内置规则：
  - `not_null`：列不允许为空
  - `unique`：列值唯一
  - `range`：数值在指定范围内
  - `regex`：列值匹配正则表达式
  - `enum`：列值在指定枚举列表中
  - `date_format`：日期列格式校验
- 验证结果统计：通过率、失败详情

### 4. 数据对比（comparators.py）

- 对比两个数据文件的结构差异（列名、类型）
- 对比行数、缺失率等指标变化
- 输出差异报告

### 5. 报告生成

#### Markdown 报告（reporters/markdown.py）
- 纯文本格式，适合终端查看和 Git 记录
- 表格用 Markdown 语法

#### HTML 报告（reporters/html.py）
- 内嵌 CSS，单文件可分享
- 使用 Jinja2 模板（templates/report.html）
- 包含数据分布的 ASCII 图表（终端）和 HTML 条形图（报告）

### 6. CLI 接口（cli.py）

```bash
# 分析数据质量
data-profiler profile <file> [options]
  --format md|html       报告格式（默认 md）
  --output <path>        输出路径（默认 stdout）
  --sample <n>           采样行数（默认全量）
  --chunk <n>            流式读取每批行数
  --rules <path>         验证规则文件（YAML）
  --encoding <enc>       强制指定编码（跳过自动检测）

# 单独运行验证
data-profiler validate <file> --rules <path>

# 对比两个文件
data-profiler compare <file1> <file2> [options]
  --format md|html
  --output <path>
```

### 技术要求

- Python 3.9+
- 依赖：click、pandas、jinja2、chardet、pyyaml
- 无外部服务依赖，纯本地 CLI 工具
- Windows/Linux/macOS 跨平台兼容

### 项目结构

```
data-profiler/
├── src/
│   ├── __init__.py
│   ├── cli.py              # CLI 入口，参数解析
│   ├── loader.py           # 数据加载，编码检测，类型推断
│   ├── profiler.py         # 统计分析，异常值检测
│   ├── validators.py       # 验证规则引擎
│   ├── comparators.py      # 数据对比
│   ├── reporters/
│   │   ├── __init__.py
│   │   ├── markdown.py     # Markdown 报告生成
│   │   └── html.py         # HTML 报告生成
│   └── utils.py            # 工具函数
├── templates/
│   └── report.html         # HTML 报告 Jinja2 模板
├── rules/
│   └── example.yaml        # 示例验证规则
├── tests/
│   ├── test_loader.py
│   ├── test_profiler.py
│   └── test_validators.py
├── requirements.txt
├── setup.py
└── README.md
```

### 验证规则示例（rules/example.yaml）

```yaml
rules:
  - column: id
    type: not_null
  - column: id
    type: unique
  - column: age
    type: range
    min: 0
    max: 150
  - column: email
    type: regex
    pattern: "^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\\.[a-zA-Z0-9-.]+$"
  - column: status
    type: enum
    values: ["active", "inactive", "pending"]
  - column: created_at
    type: date_format
    format: "%Y-%m-%d"
```

### 验收标准

1. 能正确加载 CSV/JSON/JSON Lines 文件并自动推断类型
2. 生成的统计摘要数值准确
3. 异常值检测结果合理且与验证规则一致
4. HTML 报告在浏览器中正确渲染，无 XSS 风险
5. 验证规则能正确执行，失败原因清晰
6. 大文件（100MB+）使用 `--chunk` 不会 OOM
7. 编码检测准确，GBK/UTF-8/Latin-1 正确识别
8. 错误处理友好（格式错误、编码错误、规则语法错误等）
9. `--help` 输出与实际行为一致
10. 导出 CSV 时 Windows Excel 打开不乱码

### 注意事项

- chardet 检测 confidence 低于 0.7 时必须警告用户
- HTML 报告中的用户数据必须转义，防止 XSS
- 数值列中的 "N/A"、"--"、""、"null" 等应被识别为缺失值
- JSON Lines 格式中空行应跳过而非报错
- 异常值检测和验证规则如果用不同算法，结果可能矛盾——需要在文档中说明

