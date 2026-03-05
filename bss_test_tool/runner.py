from __future__ import annotations

import argparse
import json
from dataclasses import asdict

from .config import load_config
from .functional import run_functional_case
from .http_client import HttpClient
from .load import run_load_test


def _print_functional(results: list[dict]) -> None:
    print("\n=== 功能测试结果 ===")
    for result in results:
        status = "PASS" if result["success"] else "FAIL"
        print(
            f"[{status}] {result['name']} code={result['status_code']} "
            f"latency={result['elapsed_ms']:.2f}ms detail={result['detail']}"
        )


def _print_load(results: list[dict]) -> None:
    print("\n=== 压测结果 ===")
    for result in results:
        print(
            f"[{result['case_name']}] total={result['total_requests']} success={result['succeeded']} "
            f"failed={result['failed']} avg={result['avg_latency_ms']:.2f}ms "
            f"p95={result['p95_latency_ms']:.2f}ms max={result['max_latency_ms']:.2f}ms "
            f"tps={result['throughput_rps']:.2f}"
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="BSS 出账业务测试工具")
    parser.add_argument("--config", required=True, help="配置文件路径（JSON）")
    parser.add_argument(
        "--mode",
        choices=["functional", "load", "all"],
        default="all",
        help="执行模式",
    )
    parser.add_argument("--output", help="输出报告文件（JSON）")
    args = parser.parse_args()

    cfg = load_config(args.config)
    client = HttpClient(cfg.base_url)
    cases = {item.name: item for item in cfg.cases}

    report: dict[str, list[dict]] = {"functional": [], "load": []}

    if args.mode in {"functional", "all"}:
        for case in cfg.cases:
            result = run_functional_case(client, case)
            report["functional"].append(asdict(result))
        _print_functional(report["functional"])

    if args.mode in {"load", "all"}:
        for profile in cfg.load_profiles:
            case = cases.get(profile.case_name)
            if case is None:
                report["load"].append(
                    {
                        "case_name": profile.case_name,
                        "error": "未找到对应case",
                    }
                )
                continue

            summary = run_load_test(client, case, profile)
            payload = asdict(summary)
            payload["case_name"] = profile.case_name
            report["load"].append(payload)
        _print_load([item for item in report["load"] if "error" not in item])

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        print(f"\n报告已输出: {args.output}")


if __name__ == "__main__":
    main()
