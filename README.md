# viz

**A General-Purpose and Quantitative Financial Visualization CLI**

`viz` is a lightweight, command-line data visualization and financial analysis tool built with Python. It transforms CSV, Excel, and JSON datasets into informative visualizations, statistical summaries, and quantitative financial reports.

It supports general-purpose data visualization, technical indicators, market analysis, portfolio performance evaluation, risk metrics, and statistical analysis — all through a single CLI interface.

## Features

### General-Purpose Visualization
- Automatic chart selection based on dataset columns.
- Line, scatter, bar, histogram, box, and violin plots.
- Kernel density estimation (KDE).
- Regression and count plots.
- Empirical cumulative distribution functions (ECDF).
- Correlation heatmaps.
- Pairwise relationships between numerical variables.
- Multi-panel data dashboards.

### Financial Visualization
- Candlestick charts.
- Price charts with technical indicators.
- Trading volume visualization.
- Periodic and cumulative returns.
- Drawdown analysis.
- Rolling volatility.
- RSI (Relative Strength Index).
- MACD (Moving Average Convergence Divergence).
- Bollinger Bands.
- Rolling Sharpe ratio.
- Monthly returns heatmaps.
- Rolling correlation and beta.
- Market seasonality.
- Return lag plots and autocorrelation.
- Equity curve visualization.
- Trade distribution analysis.

### Quantitative Analysis
- Total return.
- Compound Annual Growth Rate (CAGR).
- Annualized volatility.
- Sharpe ratio.
- Sortino ratio.
- Calmar ratio.
- Maximum drawdown.
- Historical Value at Risk (VaR).
- Expected Shortfall (CVaR).
- Return skewness and kurtosis.
- Win rate.
- Best and worst periods.

### Additional Capabilities
- Dark and light themes.
- Custom color palettes.
- Automatic date-column detection.
- Common financial column aliases.
- Dataset information and descriptive statistics.
- Randomized dataset sampling.
- Save charts to image files.
- Suppress interactive chart windows for automated workflows.
- Logarithmic price-axis support.

## Requirements

- Python 3.10+
- NumPy
- pandas
- Matplotlib
- Seaborn
- openpyxl

## Installation

Install the dependencies:

```bash
pip install numpy pandas matplotlib seaborn openpyxl
```

### Running Directly

Clone or download the project and execute:

```bash
python viz.py data.csv
```

### Installing as a CLI Command

Add the following entry point to your `pyproject.toml`:

```toml
[project]
name = "viz"
version = "1.0.0"
description = "General-purpose and quantitative financial visualization CLI"
requires-python = ">=3.10"
dependencies = [
    "numpy",
    "pandas",
    "matplotlib",
    "seaborn",
    "openpyxl"
]

[project.scripts]
viz = "viz:main"
```

Install the project:

```bash
pip install .
```

You can now invoke it directly:

```bash
viz --help
```

## Supported File Formats

`viz` supports the following input formats:

| Format | Extension | Reader |
|---|---|---|
| CSV | `.csv` | pandas |
| Excel | `.xlsx`, `.xls` | pandas |
| JSON | `.json` | pandas |

Example:

```bash
viz market_data.csv
viz market_data.xlsx
viz market_data.json
```

## Usage

The general command syntax is:

```bash
viz FILE [OPTIONS]
```

Display the help menu:

```bash
viz --help
```

Display the version:

```bash
viz --version
```

List every supported visualization:

```bash
viz --types
```

## Command-Line Options

| Option | Description | Default |
|---|---|---|
| `file` | Input dataset | None |
| `--type` | Visualization type | `auto` |
| `--x` | X-axis column | Automatic |
| `--y` | Y-axis column | Automatic |
| `--hue` | Grouping/color column | None |
| `--date` | Date/time column | Automatic |
| `--theme` | Visualization theme (`dark`, `light`) | `dark` |
| `--palette` | Seaborn color palette | `deep` |
| `--title` | Custom chart title | None |
| `--save` | Save chart to a file | None |
| `--no-show` | Prevent interactive display | False |
| `--log` | Enable logarithmic price axis where supported | False |
| `--stats` | Display descriptive statistics | False |
| `--info` | Display dataset information | False |
| `--sample` | Randomly sample a specified number of rows | None |
| `--window` | Rolling/indicator window | `20` |
| `--annualization` | Annualization factor | `252` |
| `--risk-free` | Annual risk-free rate | `0.0` |
| `--lags` | Maximum autocorrelation lag | `30` |
| `--indicators` | Comma-separated indicators for price charts | None |
| `--types` | List available chart types | False |
| `--version` | Display version | None |

## Visualization Types

### General-Purpose Charts

| Type | Description |
|---|---|
| `auto` | Automatically select a chart |
| `line` | Line chart |
| `scatter` | Scatter plot |
| `bar` | Bar chart |
| `hist` | Histogram with KDE |
| `box` | Box plot |
| `violin` | Violin plot |
| `heatmap` | Numerical correlation heatmap |
| `pair` | Pairwise numerical relationships |
| `kde` | Kernel density estimation |
| `reg` | Regression plot |
| `count` | Categorical count plot |
| `ecdf` | Empirical cumulative distribution |
| `dashboard` | Financial overview dashboard |

### Financial Charts

| Type | Description |
|---|---|
| `candle` | OHLC candlestick chart |
| `price` | Closing price chart |
| `volume` | Trading volume |
| `returns` | Periodic returns |
| `cumulative` | Cumulative growth |
| `drawdown` | Portfolio drawdown |
| `volatility` | Rolling annualized volatility |
| `rsi` | Relative Strength Index |
| `macd` | MACD and signal line |
| `bollinger` | Bollinger Bands |
| `rolling-sharpe` | Rolling Sharpe ratio |
| `return-dist` | Return distribution |
| `monthly-returns` | Monthly return heatmap |
| `risk` | Financial risk report |
| `rolling-correlation` | Rolling correlation |
| `rolling-beta` | Rolling beta |
| `seasonality` | Average returns by month |
| `lag` | Return lag plot |
| `autocorrelation` | Return autocorrelation |
| `equity` | Strategy equity curve |
| `trades` | Trade volume distribution |

## Examples

### 1. Automatic Visualization

Automatically select a visualization based on the numerical columns:

```bash
viz data.csv
```

### 2. General-Purpose Charts

Line chart:

```bash
viz data.csv --type line --x date --y close
```

Scatter plot:

```bash
viz data.csv --type scatter --x volume --y close
```

Bar chart:

```bash
viz data.csv --type bar --x category --y value
```

Histogram:

```bash
viz data.csv --type hist --x close
```

Correlation heatmap:

```bash
viz data.csv --type heatmap
```

Pair plot:

```bash
viz data.csv --type pair
```

Dashboard:

```bash
viz data.csv --type dashboard
```

### 3. Financial Charts

Candlestick chart:

```bash
viz market.csv --type candle
```

Price chart:

```bash
viz market.csv --type price
```

Price chart with indicators:

```bash
viz market.csv --type price --indicators SMA,EMA,RSI,MACD
```

Trading volume:

```bash
viz market.csv --type volume
```

Returns:

```bash
viz market.csv --type returns
```

Cumulative returns:

```bash
viz market.csv --type cumulative
```

Drawdown:

```bash
viz market.csv --type drawdown
```

Rolling volatility:

```bash
viz market.csv --type volatility --window 30
```

RSI:

```bash
viz market.csv --type rsi
```

MACD:

```bash
viz market.csv --type macd
```

Bollinger Bands:

```bash
viz market.csv --type bollinger
```

### 4. Quantitative Risk Analysis

Generate a financial risk report:

```bash
viz market.csv --type risk
```

Use a custom annualization factor:

```bash
viz market.csv --type risk --annualization 252
```

Include a risk-free rate:

```bash
viz market.csv --type risk --risk-free 0.05
```

Rolling Sharpe ratio:

```bash
viz market.csv --type rolling-sharpe --window 60
```

### 5. Market Relationship Analysis

Rolling correlation:

```bash
viz market.csv --type rolling-correlation --y benchmark
```

Rolling beta:

```bash
viz market.csv --type rolling-beta --y benchmark
```

Seasonality:

```bash
viz market.csv --type seasonality
```

Autocorrelation:

```bash
viz market.csv --type autocorrelation --lags 30
```

### 6. Dataset Inspection

Display dataset information:

```bash
viz data.csv --info
```

Display descriptive statistics:

```bash
viz data.csv --stats
```

Display both:

```bash
viz data.csv --info --stats
```

### 7. Exporting Charts

Save a chart:

```bash
viz market.csv --type candle --save candlestick.png
```

Save without displaying the interactive window:

```bash
viz market.csv --type dashboard --save dashboard.png --no-show
```

Use a light theme:

```bash
viz data.csv --type line --theme light
```

Use a different color palette:

```bash
viz data.csv --type scatter --x volume --y close --palette viridis
```

Use a logarithmic price axis:

```bash
viz market.csv --type candle --log
```

### 8. Working with Large Datasets

Randomly sample observations:

```bash
viz large_dataset.csv --sample 5000
```

Combine sampling and chart export:

```bash
viz large_dataset.csv --sample 10000 --type scatter --x volume --y close --save scatter.png --no-show
```

## Supported Financial Column Names

`viz` automatically recognizes common financial column names and aliases.

| Data | Recognized Names |
|---|---|
| Date | `date`, `datetime`, `timestamp`, `time` |
| Open | `open`, `o` |
| High | `high`, `h` |
| Low | `low`, `l` |
| Close | `close`, `closing`, `adj close`, `adj_close`, `c` |
| Volume | `volume`, `vol`, `tick_volume`, `tickvolume` |
| Returns | `returns`, `return`, `pct_change` |
| Equity | `equity`, `portfolio_value`, `balance`, `nav` |
| Signal | `signal`, `side`, `direction` |
| Price | `price`, `entry_price` |

Column matching is case-insensitive.

You can also explicitly specify column names using `--x`, `--y`, `--date`, and `--hue`.

## Expected Financial Dataset Structure

For financial visualizations, the dataset should contain a closing-price column.

For candlestick charts, OHLC columns are required.

Example CSV:

```csv
time,open,high,low,close,volume
2026-01-01 00:00:00,1.1050,1.1080,1.1030,1.1070,1200
2026-01-01 00:05:00,1.1070,1.1090,1.1040,1.1060,1350
2026-01-01 00:10:00,1.1060,1.1100,1.1050,1.1090,1500
2026-01-01 00:15:00,1.1090,1.1120,1.1070,1.1110,1800
```

The date column is automatically detected and converted to a UTC datetime index.

## Technical Indicators

The application calculates the following indicators internally using NumPy and pandas.

| Indicator | Calculation |
|---|---|
| SMA | Simple Moving Average |
| EMA | Exponential Moving Average |
| RSI | Relative Strength Index |
| MACD | Moving Average Convergence Divergence |
| MACD Signal | 9-period EMA of MACD |
| Bollinger Upper | SMA + 2 standard deviations |
| Bollinger Lower | SMA - 2 standard deviations |
| ATR | Average True Range |
| Returns | Percentage price changes |

The default indicator window is 20 periods. RSI and ATR use a 14-period smoothing configuration, while MACD uses 12, 26, and 9 periods.

## Financial Metrics

The `risk` visualization calculates:

| Metric | Description |
|---|---|
| Observations | Number of return observations |
| Total Return | Overall compounded return |
| CAGR | Compound Annual Growth Rate |
| Annualized Volatility | Annualized standard deviation |
| Sharpe Ratio | Risk-adjusted return |
| Sortino Ratio | Downside-risk-adjusted return |
| Calmar Ratio | CAGR relative to maximum drawdown |
| Maximum Drawdown | Largest peak-to-trough decline |
| Historical VaR 95% | Fifth-percentile return |
| Expected Shortfall 95% | Average return in the worst 5% tail |
| Skewness | Return distribution asymmetry |
| Kurtosis | Return distribution tail characteristics |
| Win Rate | Proportion of positive returns |
| Best Period | Highest observed periodic return |
| Worst Period | Lowest observed periodic return |

**Note:** Financial metrics depend on the selected annualization factor and the quality and frequency of the input data. The default factor of 252 assumes 252 periods per year, which is conventionally used for daily trading data. Adjust it for other frequencies.

## Project Structure

A minimal installation can use the following structure:

```text
viz/
├── viz.py
├── README.md
└── pyproject.toml
```

## Error Handling

The CLI reports errors for conditions including:

- Missing input files.
- Unsupported file extensions.
- Empty datasets.
- Missing required financial columns.
- Missing OHLC columns for candlestick charts.
- Missing columns specified through `--x` or `--y`.
- Insufficient observations for certain calculations.
- Invalid rolling-window and annualization parameters.

Errors are printed to standard error, and execution exits with a non-zero status.

## Limitations

- Financial calculations operate on the supplied dataset; they do not fetch market data.
- The tool does not execute trades or connect to brokers.
- It does not perform automated strategy optimization.
- Financial reports depend on appropriate input data and annualization assumptions.
- Some financial chart types require specific columns or datetime-indexed data.
- The tool is a visualization and analysis utility, not a trading recommendation system.

## Version

**Current Version:** `1.0.0`

## License

Choose and include a license file before distributing the project.

---

**viz — Visualize data. Analyze markets. Understand risk.**
