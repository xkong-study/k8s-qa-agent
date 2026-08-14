# Prometheus 采集配置（scrape）

## 抓取模型

Prometheus 是 Pull 模型：Prometheus 定时访问 target 的 `/metrics` 端点拉取指标。抓取配置的核心是 `scrape_configs`，每个 job 定义一组 target 和抓取参数。

## 基础配置

```yaml
scrape_configs:
  - job_name: node-exporter
    static_configs:
      - targets:
          - 10.0.0.1:9100
          - 10.0.0.2:9100
    scrape_interval: 15s
    scrape_timeout: 10s
    metrics_path: /metrics
    scheme: http
```

- **scrape_interval**：抓取频率，全局默认 15s，可 job 级覆盖
- **scrape_timeout**：单次抓取超时，必须小于 interval
- **metrics_path / scheme**：默认 `/metrics` 和 http，HTTPS 或带 token 的端点用 `scheme: https` + `authorization` 或 `bearer_token_file`

## 动态发现（K8s 场景）

用 `kubernetes_sd_configs` 自动发现 Pod/Service/Node：

```yaml
- job_name: k8s-agent
  kubernetes_sd_configs:
    - role: pod
  relabel_configs:
    - source_labels: [__meta_kubernetes_pod_annotation_prometheus_io_scrape]
      regex: "true"
      action: keep
```

配合 pod 上的注解使用：

```yaml
metadata:
  annotations:
    prometheus.io/scrape: "true"
    prometheus.io/port: "8000"
    prometheus.io/path: "/metrics"
```

## relabel_configs 常用动作

| 动作 | 作用 |
|---|---|
| `keep` | 只保留匹配的 target |
| `drop` | 丢弃匹配的 target |
| `replace` | 改写 target 的 label / `__address__` |

典型场景：node-exporter 用 hostNetwork 时，抓取地址默认是节点 10250（kubelet），需重写为 9100：

```yaml
- source_labels: [__address__]
  regex: (.*):10250
  target_label: __address__
  replacement: ${1}:9100
```

## 抓不到数据的排查顺序

1. **target 状态**：UI > Status > Targets，DOWN 表示抓取失败
2. **端点本身**：`curl` 目标 URL，看是否返回 Prometheus 文本格式
3. **网络**：从 Prometheus Pod 内测试连通性，检查 NetworkPolicy 是否放行
4. **relabel 规则**：在 Targets 页面点开 target 看最终生效的 `__address__` 和 labels
5. **指标命名**：确认指标是否以合理前缀存在，`up{job="xx"}` 为 0 但 target UP 说明端点在但内容为空

## 抓取端点的服务端鉴权

- 简单 Token：`authorization: { credentials: xxx }` 或 `bearer_token_file`
- mTLS：`tls_config: { ca_file, cert_file, key_file }`
- 带 Basic Auth 的端点：`basic_auth: { username, password_file }`

不要在配置文件里明文写密钥，用 `*_file` 引用挂载的 Secret 文件。
