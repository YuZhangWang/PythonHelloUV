# @author: YuZhangWang
# @date: 2026-11-10 04:34:29
# @link: https://yuzhang.wang/

from pathlib import Path

import pandas as pd

from HelloUv.ScoreReport import (
    BuildStudentReport,
    SaveScoreReport,
    SummarizeScores,
)


def test_build_student_report_adds_totals_ranks_and_grades():
    Report = BuildStudentReport()

    assert len(Report) >= 8
    assert {
        "姓名",
        "语文",
        "数学",
        "英语",
        "总分",
        "平均分",
        "排名",
        "等级",
    }.issubset(Report.columns)
    assert Report["总分"].is_monotonic_decreasing
    assert Report["排名"].tolist() == list(range(1, len(Report) + 1))
    assert set(Report["等级"]).issubset({"A", "B", "C", "D"})


def test_summarize_scores_returns_expected_shape():
    Summary = SummarizeScores(BuildStudentReport())

    assert Summary["student_count"] >= 8
    assert 60 <= Summary["class_average"] <= 100
    assert set(Summary["subject_averages"]) == {"语文", "数学", "英语"}
    assert Summary["top_student"]


def test_save_score_report_writes_csv(tmp_path: Path):
    Output = SaveScoreReport(BuildStudentReport(), tmp_path)

    assert Output.exists()
    assert Output.stat().st_size > 0
    assert pd.read_csv(Output).shape[0] >= 8
