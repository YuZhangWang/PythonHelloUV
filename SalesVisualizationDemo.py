# @author: YuZhangWang
# @date: 2026-11-10 04:35:30
# @link: https://yuzhang.wang/

from pathlib import Path

from rich.panel import Panel
from rich.table import Table

from HelloUv.Console import MakeConsole
from HelloUv.SalesVisualization import (
    BuildSalesData,
    SaveCharts,
    SummarizeSales,
)


def Main() -> None:
    Console = MakeConsole()
    Sales = BuildSalesData()
    Summary = SummarizeSales(Sales)
    ChartPaths = SaveCharts(Sales, Path("outputs"))

    Console.rule("[bold cyan]年度销售数据分析")
    Console.print("使用 pandas 计算汇总指标，并使用 Matplotlib 生成趋势图和渠道堆叠图。\n")

    TableValue = Table(title="月度销售数据（万元）")
    TableValue.add_column("月份", style="bold")
    TableValue.add_column("线上", justify="right")
    TableValue.add_column("门店", justify="right")
    TableValue.add_column("企业", justify="right")
    TableValue.add_column("总计", justify="right", style="bold green")

    for Row in Sales.itertuples(index=False):
        TableValue.add_row(
            Row.月份,
            str(Row.线上),
            str(Row.门店),
            str(Row.企业),
            str(Row.总计),
        )
    Console.print(TableValue)

    SummaryGrid = Table.grid(padding=(0, 3))
    SummaryGrid.add_column(style="bold yellow")
    SummaryGrid.add_column()
    SummaryGrid.add_row("全年销售额", f"{Summary['annual_total']} 万元")
    SummaryGrid.add_row("月均销售额", f"{Summary['monthly_average']:.2f} 万元")
    SummaryGrid.add_row("最佳月份", Summary["best_month"])
    SummaryGrid.add_row("最佳月销售额", f"{Summary['best_month_total']} 万元")
    SummaryGrid.add_row("最佳渠道", Summary["best_channel"])
    SummaryGrid.add_row("首尾增长", f"{Summary['growth_percent']:.2f}%")
    Console.print(Panel(SummaryGrid, title="核心指标", border_style="green"))

    ChannelTable = Table(title="渠道全年合计")
    ChannelTable.add_column("渠道")
    ChannelTable.add_column("销售额（万元）", justify="right")
    for Channel, Total in Summary["channel_totals"].items():
        ChannelTable.add_row(Channel, str(Total))
    Console.print(ChannelTable)

    for PathValue in ChartPaths:
        Console.print(f"[green]图表已保存：[/green] {PathValue.resolve()}")


if __name__ == "__main__":
    Main()
