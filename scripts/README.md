# 复现说明

本目录包含公开、脱敏版本的压测脚本，不包含任何代理节点地址、凭据或密钥。

- `curl_parallel_bench.py`：通用多流下载压测脚本（参数：url、host、ip、streams、duration、可选的被测进程 PID），从独立 network namespace 发起并发 HTTPS 下载，采集吞吐与 CPU/RSS。
- `bench_2000_telemetry.py`：正式测试使用的 100ms 遥测版本，额外记录 WAN 接口接收字节与周期 CPU/RSS 时间序列，输出 JSON 的 `history` 字段。

正式测试步骤：

1. 在路由平台建立独立的临时 LAN 测试源（veth + network namespace，使用临时内网地址），通过 LAN 桥接口接入透明代理数据面；
2. 暂停监控 watchdog，分别加载两套被测内核的临时配置，保证使用同一测试目标、同一并发数、同一时长与同一规则口径；
3. 执行 8 并发 10 秒下载并采集遥测数据，校验 HTTP 200 与 WAN 接收字节；
4. 测试结束停止临时进程，恢复生产内核与 watchdog，删除全部临时配置、netns 与 veth。

> 报告中的测试数据仅来自公开镜像源与脱敏后的指标采样；不包含节点信息、认证凭据或内部网络配置。
