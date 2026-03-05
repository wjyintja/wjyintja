# BSS 出账业务测试工具（Python）

该项目用于 **BSS 系统出账业务** 的：
- 功能测试（接口正确性、关键字段断言）
- 压力测试（并发用户、持续压测、时延与吞吐统计）

## 1. 快速开始

### 1.1 安装
```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

### 1.2 启动本地模拟服务（可选）
```bash
python examples/mock_bss_server.py
```

### 1.3 执行功能测试
```bash
bss-tester --config config/sample_bss_config.json --mode functional
```

### 1.4 执行压测
```bash
bss-tester --config config/sample_bss_config.json --mode load
```

### 1.5 全量执行并输出报告
```bash
bss-tester --config config/sample_bss_config.json --mode all --output report.json
```

## 2. 配置说明
配置文件位于 JSON，核心结构如下：
- `base_url`: BSS 服务地址
- `cases`: 功能测试用例
  - `method/path/headers/params/json_body`: 请求信息
  - `expect.status_code`: 期望状态码
  - `expect.body_contains`: 期望返回 JSON 至少包含的键值
- `load_profiles`: 压测配置
  - `case_name`: 关联的 case 名称
  - `users`: 并发用户数
  - `duration_seconds`: 压测时长
  - `ramp_up_seconds`: 递增压测时间

参考示例：`config/sample_bss_config.json`

## 3. 输出指标
压测输出包括：
- `total_requests`: 总请求数
- `succeeded/failed`: 成功/失败请求数
- `avg_latency_ms`: 平均响应时延
- `p95_latency_ms`: P95 时延
- `max_latency_ms`: 最大时延
- `throughput_rps`: 每秒吞吐（RPS）

## 4. 项目结构
```text
bss_test_tool/
  config.py        # 配置解析
  http_client.py   # HTTP 调用封装
  functional.py    # 功能测试执行
  load.py          # 压测执行
  runner.py        # CLI 入口
config/
  sample_bss_config.json
examples/
  mock_bss_server.py
tests/
  test_core.py
```
