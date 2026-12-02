# @author: YuZhangWang
# @date: 2026-11-10 04:35:30
# @link: https://yuzhang.wang/

from collections import Counter

from rich.panel import Panel
from rich.table import Table

from HelloUv.Console import MakeConsole
from HelloUv.LocalApi import FetchDemoPayload


def Main() -> None:
    Console = MakeConsole()
    Console.rule("[bold cyan]本地 HTTP API 调用演示")
    Console.print(
        "程序会先在 127.0.0.1 的随机端口启动临时 HTTP 服务，然后使用 requests 请求 /api/users，最后自动关闭服务。\n"
    )

    Result = FetchDemoPayload()
    Users = Result["users"]

    Console.print(
        Panel(
            f"HTTP 状态码：{Result['status_code']}\n请求耗时：{Result['elapsed_ms']:.2f} ms\n用户数量：{len(Users)}",
            title="请求结果",
            border_style="green",
        )
    )

    TableValue = Table(title="API 返回并规范化后的用户")
    TableValue.add_column("ID", justify="right")
    TableValue.add_column("姓名", style="bold cyan")
    TableValue.add_column("部门")
    TableValue.add_column("状态", justify="center")

    for User in Users:
        StatusStyle = "green" if User["active"] else "red"
        TableValue.add_row(
            str(User["id"]),
            User["name"],
            User["department"],
            f"[{StatusStyle}]{User['status']}[/]",
        )
    Console.print(TableValue)

    DepartmentCounts = Counter(User["department"] for User in Users)
    DeptTable = Table(title="部门分布")
    DeptTable.add_column("部门")
    DeptTable.add_column("人数", justify="right")
    for Department, Count in sorted(DepartmentCounts.items()):
        DeptTable.add_row(Department, str(Count))
    Console.print(DeptTable)

    ActiveCount = sum(1 for User in Users if User["active"])
    Console.print(
        Panel(
            f"活跃用户：{ActiveCount}\n"
            f"停用用户：{len(Users) - ActiveCount}\n"
            "本地服务已经关闭，没有向外部网站发送请求。",
            title="最终摘要",
            border_style="blue",
        )
    )


if __name__ == "__main__":
    Main()
