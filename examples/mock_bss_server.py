"""本地模拟 BSS 出账接口，便于调试测试工具。"""

from __future__ import annotations

from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from urllib.parse import parse_qs, urlparse


class Handler(BaseHTTPRequestHandler):
    def _write_json(self, payload: dict, status: int = 200) -> None:
        data = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self) -> None:
        if self.path == "/api/v1/bills/create":
            self._write_json({"code": "0000", "message": "success", "bill_id": "B123"})
        else:
            self._write_json({"code": "404", "message": "not found"}, status=404)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/api/v1/bills/query":
            query = parse_qs(parsed.query)
            self._write_json(
                {
                    "code": "0000",
                    "message": "success",
                    "result": {
                        "account_no": query.get("account_no", [""])[0],
                        "billing_cycle": query.get("billing_cycle", [""])[0],
                        "amount": 128.5,
                    },
                }
            )
        else:
            self._write_json({"code": "404", "message": "not found"}, status=404)


def main() -> None:
    server = HTTPServer(("0.0.0.0", 8000), Handler)
    print("Mock BSS server listening on :8000")
    server.serve_forever()


if __name__ == "__main__":
    main()
