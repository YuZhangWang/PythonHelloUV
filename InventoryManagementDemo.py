# @author: YuZhangWang

# @date: 2026-11-10 04:35:30

# @link: https://yuzhang.wang/


from __future__ import annotations


import argparse


from rich.panel import Panel

from rich.prompt import FloatPrompt, IntPrompt, Prompt

from rich.table import Table

from rich.console import Console as RichConsole


from HelloUv.Console import MakeConsole

from HelloUv.Inventory import (
    InsufficientStockError,
    Inventory,
    GenerateSampleInventory,
    InventoryReportRows,
)


def BuildInventoryTable(InventoryData: Inventory) -> Table:
    TableValue = Table(title="库存明细", show_lines=True)

    TableValue.add_column("SKU", style="bold cyan")

    TableValue.add_column("名称")

    TableValue.add_column("库存", justify="right")

    TableValue.add_column("补货线", justify="right")

    TableValue.add_column("单价", justify="right")

    TableValue.add_column("库存金额", justify="right")

    TableValue.add_column("状态", justify="center")

    for Row in InventoryReportRows(InventoryData):
        Status = "[red]低库存[/red]" if Row["低库存"] else "[green]正常[/green]"

        TableValue.add_row(
            str(Row["SKU"]),
            str(Row["名称"]),
            str(Row["库存"]),
            str(Row["补货线"]),
            f"CNY {Row['单价']}",
            f"CNY {Row['库存金额']}",
            Status,
        )

    return TableValue


def PrintSummary(InventoryData: Inventory, Console: RichConsole) -> None:
    LowStock = InventoryData.LowStockItems()

    Summary = Table.grid(padding=(0, 3))

    Summary.add_column(style="bold yellow")

    Summary.add_column()

    Summary.add_row("SKU 数量", str(len(InventoryData.ListItems())))

    Summary.add_row("库存总件数", str(InventoryData.TotalUnits()))

    Summary.add_row("库存总金额", f"CNY {InventoryData.TotalValue()}")

    Summary.add_row("低库存数量", str(len(LowStock)))

    if LowStock:
        Summary.add_row(
            "需要补货",
            "、".join(f"{Item.name}({Item.quantity})" for Item in LowStock),
        )

    Console.print(Panel(Summary, title="库存摘要", border_style="blue"))


def RunDemo(Console: RichConsole) -> None:
    InventoryValue = GenerateSampleInventory()

    Console.rule("[bold cyan]库存管理演示模式")

    Console.print("本程序展示了入库、出库、低库存检测、库存金额统计和异常处理。\n")

    Console.print(BuildInventoryTable(InventoryValue))

    PrintSummary(InventoryValue, Console)

    Console.rule("执行操作")

    Console.print("[cyan]出库：[/cyan] 机械键盘 × 2")

    InventoryValue.RemoveItem("KBD-001", 2)

    Console.print("[cyan]入库：[/cyan] 无线鼠标 × 6")

    InventoryValue.AddItem("MOU-001", "无线鼠标", 6, 3, 129)

    try:
        Console.print("[cyan]异常测试：[/cyan] 尝试出库显示器 × 99")

        InventoryValue.RemoveItem("MON-001", 99)

    except InsufficientStockError as exc:
        Console.print(f"[red]已捕获库存不足异常：[/red] {exc}")

    Console.print("\n操作后的库存：")

    Console.print(BuildInventoryTable(InventoryValue))

    PrintSummary(InventoryValue, Console)


def RunInteractive(Console: RichConsole) -> None:
    InventoryValue = GenerateSampleInventory()

    Console.rule("[bold cyan]库存管理交互模式")

    while True:
        Console.print(BuildInventoryTable(InventoryValue))

        PrintSummary(InventoryValue, Console)

        Console.print("\n[bold]菜单[/bold]\n1. 入库\n2. 出库\n3. 查看低库存\n4. 退出\n")

        Choice = Prompt.ask("请选择操作", choices=["1", "2", "3", "4"])

        if Choice == "1":
            Sku = Prompt.ask("SKU").strip().upper()

            Name = Prompt.ask("名称")

            QuantityValue = IntPrompt.ask("入库数量", default=1)

            ReorderLevel = IntPrompt.ask("补货线", default=3)

            UnitPrice = int(FloatPrompt.ask("单价", default=100.0))

            InventoryValue.AddItem(
                Sku,
                Name,
                quantity=QuantityValue,
                reorder_level=ReorderLevel,
                unit_price=UnitPrice,
            )

            Console.print("[green]入库完成。[/green]")

        elif Choice == "2":
            Sku = Prompt.ask("SKU").strip().upper()

            QuantityValue = IntPrompt.ask("出库数量", default=1)

            try:
                InventoryValue.RemoveItem(Sku, QuantityValue)

                Console.print("[green]出库完成。[/green]")

            except (KeyError, InsufficientStockError) as exc:
                Console.print(f"[red]操作失败：[/red] {exc}")

        elif Choice == "3":
            LowStock = InventoryValue.LowStockItems()

            if LowStock:
                for Item in LowStock:
                    Console.print(f"[yellow]{Item.name}[/yellow] 库存 {Item.quantity}，补货线 {Item.reorder_level}")

            else:
                Console.print("[green]当前没有低库存商品。[/green]")

        else:
            Console.print("[cyan]退出库存管理程序。[/cyan]")

            break


def Main() -> None:
    Parser = argparse.ArgumentParser(description="库存管理演示程序")

    Parser.add_argument(
        "--interactive",
        action="store_true",
        help="进入可手动输入菜单的交互模式",
    )

    args = Parser.parse_args()

    Console = MakeConsole()

    if args.interactive:
        try:
            RunInteractive(Console)

        except (KeyboardInterrupt, EOFError):
            Console.print("\n[yellow]已取消交互模式。[/yellow]")

    else:
        RunDemo(Console)


if __name__ == "__main__":
    Main()
