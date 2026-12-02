# @author: YuZhangWang
# @date: 2026-11-10 04:34:29
# @link: https://yuzhang.wang/

import pytest

from HelloUv.Inventory import (
    InsufficientStockError,
    Inventory,
    GenerateSampleInventory,
    InventoryReportRows,
)


def test_inventory_supports_add_remove_and_lookup():
    InventoryValue = Inventory()
    InventoryValue.AddItem("KBD-001", "机械键盘", quantity=12, reorder_level=4, unit_price=399)
    InventoryValue.RemoveItem("KBD-001", 3)

    Item = InventoryValue.GetItem("KBD-001")
    assert Item["quantity"] == 9
    assert Item["name"] == "机械键盘"


def test_inventory_rejects_missing_or_excessive_stock():
    InventoryValue = Inventory()
    InventoryValue.AddItem("MOU-001", "无线鼠标", quantity=2, reorder_level=3, unit_price=129)

    with pytest.raises(KeyError):
        InventoryValue.RemoveItem("UNKNOWN", 1)

    with pytest.raises(InsufficientStockError):
        InventoryValue.RemoveItem("MOU-001", 3)


def test_low_stock_and_report_are_consistent():
    InventoryValue = GenerateSampleInventory()
    LowStock = InventoryValue.LowStockItems()
    Report = InventoryReportRows(InventoryValue)

    assert LowStock
    assert len(Report) == len(InventoryValue.ListItems())
    assert all(isinstance(Row["库存金额"], int) for Row in Report)
