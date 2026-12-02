# @author: YuZhangWang
# @date: 2026-11-10 04:35:30
# @link: https://yuzhang.wang/

from pathlib import Path

from rich.panel import Panel
from rich.table import Table

from HelloUv.Console import MakeConsole
from HelloUv.ScoreReport import (
    BuildStudentReport,
    SaveScoreReport,
    SummarizeScores,
)


def Main() -> None:
    Console = MakeConsole()
    Report = BuildStudentReport()
    Summary = SummarizeScores(Report)
    OutputPath = SaveScoreReport(Report, Path("outputs"))

    Console.rule("[bold cyan]学生成绩分析报告")
    Console.print("本程序使用 NumPy 计算、pandas 聚合和 Rich 表格展示，所有数据均为本机固定模拟数据。\n")

    TableValue = Table(title="学生成绩明细", show_lines=True)
    TableValue.add_column("排名", justify="right")
    TableValue.add_column("姓名", style="bold")
    TableValue.add_column("语文", justify="right")
    TableValue.add_column("数学", justify="right")
    TableValue.add_column("英语", justify="right")
    TableValue.add_column("总分", justify="right", style="bold")
    TableValue.add_column("平均分", justify="right")
    TableValue.add_column("等级", justify="center")
    TableValue.add_column("优秀", justify="center")

    GradeStyle = {
        "A": "bold green",
        "B": "cyan",
        "C": "yellow",
        "D": "bold red",
    }

    for Row in Report.itertuples(index=False):
        TableValue.add_row(
            str(Row.排名),
            Row.姓名,
            str(Row.语文),
            str(Row.数学),
            str(Row.英语),
            str(Row.总分),
            f"{Row.平均分:.2f}",
            f"[{GradeStyle[Row.等级]}]{Row.等级}[/]",
            Row.是否优秀,
        )

    Console.print(TableValue)

    SummaryGrid = Table.grid(padding=(0, 3))
    SummaryGrid.add_column(style="bold yellow")
    SummaryGrid.add_column()
    SummaryGrid.add_row("学生人数", str(Summary["student_count"]))
    SummaryGrid.add_row("班级平均分", f"{Summary['class_average']:.2f}")
    SummaryGrid.add_row("最高总分", str(Summary["highest_total"]))
    SummaryGrid.add_row("最低总分", str(Summary["lowest_total"]))
    SummaryGrid.add_row("最高分学生", Summary["top_student"])
    SummaryGrid.add_row("需要关注", Summary["needs_attention_student"])
    SummaryGrid.add_row("优秀人数", str(Summary["excellent_count"]))
    SummaryGrid.add_row("优势科目", Summary["best_subject"])
    SummaryGrid.add_row("薄弱科目", Summary["weakest_subject"])
    Console.print(Panel(SummaryGrid, title="班级摘要", border_style="green"))

    SubjectTable = Table(title="学科平均分")
    SubjectTable.add_column("科目")
    SubjectTable.add_column("平均分", justify="right")
    for Subject, Average in Summary["subject_averages"].items():
        SubjectTable.add_row(Subject, f"{Average:.2f}")
    Console.print(SubjectTable)

    Console.print(f"\n[green]CSV 已保存：[/green] {OutputPath.resolve()}")
    Console.print("[dim]运行结束：成绩统计、排名、等级和 CSV 输出全部完成。[/dim]")


if __name__ == "__main__":
    Main()
