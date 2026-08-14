# Prometheus 安装与部署

## 快速安装

Prometheus 是 Pull 模式的时序监控系统，核心组件：Prometheus Server（抓取+存储+告警评估）、node-exporter（主机指标）、kube-state-metrics（K8s 对象状态指标）、Alertmanager（告警通知）。

### 单机二进制方式

```bash
# 下载解压后直接启动
./prometheus --config.file=prometheus.yml
# 访问 http://localhost:9090
```

默认配置文件在 `/etc/prometheus/prometheus.yml`，数据默认存在 `./data`，可通过 `--storage.tsdb.path` 指定。

### K8s 集群内方式

按顺序应用 deploy/ 下的清单：

```bash
kubectl create ns monitoring
kubectl apply -f deploy/node-exporter.yaml
kubectl apply -f deploy/kube-state-metrics.yaml
kubectl apply -f deploy/prometheus.yaml
```

三个组件的职责：
- **node-exporter**：DaemonSet，每个节点一个，暴露 `/metrics`（9100 端口），采集 CPU/内存/磁盘/网络等主机指标
- **kube-state-metrics**：从 K8s API 读对象状态（Pod/Deployment/Node 等），生成 `kube_*` 指标，不依赖各节点 agent
- **Prometheus Server**：按 `scrape_configs` 抓取上述 target，做告警评估与存储

## 常用启动参数

| 参数 | 作用 |
|---|---|
| `--config.file` | 指定配置文件 |
| `--storage.tsdb.path` | 数据目录 |
| `--storage.tsdb.retention.time` | 数据保留时长，如 15d |
| `--storage.tsdb.retention.size` | 按数据量保留，如 50GB |
| `--web.enable-lifecycle` | 允许 `POST /-/reload` 热加载配置 |

## 验证安装

```bash
# 检查自身指标
curl http://localhost:9090/metrics

# 在 UI 的 Status > Targets 页面确认所有 target 为 UP
# 快速验证一个指标
up{job="node-exporter"}
```

## 常见问题

- **target 显示 DOWN**：检查网络策略、Service 端口、`__address__` 重写是否正确
- **抓不到 node-exporter**：node-exporter 用 hostNetwork 时，需将 `__address__` 从 10250 重写为 9100（见 relabel_configs）
- **指标不出现**：先确认 `/metrics` 端点本身返回内容，再看 Prometheus UI 里该 job 的 target 状态
