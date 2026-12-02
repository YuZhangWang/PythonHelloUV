# @author: YuZhangWang
# @date: 2026-11-10 04:35:10
# @link: https://yuzhang.wang/

from __future__ import annotations

from pathlib import Path

import pandas as pd

SubjectColumns = ["语文", "数学", "英语"]

StudentScores = [
    {"姓名": "林晓", "语文": 88, "数学": 95, "英语": 91},
    {"姓名": "周宁", "语文": 92, "数学": 86, "英语": 94},
    {"姓名": "陈默", "语文": 76, "数学": 91, "英语": 82},
    {"姓名": "赵一", "语文": 84, "数学": 73, "英语": 88},
    {"姓名": "苏禾", "语文": 95, "数学": 89, "英语": 97},
    {"姓名": "顾言", "语文": 69, "数学": 80, "英语": 74},
    {"姓名": "许清", "语文": 81, "数学": 77, "英语": 85},
    {"姓名": "韩舟", "语文": 73, "数学": 68, "英语": 79},
    {"姓名": "叶岚", "语文": 90, "数学": 93, "英语": 87},
    {"姓名": "沈星", "语文": 78, "数学": 84, "英语": 72},
]


def GradeForAverage(Average: float) -> str:
    """Return a simple A-D grade from a 0-100 class average."""
    if Average >= 90:
        return "A"
    if Average >= 80:
        return "B"
    if Average >= 70:
        return "C"
    return "D"


def BuildStudentReport() -> pd.DataFrame:
    """Build a deterministic student report with totals, ranks, and grades."""
    Report = pd.DataFrame(StudentScores).copy()
    Report["总分"] = Report[SubjectColumns].sum(axis=1)
    Report["平均分"] = Report[SubjectColumns].mean(axis=1).round(2)
    Report["排名"] = Report["总分"].rank(method="first", ascending=False).astype(int)
    Report["等级"] = Report["平均分"].map(GradeForAverage)
    Report["是否优秀"] = Report["平均分"].ge(90).map({True: "是", False: "否"})
    return Report.sort_values(["总分", "姓名"], ascending=[False, True]).reset_index(drop=True)


def SummarizeScores(Report: pd.DataFrame) -> dict[str, object]:
    """Calculate class-level statistics from a student report."""
    if Report.empty:
        raise ValueError("成绩表不能为空")

    SubjectAverages = {Subject: round(float(Report[Subject].mean()), 2) for Subject in SubjectColumns}
    TopRow = Report.loc[Report["总分"].idxmax()]
    BottomRow = Report.loc[Report["总分"].idxmin()]
    BestSubject = max(SubjectAverages, key=SubjectAverages.get)
    WeakestSubject = min(SubjectAverages, key=SubjectAverages.get)

    return {
        "student_count": int(len(Report)),
        "class_average": round(float(Report["平均分"].mean()), 2),
        "highest_total": int(Report["总分"].max()),
        "lowest_total": int(Report["总分"].min()),
        "top_student": str(TopRow["姓名"]),
        "needs_attention_student": str(BottomRow["姓名"]),
        "best_subject": BestSubject,
        "weakest_subject": WeakestSubject,
        "subject_averages": SubjectAverages,
        "excellent_count": int((Report["是否优秀"] == "是").sum()),
    }


def SaveScoreReport(Report: pd.DataFrame, OutputDirectory: Path | str) -> Path:
    """Save the report as UTF-8 BOM CSV for direct Excel use."""
    Destination = Path(OutputDirectory)
    Destination.mkdir(parents=True, exist_ok=True)
    OutputPath = Destination / "student_score_report.csv"
    Report.to_csv(OutputPath, index=False, encoding="utf-8-sig")
    return OutputPath
