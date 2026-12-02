# @author: YuZhangWang

# @date: 2026-11-10 04:35:10

# @link: https://yuzhang.wang/


from __future__ import annotations


from dataclasses import dataclass

from typing import Iterable


class InsufficientStockError(ValueError):
    """Raised when an outbound operation exceeds available stock."""


@dataclass
class InventoryItem:
    sku: str

    name: str

    quantity: int

    reorder_level: int

    unit_price: int

    @property
    def StockValue(self) -> int:
        return self.quantity * self.unit_price

    @property
    def IsLowStock(self) -> bool:
        return self.quantity <= self.reorder_level

    def AsDictionary(self) -> dict[str, int | str | bool]:
        return {
            "SKU": self.sku,
            "名称": self.name,
            "库存": self.quantity,
            "补货线": self.reorder_level,
            "单价": self.unit_price,
            "库存金额": self.StockValue,
            "低库存": self.IsLowStock,
        }

    def AsModelDictionary(self) -> dict[str, int | str | bool]:
        return {
            "sku": self.sku,
            "name": self.name,
            "quantity": self.quantity,
            "reorder_level": self.reorder_level,
            "unit_price": self.unit_price,
            "stock_value": self.StockValue,
            "is_low_stock": self.IsLowStock,
        }


class Inventory:
    def __init__(self, Items: Iterable[InventoryItem] | None = None) -> None:
        self._items: dict[str, InventoryItem] = {}

        for Item in Items or []:
            self.AddItem(
                Item.sku,
                Item.name,
                Item.quantity,
                Item.reorder_level,
                Item.unit_price,
            )

    def AddItem(
        self,
        sku: str,
        name: str,
        quantity: int,
        reorder_level: int,
        unit_price: int,
    ) -> InventoryItem:
        if quantity < 0:
            raise ValueError("入库数量不能为负数")

        if unit_price < 0 or reorder_level < 0:
            raise ValueError("单价和补货线不能为负数")

        sku = sku.strip().upper()

        if not sku or not name.strip():
            raise ValueError("SKU 和名称不能为空")

        if sku in self._items:
            Existing = self._items[sku]

            Existing.quantity += quantity

            Existing.name = name.strip()

            Existing.reorder_level = reorder_level

            Existing.unit_price = unit_price

            return Existing

        Item = InventoryItem(
            sku=sku,
            name=name.strip(),
            quantity=quantity,
            reorder_level=reorder_level,
            unit_price=unit_price,
        )

        self._items[sku] = Item

        return Item

    def RemoveItem(self, sku: str, quantity: int) -> InventoryItem:
        if quantity <= 0:
            raise ValueError("出库数量必须大于 0")

        Item = self.RequireItem(sku)

        if quantity > Item.quantity:
            raise InsufficientStockError(f"{Item.name} 库存不足：现有 {Item.quantity}，请求 {quantity}")

        Item.quantity -= quantity

        return Item

    def RequireItem(self, sku: str) -> InventoryItem:
        Normalized = sku.strip().upper()

        if Normalized not in self._items:
            raise KeyError(f"找不到 SKU: {sku}")

        return self._items[Normalized]

    def GetItem(self, sku: str) -> dict[str, int | str | bool]:
        return self.RequireItem(sku).AsModelDictionary()

    def ListItems(self) -> list[InventoryItem]:
        return sorted(self._items.values(), key=lambda Item: Item.sku)

    def LowStockItems(self) -> list[InventoryItem]:
        return [Item for Item in self.ListItems() if Item.IsLowStock]

    def TotalUnits(self) -> int:
        return sum(Item.quantity for Item in self._items.values())

    def TotalValue(self) -> int:
        return sum(Item.StockValue for Item in self._items.values())


def GenerateSampleInventory() -> Inventory:
    InventoryValue = Inventory()

    Records = [
        ("KBD-001", "机械键盘", 12, 4, 399),
        ("MOU-001", "无线鼠标", 2, 3, 129),
        ("MON-001", "27英寸显示器", 5, 2, 1599),
        ("USB-001", "USB-C 扩展坞", 1, 5, 499),
        ("CAM-001", "高清摄像头", 7, 3, 329),
        ("MIC-001", "桌面麦克风", 3, 4, 259),
    ]

    for Record in Records:
        InventoryValue.AddItem(*Record)

    return InventoryValue


def InventoryReportRows(InventoryData: Inventory) -> list[dict[str, int | str | bool]]:
    return [Item.AsDictionary() for Item in InventoryData.ListItems()]
