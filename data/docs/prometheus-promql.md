# PromQL 常用查询手册

PromQL 是 Prometheus 的查询语言。核心概念：瞬时向量（当前时刻每个 series 的值）、区间向量（一段时间内每个 series 的采样序列）、以及通过聚合与函数处理。

## 基础表达式

```promql
# 指标当前值（瞬时向量）
up
node_cpu_seconds_total

# 按标签过滤，支持 =、!=、=~（正则）、!~
node_cpu_seconds_total{mode="idle"}
node_cpu_seconds_total{instance=~"10.0.0.*"}
```

## 核心函数

| 函数 | 作用 | 示例 |
|---|---|---|
| `rate()` | 计数器每秒增长率（配区间向量） | `rate(http_requests_total[5m])` |
| `irate()` | 瞬时增长率，对突变更敏感 | `irate(node_cpu_seconds_total[5m])` |
| `increase()` | 区间内增量 | `increase(node_network_receive_bytes_total[1h])` |
| `histogram_quantile()` | 从直方图算分位数 | `histogram_quantile(0.99, rate(http_request_duration_seconds_bucket[5m]))` |

## 常用监控查询

### 节点

```promql
# CPU 使用率（%）
100 - avg by (instance) (rate(node_cpu_seconds_total{mode="idle"}[5m])) * 100

# 内存使用率（%）
100 * (1 - node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes)

# 磁盘使用率（%）
100 * (1 - node_filesystem_avail_bytes / node_filesystem_size_bytes)

# 磁盘剩余空间不足
node_filesystem_avail_bytes{fstype!~"tmpfs|overlay"} < 20e9

# 节点负载（1 分钟）
node_load1
```

### Pod / 容器（cadvisor 或 kubelet）

```promql
# Pod CPU 使用率（%）
sum(rate(container_cpu_usage_seconds_total{container!=""}[5m])) by (pod)

# Pod 内存使用（字节）
sum(container_memory_usage_bytes{container!=""}) by (pod)

# Pod 重启次数
kube_pod_container_status_restarts_total

# Pod 状态（Running/Pending 数量）
sum(kube_pod_status_phase{phase="Running"}) by (namespace)
```

### 集群对象（kube-state-metrics）

```promql
# 不可用节点数
sum(kube_node_status_condition{condition="Ready", status!="true"})

# Deployment 期望副本 vs 可用副本
kube_deployment_status_replicas_available

# Pod 处于 Pending 的数量
sum(kube_pod_status_phase{phase="Pending"})
```

### Prometheus 自身

```promql
# 抓取成功率
up

# 目标总数
sum(scrape_samples_scraped)

# 抓取失败数
count(up == 0)
```

## 聚合操作

```promql
# 聚合到 namespace 维度
sum(rate(container_cpu_usage_seconds_total[5m])) by (namespace)

# 全局总量
sum(rate(http_requests_total[5m]))

# 取最大值、分位数
max(node_load1)
quantile(0.9, rate(http_request_duration_seconds_sum[5m]) / rate(http_request_duration_seconds_count[5m]))
```

聚合函数：`sum` / `avg` / `min` / `max` / `count` / `quantile` / `stddev`，通过 `by` / `without` 控制分组维度。

## 常见坑

- **rate 与 counter 重设**：计数器重启会归零，`rate()` 会跳变，属正常现象
- **区间选太短**：`[1m]` 内采样点太少（如抓取间隔 15s 只有 4 个点），算出的 rate 不准确，至少取 5x interval
- **标签不匹配导致空结果**：先 `up` 看该 job 的标签组合是否一致，再聚合
- **用 gauge 当 counter**：像内存这类可增可减的指标用 `rate` 没有意义，直接查值或用 `delta`
