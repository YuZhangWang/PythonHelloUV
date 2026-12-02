# @author: YuZhangWang
# @date: 2026-11-10 04:35:10
# @link: https://yuzhang.wang/

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

MONTHS = [
    "一月",
    "二月",
    "三月",
    "四月",
    "五月",
    "六月",
    "七月",
    "八月",
    "九月",
    "十月",
    "十一月",
    "十二月",
]

SalesValues = {
    "线上": [42, 45, 51, 49, 58, 63, 61, 67, 72, 75, 82, 91],
    "门店": [38, 41, 39, 46, 48, 52, 50, 54, 57, 59, 61, 66],
    "企业": [22, 25, 31, 28, 35, 39, 42, 41, 47, 51, 55, 62],
}


def BuildSalesData() -> pd.DataFrame:
    Sales = pd.DataFrame({"月份": MONTHS, **SalesValues})
    Sales["总计"] = Sales[["线上", "门店", "企业"]].sum(axis=1)
    return Sales


def SummarizeSales(Sales: pd.DataFrame) -> dict[str, object]:
    if Sales.empty:
        raise ValueError("销售数据不能为空")

    ChannelColumns = ["线上", "门店", "企业"]
    ChannelTotals = {Channel: int(Sales[Channel].sum()) for Channel in ChannelColumns}
    BestMonthRow = Sales.loc[Sales["总计"].idxmax()]
    BestChannel = max(ChannelTotals, key=ChannelTotals.get)
    FirstTotal = int(Sales.iloc[0]["总计"])
    LastTotal = int(Sales.iloc[-1]["总计"])

    return {
        "annual_total": int(Sales["总计"].sum()),
        "monthly_average": round(float(Sales["总计"].mean()), 2),
        "best_month": str(BestMonthRow["月份"]),
        "best_month_total": int(BestMonthRow["总计"]),
        "best_channel": BestChannel,
        "channel_totals": ChannelTotals,
        "growth_percent": round((LastTotal - FirstTotal) / FirstTotal * 100, 2),
    }


def SaveCharts(Sales: pd.DataFrame, OutputDirectory: Path | str) -> list[Path]:
    Destination = Path(OutputDirectory)
    Destination.mkdir(parents=True, exist_ok=True)

    MonthLabels = [
        "Jan",
        "Feb",
        "Mar",
        "Apr",
        "May",
        "Jun",
        "Jul",
        "Aug",
        "Sep",
        "Oct",
        "Nov",
        "Dec",
    ]

    LinePath = Destination / "monthly_sales_trend.png"
    Fig, Ax = plt.subplots(figsize=(11, 5.8))
    Ax.plot(MonthLabels, Sales["总计"], marker="o", linewidth=2.4, color="#d1495b")
    Ax.fill_between(MonthLabels, Sales["总计"], alpha=0.16, color="#d1495b")
    Ax.set_title("Monthly Sales Trend")
    Ax.set_xlabel("Month")
    Ax.set_ylabel("Sales (10k CNY)")
    Ax.grid(axis="y", linestyle="--", alpha=0.35)
    Fig.tight_layout()
    Fig.savefig(LinePath, dpi=150)
    plt.close(Fig)

    BarPath = Destination / "sales_by_channel.png"
    Fig, Ax = plt.subplots(figsize=(11, 5.8))
    BottomValue = [0] * len(Sales)
    Colors = {"线上": "#2a9d8f", "门店": "#e9c46a", "企业": "#457b9d"}
    LegendLabels = {
        "线上": "Online",
        "门店": "Retail",
        "企业": "Enterprise",
    }
    for Channel in ["线上", "门店", "企业"]:
        Values = Sales[Channel].tolist()
        Ax.bar(
            MonthLabels,
            Values,
            bottom=BottomValue,
            label=LegendLabels[Channel],
            color=Colors[Channel],
        )
        BottomValue = [Base + Value for Base, Value in zip(BottomValue, Values)]
    Ax.set_title("Sales by Channel")
    Ax.set_xlabel("Month")
    Ax.set_ylabel("Sales (10k CNY)")
    Ax.legend(loc="upper left")
    Ax.grid(axis="y", linestyle="--", alpha=0.35)
    Fig.tight_layout()
    Fig.savefig(BarPath, dpi=150)
    plt.close(Fig)

    return [LinePath, BarPath]
