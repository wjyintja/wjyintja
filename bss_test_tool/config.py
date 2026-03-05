from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass(slots=True)
class Expectation:
    status_code: int
    body_contains: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class ApiCase:
    name: str
    method: str
    path: str
    headers: dict[str, str] = field(default_factory=dict)
    params: dict[str, Any] = field(default_factory=dict)
    json_body: dict[str, Any] = field(default_factory=dict)
    timeout_seconds: float = 10.0
    expect: Expectation = field(default_factory=lambda: Expectation(status_code=200))


@dataclass(slots=True)
class LoadProfile:
    case_name: str
    users: int
    duration_seconds: int
    ramp_up_seconds: int = 0


@dataclass(slots=True)
class BssConfig:
    base_url: str
    cases: list[ApiCase]
    load_profiles: list[LoadProfile]


def _parse_expectation(raw: dict[str, Any]) -> Expectation:
    return Expectation(
        status_code=int(raw.get("status_code", 200)),
        body_contains=dict(raw.get("body_contains", {})),
    )


def _parse_case(raw: dict[str, Any]) -> ApiCase:
    return ApiCase(
        name=raw["name"],
        method=raw.get("method", "POST").upper(),
        path=raw["path"],
        headers=dict(raw.get("headers", {})),
        params=dict(raw.get("params", {})),
        json_body=dict(raw.get("json_body", {})),
        timeout_seconds=float(raw.get("timeout_seconds", 10)),
        expect=_parse_expectation(dict(raw.get("expect", {}))),
    )


def _parse_profile(raw: dict[str, Any]) -> LoadProfile:
    return LoadProfile(
        case_name=raw["case_name"],
        users=int(raw.get("users", 10)),
        duration_seconds=int(raw.get("duration_seconds", 60)),
        ramp_up_seconds=int(raw.get("ramp_up_seconds", 0)),
    )


def load_config(path: str | Path) -> BssConfig:
    config_path = Path(path)
    data = json.loads(config_path.read_text(encoding="utf-8"))
    return BssConfig(
        base_url=data["base_url"].rstrip("/"),
        cases=[_parse_case(item) for item in data.get("cases", [])],
        load_profiles=[_parse_profile(item) for item in data.get("load_profiles", [])],
    )
