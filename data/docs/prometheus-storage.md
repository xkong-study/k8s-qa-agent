# Prometheus 存储与数据保留

## TSDB 存储结构

Prometheus 使用本地 TSDB（时间序列数据库），数据写入 `--storage.tsdb.path` 指定的目录。每个指标按 `指标名 + 标签集合` 组成一个 series，以 2 小时为一个 block 落盘，定期 compact 合并。

数据分块结构：
```
data/
├── chunks/          # 采样数据
├── wal/             # 预写日志，崩溃恢复用
├── meta.json
└── index            # 指标与标签索引
```

## 数据保留策略

通过启动参数控制，两种方式可叠加：

```bash
--storage.tsdb.retention.time=15d     # 按时间保留 15 天
--storage.tsdb.retention.size=50GB    # 按磁盘占用保留 50GB，两者取更小值
```

设置原则：
- 时间序列数量 × 采集频率 × 保留时长 ≈ 磁盘占用
  - 例：1000 series × 15s 间隔 × 15d ≈ 1000 × 5760 × ~1.5KB ≈ 8.6GB
- 磁盘告警阈值按该公式预留 2 倍余量
- 需要长期存储时用 remote_write 外接远端（Thanos/Mimir/Cortex），本地只留近期热数据

## 常用管理命令

```bash
# 查看当前保留策略和 WAL 状态
promtool tsdb stats data/

# 数据目录损坏时做健康检查
promtool check storage data/

# 手动清理（需停止 Prometheus）
rm -rf data/*
```

## 数据丢失排查

- **重启后部分指标丢失**：WAL 有 2 小时保护期，正常重启不会丢；非正常 kill 可能丢最近几秒
- **查询"有数据但不显示"**：确认查询时间范围是否超出 retention，`min_time`/`max_time` 可查 oldest/newest sample
- **磁盘打满**：检查 series 基数爆炸（如 `kube_pod_labels` 带高基数标签），先用 `promtool tsdb` 找出高基数指标，再限制采集或增加 retention.size
- **remote_write 失败**：队列阻塞告警 `prometheus_remote_storage_shards` / `prometheus_remote_storage_succeeded_samples_total` 拉平排查

## 高基数（High Cardinality）问题

每个唯一标签组合都会创建一个 series，series 数量过大会拖垮查询和存储。典型高基数标签：Pod IP、随机 trace_id、用户 ID。

```bash
# 查看 series 数
promtool tsdb series data/
# 按标签查找高基数来源
prometheus_tsdb_series_count
```

对策：promql 聚合时用 `sum by (需要的标签)`；用 recording rule 预聚合降低采集量；改造 exporter 不暴露高基数标签。
