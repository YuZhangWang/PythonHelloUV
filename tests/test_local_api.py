# @author: YuZhangWang
# @date: 2026-11-10 04:34:29
# @link: https://yuzhang.wang/

from HelloUv.LocalApi import (
    BuildDemoPayload,
    FetchDemoPayload,
    NormalizeUserRecord,
)


def test_build_demo_payload_has_distinct_records():
    Users = BuildDemoPayload()

    assert len(Users) == 4
    assert len({User["id"] for User in Users}) == 4
    assert all({"id", "name", "department", "active"} <= User.keys() for User in Users)


def test_normalize_user_record():
    Normalized = NormalizeUserRecord({"id": 3, "name": "alice", "department": "Engineering", "active": True})

    assert Normalized["name"] == "ALICE"
    assert Normalized["department"] == "ENGINEERING"
    assert Normalized["status"] == "ACTIVE"


def test_fetch_demo_payload_from_local_http_server():
    Result = FetchDemoPayload()

    assert Result["status_code"] == 200
    assert len(Result["users"]) == 4
    assert Result["elapsed_ms"] >= 0
    assert Result["users"][0]["name"]
