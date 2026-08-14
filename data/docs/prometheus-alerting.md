# Prometheus 告警规则与 Alertmanager

## 告警流程

```
Prometheus 评估告警规则
  → 触发告警（Alert 状态 pending → firing）
  → 推送 Alertmanager
  → 路由到接收器（邮件/钉钉/Webhook 等）
```

规则文件在 Prometheus 配置的 `rule_files` 里声明，告警评估周期由 `evaluation_interval` 控制（默认 15s）。Pending 是"条件满足但未持续够 `for` 时长"，可避免抖动误报。

## 告警规则写法

```yaml
groups:
  - name: node.rules
    rules:
      - alert: NodeDown
        expr: up{job="node-exporter"} == 0
        for: 5m
        labels:
          severity: critical
        annotations:
          summary: "节点 {{ $labels.instance }} 已宕机 5 分钟"
          description: "{{ $labels.instance }} 无法抓取，请检查节点状态"
```

关键字段：
- **expr**：PromQL 表达式，为真即进入 pending
- **for**：持续多久才触发，过滤瞬时抖动
- **labels**：附加标签，常用于 severity，Alertmanager 按此路由
- **annotations**：告警内容，支持 `{{ $labels.xxx }}` 和 `{{ $value }}` 模板变量

## 常用告警示例

### 主机层

```yaml
      - alert: HighCPUUsage
        expr: 100 - (avg by (instance) (rate(node_cpu_seconds_total{mode="idle"}[5m])) * 100) > 85
        for: 10m
        labels: {severity: warning}
        annotations:
          summary: "{{ $labels.instance }} CPU 使用率超过 85%"

      - alert: DiskAlmostFull
        expr: node_filesystem_avail_bytes{fstype!~"tmpfs|overlay"} / node_filesystem_size_bytes{fstype!~"tmpfs|overlay"} * 100 < 10
        for: 5m
        labels: {severity: critical}
        annotations:
          summary: "{{ $labels.instance }} 磁盘 {{ $labels.mountpoint }} 剩余不足 10%"
```

### 应用层（kube-state-metrics）

```yaml
      - alert: PodCrashLooping
        expr: kube_pod_container_status_restarts_total > 5
        for: 10m
        labels: {severity: warning}
        annotations:
          summary: "Pod {{ $labels.pod }} 反复重启"
```

## Alertmanager 配置

```yaml
route:
  group_by: ["alertname"]
  group_wait: 30s
  group_interval: 5m
  repeat_interval: 4h
  receiver: webhook
  routes:
    - matchers:
        - severity = critical
      receiver: webhook
receivers:
  - name: webhook
    webhook_configs:
      - url: http://example.com/hook
```

- **group_by**：相同告警名的合并成一组
- **repeat_interval**：同一告警重复通知的间隔，防止轰炸
- **matchers**：按 label 路由到不同接收器（支持 email/wechat/webhook/dingtalk 等）

## 排查技巧

- 告警未触发：在 UI 的 Alerts 页面看规则状态和当前值，检查 `for` 是否未满足
- 告警轰炸：检查 `repeat_interval`、告警规则是否缺少 `for`、expr 是否有 NaN/空结果
- 告警没发出去：看 Alertmanager UI 的 Status，确认 route 匹配到了 receiver
