from __future__ import annotations

from dataclasses import dataclass
import json
from typing import Any
from urllib import error, parse, request


@dataclass(slots=True)
class HttpResponse:
    status_code: int
    json_body: dict[str, Any]
    text: str


class HttpClient:
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip("/")

    def request(
        self,
        method: str,
        path: str,
        headers: dict[str, str],
        params: dict[str, Any],
        json_body: dict[str, Any],
        timeout_seconds: float,
    ) -> HttpResponse:
        url = f"{self.base_url}/{path.lstrip('/')}"
        if params:
            query = parse.urlencode(params)
            url = f"{url}?{query}"

        body = None
        if method.upper() in {"POST", "PUT", "PATCH", "DELETE"}:
            body = json.dumps(json_body).encode("utf-8") if json_body else b""

        req = request.Request(url=url, data=body, method=method.upper())
        for key, value in headers.items():
            req.add_header(key, value)
        if body is not None and "Content-Type" not in headers:
            req.add_header("Content-Type", "application/json")

        try:
            with request.urlopen(req, timeout=timeout_seconds) as resp:
                text = resp.read().decode("utf-8")
                status = resp.status
        except error.HTTPError as exc:
            text = exc.read().decode("utf-8")
            status = exc.code

        try:
            parsed_json = json.loads(text) if text else {}
        except json.JSONDecodeError:
            parsed_json = {}

        return HttpResponse(status_code=status, json_body=parsed_json, text=text)
