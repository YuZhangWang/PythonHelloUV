# @author: YuZhangWang
# @date: 2026-11-10 04:34:29
# @link: https://yuzhang.wang/

from pathlib import Path

from HelloUv.SalesVisualization import (
    BuildSalesData,
    SaveCharts,
    SummarizeSales,
)


def test_build_sales_data_has_expected_columns_and_totals():
    Sales = BuildSalesData()

    assert len(Sales) == 12
    assert {"月份", "线上", "门店", "企业", "总计"}.issubset(Sales.columns)
    assert (Sales["总计"] == Sales[["线上", "门店", "企业"]].sum(axis=1)).all()


def test_summarize_sales_reports_best_month_and_channel():
    Summary = SummarizeSales(BuildSalesData())

    assert Summary["best_month"]
    assert Summary["best_channel"] in {"线上", "门店", "企业"}
    assert Summary["annual_total"] > 0


def test_save_charts_creates_two_png_files(tmp_path: Path):
    ChartPaths = SaveCharts(BuildSalesData(), tmp_path)

    assert len(ChartPaths) == 2
    for PathValue in ChartPaths:
        assert PathValue.exists()
        assert PathValue.suffix == ".png"
        assert PathValue.stat().st_size > 1000
