from __future__ import annotations

from typing import Any

from .config import ApiCase
from .http_client import HttpClient
from .models import TestResult, Timer


def _check_body_contains(actual: dict[str, Any], expected: dict[str, Any]) -> tuple[bool, str]:
    for key, value in expected.items():
        if actual.get(key) != value:
            return False, f"字段校验失败: {key} 期望={value} 实际={actual.get(key)}"
    return True, ""


def run_functional_case(client: HttpClient, case: ApiCase) -> TestResult:
    try:
        with Timer() as timer:
            response = client.request(
                method=case.method,
                path=case.path,
                headers=case.headers,
                params=case.params,
                json_body=case.json_body,
                timeout_seconds=case.timeout_seconds,
            )
    except Exception as exc:  # 网络异常等
        return TestResult(
            name=case.name,
            success=False,
            status_code=None,
            elapsed_ms=0,
            detail=f"请求失败: {exc}",
        )

    if response.status_code != case.expect.status_code:
        return TestResult(
            name=case.name,
            success=False,
            status_code=response.status_code,
            elapsed_ms=timer.elapsed_ms,
            detail=(
                f"状态码不匹配，期望={case.expect.status_code} 实际={response.status_code}"
            ),
        )

    ok, message = _check_body_contains(response.json_body, case.expect.body_contains)
    if not ok:
        return TestResult(
            name=case.name,
            success=False,
            status_code=response.status_code,
            elapsed_ms=timer.elapsed_ms,
            detail=message,
        )

    return TestResult(
        name=case.name,
        success=True,
        status_code=response.status_code,
        elapsed_ms=timer.elapsed_ms,
        detail="通过",
    )
