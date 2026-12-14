#!/usr/bin/env python3
#!/usr/bin/env python3
"""
viz - General-purpose and quantitative financial visualization CLI.

Dependencies:
    pip install numpy pandas matplotlib seaborn openpyxl

Examples:
    viz data.csv
    viz data.csv --type candle
    viz data.csv --type dashboard
    viz data.csv --type returns
    viz data.csv --type rsi
    viz data.csv --type scatter --x volume --y close
"""

from __future__ import annotations

import argparse
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import matplotlib.patches as patches


VERSION = "1.0.0"

ALIASES = {
    "date": ["date", "datetime", "timestamp", "time"],
    "open": ["open", "o"],
    "high": ["high", "h"],
    "low": ["low", "l"],
    "close": ["close", "closing", "adj close", "adj_close", "c"],
    "volume": ["volume", "vol", "tick_volume", "tickvolume"],
    "returns": ["returns", "return", "pct_change"],
    "equity": ["equity", "portfolio_value", "balance", "nav"],
    "signal": ["signal", "side", "direction"],
    "price": ["price", "entry_price"],
}

FINANCIAL_TYPES = {
    "candle", "price", "volume", "returns", "cumulative",
    "drawdown", "volatility", "rsi", "macd", "bollinger",
    "rolling-sharpe", "return-dist", "monthly-returns",
    "risk", "equity", "trades", "rolling-correlation",
    "rolling-beta", "seasonality", "lag", "autocorrelation",
}


def log(message):
    print(f"[viz] {message}")


def find_col(df, requested=None, kind=None):
    """Resolve a column using explicit names or common aliases."""
    if requested:
        for col in df.columns:
            if str(col).lower() == requested.lower():
                return col
        raise ValueError(f"Column not found: {requested}")

    names = ALIASES.get(kind, [kind] if kind else [])
    lookup = {str(c).lower(): c for c in df.columns}

    for name in names:
        if name in lookup:
            return lookup[name]

    return None


def load_data(path):
    path = Path(path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    suffix = path.suffix.lower()

    if suffix == ".csv":
        df = pd.read_csv(path)
    elif suffix in (".xlsx", ".xls"):
        df = pd.read_excel(path)
    elif suffix == ".json":
        df = pd.read_json(path)
    else:
        raise ValueError(f"Unsupported file format: {suffix}")

    if df.empty:
        raise ValueError("Dataset is empty.")

    df.columns = [str(c).strip() for c in df.columns]
    return df


def prepare_data(df, date_col=None, sample=None):
    df = df.copy()

    if date_col:
        date_col = find_col(df, date_col)
    else:
        date_col = find_col(df, kind="date")

    if date_col:
        df[date_col] = pd.to_datetime(
            df[date_col], errors="coerce", utc=True
        )
        df = df.dropna(subset=[date_col])
        df = df.sort_values(date_col).set_index(date_col)

    if sample and len(df) > sample:
        df = df.sample(sample, random_state=42).sort_index()

    return df


def numeric_columns(df):
    return list(df.select_dtypes(include=np.number).columns)


def market_columns(df):
    result = {
        name: find_col(df, kind=name)
        for name in ("open", "high", "low", "close", "volume")
    }

    if result["close"] is None:
        raise ValueError(
            "A close/price column is required for financial analysis."
        )

    return result


def indicators(df, close, window=20):
    """Calculate common technical indicators without external libraries."""
    c = df[close].astype(float)

    out = pd.DataFrame(index=df.index)

    out["SMA"] = c.rolling(window).mean()
    out["EMA"] = c.ewm(span=window, adjust=False).mean()

    delta = c.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    avg_gain = gain.ewm(alpha=1 / 14, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1 / 14, adjust=False).mean()

    rs = avg_gain / avg_loss.replace(0, np.nan)
    out["RSI"] = 100 - (100 / (1 + rs))

    fast = c.ewm(span=12, adjust=False).mean()
    slow = c.ewm(span=26, adjust=False).mean()

    out["MACD"] = fast - slow
    out["MACD_SIGNAL"] = out["MACD"].ewm(
        span=9, adjust=False
    ).mean()

    std = c.rolling(window).std()
    out["BB_UPPER"] = out["SMA"] + 2 * std
    out["BB_LOWER"] = out["SMA"] - 2 * std

    out["RETURNS"] = c.pct_change()

    high = find_col(df, kind="high")
    low = find_col(df, kind="low")

    if high and low:
        prev_close = c.shift(1)
        tr = pd.concat(
            [
                df[high] - df[low],
                (df[high] - prev_close).abs(),
                (df[low] - prev_close).abs(),
            ],
            axis=1,
        ).max(axis=1)

        out["ATR"] = tr.ewm(
            alpha=1 / 14, adjust=False
        ).mean()

    return out


def financial_metrics(df, annualization=252, risk_free=0.0):
    cols = market_columns(df)
    close = df[cols["close"]].astype(float)

    returns = close.pct_change().dropna()

    if returns.empty:
        raise ValueError("Not enough observations to calculate metrics.")

    wealth = (1 + returns).cumprod()
    drawdown = wealth / wealth.cummax() - 1

    volatility = returns.std() * np.sqrt(annualization)
    excess = returns - risk_free / annualization

    sharpe = (
        excess.mean() / returns.std() * np.sqrt(annualization)
        if returns.std() > 0 else np.nan
    )

    downside = returns[returns < 0].std()
    sortino = (
        excess.mean() / downside * np.sqrt(annualization)
        if downside and not np.isnan(downside) else np.nan
    )

    total_return = wealth.iloc[-1] - 1
    years = len(returns) / annualization

    cagr = (
        wealth.iloc[-1] ** (1 / years) - 1
        if years > 0 and wealth.iloc[-1] > 0 else np.nan
    )

    max_dd = drawdown.min()

    calmar = cagr / abs(max_dd) if max_dd < 0 else np.nan

    var95 = returns.quantile(0.05)
    cvar95 = returns[returns <= var95].mean()

    return {
        "Observations": len(returns),
        "Total Return": total_return,
        "CAGR": cagr,
        "Annualized Volatility": volatility,
        "Sharpe Ratio": sharpe,
        "Sortino Ratio": sortino,
        "Calmar Ratio": calmar,
        "Maximum Drawdown": max_dd,
        "Historical VaR 95%": var95,
        "Expected Shortfall 95%": cvar95,
        "Skewness": returns.skew(),
        "Kurtosis": returns.kurt(),
        "Win Rate": (returns > 0).mean(),
        "Best Period": returns.max(),
        "Worst Period": returns.min(),
    }


def style(theme, palette):
    dark = theme == "dark"

    sns.set_theme(
        style="darkgrid" if dark else "whitegrid",
        palette=palette,
        context="notebook",
    )

    plt.rcParams.update({
        "figure.figsize": (12, 7),
        "figure.dpi": 110,
        "savefig.dpi": 180,
        "axes.titleweight": "bold",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "figure.facecolor": "#111827" if dark else "white",
        "axes.facecolor": "#111827" if dark else "white",
        "text.color": "white" if dark else "black",
        "axes.labelcolor": "white" if dark else "black",
        "xtick.color": "white" if dark else "black",
        "ytick.color": "white" if dark else "black",
    })


def finish(args, title=None):
    if title:
        plt.gcf().suptitle(title, fontsize=15, fontweight="bold")

    plt.tight_layout()

    if args.save:
        plt.savefig(args.save, bbox_inches="tight")
        log(f"Saved: {args.save}")

    if not args.no_show:
        plt.show()

    plt.close("all")


def candle_plot(df, cols, args):
    o, h, l, c = (
        df[cols[k]].astype(float)
        for k in ("open", "high", "low", "close")
    )

    if isinstance(df.index, pd.DatetimeIndex):
        x = mdates.date2num(df.index.to_pydatetime())
        width = max((np.median(np.diff(x)) * 0.65), 0.0001)
    else:
        x = np.arange(len(df))
        width = 0.65

    fig, ax = plt.subplots(figsize=(14, 7))

    for i, (op, hi, lo, cl) in enumerate(zip(o, h, l, c)):
        up = cl >= op
        color = "#26a69a" if up else "#ef5350"

        ax.vlines(x[i], lo, hi, color=color, linewidth=1)

        body = patches.Rectangle(
            (x[i] - width / 2, min(op, cl)),
            width,
            max(abs(cl - op), 1e-9),
            facecolor=color,
            edgecolor=color,
        )
        ax.add_patch(body)

    if isinstance(df.index, pd.DatetimeIndex):
        ax.xaxis_date()
        ax.xaxis.set_major_formatter(
            mdates.DateFormatter("%Y-%m-%d")
        )
        fig.autofmt_xdate()

    ax.set_title(args.title or "Candlestick Chart")
    ax.set_ylabel("Price")

    if args.log:
        ax.set_yscale("log")

    if args.indicators:
        ind = indicators(df, cols["close"])
        for name in args.indicators.split(","):
            name = name.strip().upper()
            if name in ind:
                ax.plot(x, ind[name], label=name)
        ax.legend()

    finish(args)


def plot_dashboard(df, args):
    cols = market_columns(df)
    close = df[cols["close"]].astype(float)
    returns = close.pct_change()

    fig, axes = plt.subplots(2, 2, figsize=(15, 10))

    axes[0, 0].plot(close)
    axes[0, 0].set_title("Price")

    sns.histplot(returns.dropna(), kde=True, ax=axes[0, 1])
    axes[0, 1].set_title("Return Distribution")

    wealth = (1 + returns.fillna(0)).cumprod()
    axes[1, 0].plot(wealth)
    axes[1, 0].set_title("Cumulative Returns")

    dd = wealth / wealth.cummax() - 1
    axes[1, 1].fill_between(
        np.arange(len(dd)), dd.values, 0, alpha=0.4
    )
    axes[1, 1].set_title("Drawdown")

    finish(args, "Financial Overview")


def plot_finance(df, args):
    cols = market_columns(df)
    close = df[cols["close"]].astype(float)
    returns = close.pct_change()
    wealth = (1 + returns.fillna(0)).cumprod()
    drawdown = wealth / wealth.cummax() - 1

    kind = args.type

    if kind == "dashboard":
        return plot_dashboard(df, args)

    if kind == "candle":
        required = ("open", "high", "low", "close")
        if not all(cols[k] for k in required):
            raise ValueError("Candlestick charts require OHLC columns.")
        return candle_plot(df, cols, args)

    if kind == "price":
        plt.figure()
        plt.plot(close, label="Close")

        if args.indicators:
            ind = indicators(df, cols["close"])
            for name in args.indicators.split(","):
                name = name.strip().upper()
                if name in ind:
                    plt.plot(ind[name], label=name)

        plt.legend()
        plt.title("Price and Indicators")

    elif kind == "volume":
        if not cols["volume"]:
            raise ValueError("Volume column not found.")
        plt.figure()
        plt.bar(df.index, df[cols["volume"]], width=0.8)
        plt.title("Trading Volume")

    elif kind == "returns":
        plt.figure()
        plt.plot(returns)
        plt.axhline(0, linestyle="--", alpha=0.5)
        plt.title("Periodic Returns")

    elif kind == "cumulative":
        plt.figure()
        plt.plot(wealth, label="Cumulative Growth")
        plt.title("Cumulative Returns")
        plt.legend()

    elif kind == "drawdown":
        plt.figure()
        plt.fill_between(
            np.arange(len(drawdown)),
            drawdown.values,
            0,
            alpha=0.4,
        )
        plt.title("Underwater / Drawdown Chart")

    elif kind == "volatility":
        plt.figure()
        plt.plot(
            returns.rolling(args.window).std()
            * np.sqrt(args.annualization)
        )
        plt.title("Rolling Annualized Volatility")

    elif kind == "rsi":
        ind = indicators(df, cols["close"])
        plt.figure()
        plt.plot(ind["RSI"])
        plt.axhline(70, linestyle="--")
        plt.axhline(30, linestyle="--")
        plt.ylim(0, 100)
        plt.title("Relative Strength Index")

    elif kind == "macd":
        ind = indicators(df, cols["close"])
        plt.figure()
        plt.plot(ind["MACD"], label="MACD")
        plt.plot(ind["MACD_SIGNAL"], label="Signal")
        plt.bar(
            np.arange(len(ind)),
            (ind["MACD"] - ind["MACD_SIGNAL"]).values,
            alpha=0.25,
            label="Histogram",
        )
        plt.legend()
        plt.title("MACD")

    elif kind == "bollinger":
        ind = indicators(df, cols["close"])
        plt.figure()
        plt.plot(close, label="Close")
        plt.plot(ind["SMA"], label="SMA")
        plt.plot(ind["BB_UPPER"], label="Upper Band")
        plt.plot(ind["BB_LOWER"], label="Lower Band")
        plt.fill_between(
            np.arange(len(ind)),
            ind["BB_LOWER"].values,
            ind["BB_UPPER"].values,
            alpha=0.1,
        )
        plt.legend()
        plt.title("Bollinger Bands")

    elif kind == "rolling-sharpe":
        excess = returns - args.risk_free / args.annualization
        roll = (
            excess.rolling(args.window).mean()
            / returns.rolling(args.window).std()
            * np.sqrt(args.annualization)
        )
        plt.figure()
        plt.plot(roll)
        plt.axhline(0, linestyle="--")
        plt.title("Rolling Sharpe Ratio")

    elif kind == "return-dist":
        plt.figure()
        sns.histplot(returns.dropna(), kde=True)
        plt.title("Return Distribution")

    elif kind == "monthly-returns":
        monthly = (1 + returns).resample("ME").prod() - 1
        if not isinstance(monthly.index, pd.DatetimeIndex):
            raise ValueError("Monthly returns require datetime data.")

        matrix = monthly.to_frame("return")
        matrix["year"] = matrix.index.year
        matrix["month"] = matrix.index.month
        matrix = matrix.pivot(
            index="year", columns="month", values="return"
        )
        plt.figure(figsize=(12, 5))
        sns.heatmap(
            matrix, annot=True, fmt=".1%",
            center=0, cmap="RdYlGn"
        )
        plt.title("Monthly Returns")

    elif kind == "risk":
        metrics = financial_metrics(
            df, args.annualization, args.risk_free
        )
        print("\nFINANCIAL RISK REPORT")
        print("=" * 45)
        for name, value in metrics.items():
            if isinstance(value, (float, np.floating)):
                print(f"{name:<28} {value:>12.4f}")
            else:
                print(f"{name:<28} {value:>12}")

        plt.figure()
        sns.barplot(
            x=["VaR", "Expected Shortfall"],
            y=[
                metrics["Historical VaR 95%"],
                metrics["Expected Shortfall 95%"],
            ],
        )
        plt.title("Historical Tail Risk")

    elif kind == "rolling-correlation":
        other = find_col(df, args.y)
        if not other:
            raise ValueError("Specify a second return/price column using --y.")

        pair_returns = df[[cols["close"], other]].pct_change()
        corr = pair_returns.iloc[:, 0].rolling(
            args.window
        ).corr(pair_returns.iloc[:, 1])

        plt.figure()
        plt.plot(corr)
        plt.axhline(0, linestyle="--")
        plt.ylim(-1, 1)
        plt.title("Rolling Correlation")

    elif kind == "rolling-beta":
        other = find_col(df, args.y)
        if not other:
            raise ValueError("Specify benchmark column using --y.")

        pair = df[[cols["close"], other]].pct_change().dropna()
        cov = pair.iloc[:, 0].rolling(args.window).cov(pair.iloc[:, 1])
        var = pair.iloc[:, 1].rolling(args.window).var()

        plt.figure()
        plt.plot(cov / var)
        plt.axhline(1, linestyle="--")
        plt.title("Rolling Beta")

    elif kind == "seasonality":
        if not isinstance(df.index, pd.DatetimeIndex):
            raise ValueError("Seasonality requires datetime data.")

        seasonal = returns.groupby(
            df.index.month
        ).mean()

        plt.figure()
        sns.barplot(x=seasonal.index, y=seasonal.values)
        plt.title("Average Returns by Month")
        plt.xlabel("Month")

    elif kind == "lag":
        plt.figure()
        sns.regplot(
            x=returns.shift(1),
            y=returns,
            scatter_kws={"alpha": 0.3},
        )
        plt.title("Return Lag Plot")

    elif kind == "autocorrelation":
        values = returns.dropna().values
        lags = min(args.lags, len(values) - 1)

        if lags < 1:
            raise ValueError("Insufficient observations.")

        acf = [
            pd.Series(values).autocorr(lag=i)
            for i in range(lags + 1)
        ]

        plt.figure()
        plt.bar(range(len(acf)), acf)
        plt.axhline(0, linestyle="--")
        plt.title("Return Autocorrelation")

    elif kind == "equity":
        equity = find_col(df, args.y, "equity")
        if equity is None:
            raise ValueError("Equity column not found. Use --y.")

        plt.figure()
        plt.plot(df[equity])
        plt.title("Strategy Equity Curve")

    elif kind == "trades":
        if not cols["volume"]:
            raise ValueError(
                "Use --y to specify a P&L column for trade analysis."
            )
        plt.figure()
        sns.histplot(df[cols["volume"]], kde=True)
        plt.title("Trade Volume Distribution")

    else:
        raise ValueError(f"Unsupported financial chart: {kind}")

    finish(args)


def plot_general(df, args):
    kind = args.type
    x = find_col(df, args.x) if args.x else None
    y = find_col(df, args.y) if args.y else None
    hue = find_col(df, args.hue) if args.hue else None

    if kind == "auto":
        nums = numeric_columns(df)
        if len(nums) >= 2:
            kind, x, y = "scatter", nums[0], nums[1]
        elif nums:
            kind, x = "hist", nums[0]
        else:
            raise ValueError("No numeric columns detected.")

    if kind == "dashboard":
        return plot_dashboard(df, args)

    if kind == "heatmap":
        plt.figure(figsize=(11, 8))
        sns.heatmap(
            df.select_dtypes(include=np.number).corr(),
            annot=True,
            cmap="coolwarm",
            center=0,
        )

    elif kind == "pair":
        cols = numeric_columns(df)
        if len(cols) > 8:
            cols = cols[:8]
            log("Pair plot limited to first 8 numeric columns.")
        grid = sns.pairplot(df[cols].sample(
            min(len(df), args.sample or 2000),
            random_state=42,
        ))
        grid.figure.suptitle("Pair Plot", y=1.02)
        if args.save:
            grid.figure.savefig(args.save, bbox_inches="tight")
            log(f"Saved: {args.save}")
        if not args.no_show:
            plt.show()
        plt.close("all")
        return

    else:
        if not x and kind not in ("hist", "kde", "count"):
            nums = numeric_columns(df)
            if nums:
                x = nums[0]

        if not y and kind in ("scatter", "line", "reg"):
            nums = numeric_columns(df)
            candidates = [c for c in nums if c != x]
            if candidates:
                y = candidates[0]

        plt.figure()

        if kind == "line":
            sns.lineplot(data=df, x=x, y=y, hue=hue)

        elif kind == "scatter":
            sns.scatterplot(data=df, x=x, y=y, hue=hue)

        elif kind == "bar":
            sns.barplot(data=df, x=x, y=y, hue=hue)

        elif kind == "hist":
            sns.histplot(data=df, x=x, hue=hue, kde=True)

        elif kind == "box":
            sns.boxplot(data=df, x=x, y=y, hue=hue)

        elif kind == "violin":
            sns.violinplot(data=df, x=x, y=y, hue=hue)

        elif kind == "kde":
            sns.kdeplot(data=df, x=x, hue=hue, fill=True)

        elif kind == "reg":
            sns.regplot(data=df, x=x, y=y)

        elif kind == "count":
            sns.countplot(data=df, x=x, hue=hue)

        elif kind == "ecdf":
            sns.ecdfplot(data=df, x=x, hue=hue)

        else:
            raise ValueError(f"Unknown chart type: {kind}")

    finish(args)


def show_info(df):
    print("\nDATASET INFORMATION")
    print("=" * 55)
    print(df.info())
    print("\nShape:", df.shape)
    print("\nMissing values:")
    print(df.isna().sum())
    print("\nDuplicates:", df.duplicated().sum())


def show_stats(df):
    print("\nDESCRIPTIVE STATISTICS")
    print("=" * 55)
    print(df.describe(include="all").T.to_string())


def build_parser():
    parser = argparse.ArgumentParser(
        prog="viz",
        description="General-purpose and financial visualization CLI.",
    )

    parser.add_argument("file", nargs="?")
    parser.add_argument("--type", default="auto")
    parser.add_argument("--x")
    parser.add_argument("--y")
    parser.add_argument("--hue")
    parser.add_argument("--date")

    parser.add_argument(
        "--theme", choices=["dark", "light"], default="dark"
    )
    parser.add_argument("--palette", default="deep")
    parser.add_argument("--title")
    parser.add_argument("--save")
    parser.add_argument("--no-show", action="store_true")
    parser.add_argument("--log", action="store_true")

    parser.add_argument("--stats", action="store_true")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--sample", type=int)
    parser.add_argument("--window", type=int, default=20)
    parser.add_argument("--annualization", type=int, default=252)
    parser.add_argument("--risk-free", type=float, default=0.0)
    parser.add_argument("--lags", type=int, default=30)
    parser.add_argument("--indicators")

    parser.add_argument("--types", action="store_true")
    parser.add_argument("--version", action="version", version=VERSION)

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    types = [
        "auto", "line", "scatter", "bar", "hist", "box",
        "violin", "heatmap", "pair", "kde", "reg",
        "count", "ecdf", "dashboard",
        "candle", "price", "volume", "returns", "cumulative",
        "drawdown", "volatility", "rsi", "macd", "bollinger",
        "rolling-sharpe", "return-dist", "monthly-returns",
        "risk", "rolling-correlation", "rolling-beta",
        "seasonality", "lag", "autocorrelation", "equity", "trades",
    ]

    if args.types:
        print("\nAvailable chart types:\n")
        for i, name in enumerate(types, 1):
            print(f"{i:2}. {name}")
        return

    if not args.file:
        parser.print_help()
        return

    try:
        if args.window < 1 or args.annualization < 1 or args.lags < 1:
            raise ValueError("Window, annualization and lags must be positive.")

        df = load_data(args.file)
        df = prepare_data(df, args.date, args.sample)

        log(f"Loaded {len(df):,} rows and {len(df.columns)} columns.")

        if args.info:
            show_info(df)

        if args.stats:
            show_stats(df)

        if args.info or args.stats:
            if args.type == "auto" and not args.save:
                return

        style(args.theme, args.palette)

        if args.type in FINANCIAL_TYPES or args.type == "dashboard":
            plot_finance(df, args)
        else:
            plot_general(df, args)

    except KeyboardInterrupt:
        log("Interrupted.")
        sys.exit(130)

    except Exception as exc:
        print(f"\nError: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

