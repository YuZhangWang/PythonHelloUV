# @author: YuZhangWang

# @date: 2026-11-10 04:35:10

# @link: https://yuzhang.wang/


from __future__ import annotations


import json

import threading

import time

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from typing import Any


import requests


def BuildDemoPayload() -> list[dict[str, Any]]:
    """Return deterministic data served by the demo API."""

    return [
        {
            "id": 1,
            "name": "alice",
            "department": "Engineering",
            "active": True,
        },
        {
            "id": 2,
            "name": "bob",
            "department": "Data Science",
            "active": True,
        },
        {
            "id": 3,
            "name": "carol",
            "department": "Operations",
            "active": False,
        },
        {
            "id": 4,
            "name": "david",
            "department": "Engineering",
            "active": True,
        },
    ]


def NormalizeUserRecord(Record: dict[str, Any]) -> dict[str, Any]:
    """Normalize case-sensitive fields while preserving the numeric ID."""

    Active = bool(Record.get("active"))

    return {
        "id": int(Record["id"]),
        "name": str(Record.get("name", "")).upper(),
        "department": str(Record.get("department", "")).upper(),
        "active": Active,
        "status": "ACTIVE" if Active else "INACTIVE",
    }


class DemoHandler(BaseHTTPRequestHandler):
    users: list[dict[str, Any]] = []

    def do_GET(self) -> None:  # noqa: N802 - required by BaseHTTPRequestHandler
        if self.path == "/health":
            self.SendJson({"status": "ok"})

            return

        if self.path == "/api/users":
            self.SendJson({"count": len(self.users), "users": self.users})

            return

        self.send_error(404, "Endpoint not found")

    def SendJson(self, Payload: dict[str, Any]) -> None:
        Body = json.dumps(Payload, ensure_ascii=False).encode("utf-8")

        self.send_response(200)

        self.send_header("Content-Type", "application/json; charset=utf-8")

        self.send_header("Content-Length", str(len(Body)))

        self.end_headers()

        self.wfile.write(Body)

    def log_message(self, Fmt: str, *args: object) -> None:
        # Keep script output clean and deterministic.

        return


def CreateDemoServer(Host: str = "127.0.0.1", Port: int = 0) -> ThreadingHTTPServer:
    Handler = type("ConfiguredDemoHandler", (DemoHandler,), {"users": BuildDemoPayload()})

    return ThreadingHTTPServer((Host, Port), Handler)


def FetchDemoPayload() -> dict[str, Any]:
    """Start a temporary local API, request it, and return normalized data."""

    Server = CreateDemoServer()

    Thread = threading.Thread(target=Server.serve_forever, daemon=True)

    Started = time.perf_counter()

    Thread.start()

    try:
        Host, Port = Server.server_address

        Response = requests.get(
            f"http://{Host}:{Port}/api/users",
            timeout=5,
        )

        Response.raise_for_status()

        RawUsers = Response.json()["users"]

        ElapsedMs = round((time.perf_counter() - Started) * 1000, 2)

        return {
            "status_code": Response.status_code,
            "elapsed_ms": ElapsedMs,
            "users": [NormalizeUserRecord(User) for User in RawUsers],
        }

    finally:
        Server.shutdown()

        Server.server_close()

        Thread.join(timeout=2)
