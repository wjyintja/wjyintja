from __future__ import annotations

import unittest

from bss_test_tool.config import ApiCase, Expectation, LoadProfile
from bss_test_tool.functional import run_functional_case
from bss_test_tool.load import run_load_test


class DummyClient:
    def __init__(self, status_code: int = 200, body: dict | None = None):
        self.status_code = status_code
        self.body = body or {"code": "0000"}

    def request(self, **kwargs):
        return type(
            "Resp",
            (),
            {
                "status_code": self.status_code,
                "json_body": self.body,
                "text": "",
            },
        )()


class ToolCoreTests(unittest.TestCase):
    def test_functional_case_success(self):
        case = ApiCase(
            name="create_bill",
            method="POST",
            path="/api/v1/bills/create",
            expect=Expectation(status_code=200, body_contains={"code": "0000"}),
        )
        result = run_functional_case(DummyClient(), case)
        self.assertTrue(result.success)

    def test_functional_case_fail_on_status(self):
        case = ApiCase(
            name="create_bill",
            method="POST",
            path="/api/v1/bills/create",
            expect=Expectation(status_code=200, body_contains={"code": "0000"}),
        )
        result = run_functional_case(DummyClient(status_code=500), case)
        self.assertFalse(result.success)

    def test_load_summary(self):
        case = ApiCase(
            name="create_bill",
            method="POST",
            path="/api/v1/bills/create",
            timeout_seconds=1,
            expect=Expectation(status_code=200),
        )
        profile = LoadProfile(case_name="create_bill", users=2, duration_seconds=1)
        summary = run_load_test(DummyClient(), case, profile)
        self.assertGreater(summary.total_requests, 0)
        self.assertEqual(summary.failed, 0)


if __name__ == "__main__":
    unittest.main()
