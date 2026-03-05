from __future__ import annotations

import threading
import time
from concurrent.futures import ThreadPoolExecutor

from .config import ApiCase, LoadProfile
from .http_client import HttpClient
from .models import LoadSummary


def run_load_test(client: HttpClient, case: ApiCase, profile: LoadProfile) -> LoadSummary:
    latencies: list[float] = []
    success = 0
    failed = 0
    lock = threading.Lock()
    stop_at = time.time() + profile.duration_seconds

    def worker(user_index: int) -> None:
        nonlocal success, failed
        if profile.ramp_up_seconds > 0:
            time.sleep((profile.ramp_up_seconds / max(profile.users, 1)) * user_index)

        while time.time() < stop_at:
            begin = time.perf_counter()
            try:
                response = client.request(
                    method=case.method,
                    path=case.path,
                    headers=case.headers,
                    params=case.params,
                    json_body=case.json_body,
                    timeout_seconds=case.timeout_seconds,
                )
                is_ok = response.status_code == case.expect.status_code
            except Exception:
                is_ok = False

            latency_ms = (time.perf_counter() - begin) * 1000
            with lock:
                latencies.append(latency_ms)
                if is_ok:
                    success += 1
                else:
                    failed += 1

    with ThreadPoolExecutor(max_workers=profile.users) as pool:
        for idx in range(profile.users):
            pool.submit(worker, idx)

    total = len(latencies)
    if total == 0:
        return LoadSummary(0, 0, 0, 0.0, 0.0, 0.0, 0.0)

    ordered = sorted(latencies)
    p95_index = max(int(total * 0.95) - 1, 0)
    duration = max(profile.duration_seconds, 1)
    return LoadSummary(
        total_requests=total,
        succeeded=success,
        failed=failed,
        avg_latency_ms=sum(latencies) / total,
        p95_latency_ms=ordered[p95_index],
        max_latency_ms=ordered[-1],
        throughput_rps=total / duration,
    )
