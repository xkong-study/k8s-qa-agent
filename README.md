# K8s 运维知识库问答 Agent

一个基于 DeepSeek AI 的 Kubernetes 运维知识库问答系统，支持快速故障排查和知识查询。

## 📋 特性

- **77 篇官方 K8s 文档 + Prometheus 运维文档** - 涵盖集群管理、kubeadm、Dockershim 迁移、网络策略、Prometheus 监控
- **本地向量检索** - 基于 TF-IDF 的无需 API key 的本地索引
- **DeepSeek AI 精准回答** - 基于检索文档的准确、结构化回答
- **交互式 CLI** - 实时问答，支持单句查询或对话模式
- **离线可用** - 索引本地存储，网络故障时仍可查询
- **Prometheus 监控** - 内置 /metrics 端点，暴露查询耗时、token 消耗、成本、拒答率等指标

## 🚀 快速开始

### 1. 安装依赖

```bash
cd /Users/kongxiangrui/k8s-qa-agent
pip install openai
```

### 2. 设置 API Key

```bash
export DEEPSEEK_API_KEY="your-api-key-here"
```

### 3. 初始化索引

```bash
cd src
python k8s_agent.py --init
```

### 4. 开始提问

**交互模式**（进入聊天界面）：
```bash
cd src
python k8s_agent.py
```

**单个查询**：
```bash
cd src
python k8s_agent.py "如何安全地清空 Kubernetes 节点"
```

## 📖 使用示例

### 故障排查问题
```
❓ 问题: Pod 一直处于 CrashLoopBackOff 状态，如何排查？

✅ 回答: 
1. 检查 Pod 日志：kubectl logs <pod-name>
2. 描述 Pod：kubectl describe pod <pod-name>
3. 查看事件：kubectl get events
...（详细步骤）
```

### 概念解释问题
```
❓ 问题: Kubernetes 的 PodDisruptionBudget 是什么？

✅ 回答:
PodDisruptionBudget (PDB) 是一个 Kubernetes API 资源，用于...
...（完整解释 + 示例）
```

### 配置管理问题
```
❓ 问题: 如何为命名空间配置资源限制？

✅ 回答:
1. 创建 ResourceQuota：
   ...
2. 设置默认限制：
   ...
```

## 🏗️ 项目结构

```
k8s-qa-agent/
├── README.md                 # 项目说明（本文件）
├── pyproject.toml           # Python 依赖配置
├── data/
│   ├── docs/               # K8s 文档（72 篇）
│   │   ├── kubeadm.md
│   │   ├── safely-drain-node.md
│   │   ├── certificates.md
│   │   └── ...
│   └── faiss_index/        # 向量索引存储
│       └── index.json
├── src/
│   ├── k8s_agent.py        # Agent 主程序
│   ├── vector_store.py     # 本地向量存储模块
│   └── metrics.py          # Prometheus 指标（/metrics 端点）
├── deploy/                 # Prometheus 监控栈 K8s 部署清单
│   ├── prometheus.yml      # 抓取配置（node-exporter / kube-state-metrics / agent）
│   ├── prometheus.yaml     # Prometheus Deployment + Service + ConfigMap
│   ├── node-exporter.yaml  # 节点指标采集 DaemonSet
│   └── kube-state-metrics.yaml  # K8s 对象状态指标
└── tests/                   # 测试脚本
```

## 🔧 工作原理

```
用户输入问题
    ↓
向量检索（TF-IDF）
    ↓
返回 Top-3 相关文档
    ↓
构建 Prompt（系统提示 + 检索文档 + 用户问题）
    ↓
调用 DeepSeek API
    ↓
返回结构化答案 + 文档源引用
```

## 📊 文档覆盖范围

已索引 77 篇文档，覆盖以下主题：

- **集群管理**
  - kubeadm 集群初始化和管理
  - 节点管理（添加、升级、清空）
  - 集群升级策略

- **故障排查**
  - Dockershim 迁移
  - CNI 插件错误排查
  - DNS 问题调试

- **监控（Prometheus）**
  - 安装与部署（node-exporter / kube-state-metrics）
  - 告警规则与 Alertmanager
  - 采集配置与 relabel
  - 存储与数据保留
  - PromQL 常用查询

- **资源管理**
  - 内存、CPU 配额和限制
  - Pod 驱逐和调度保证
  - 存储管理

- **安全**
  - 证书管理
  - 数据加密
  - API 访问控制

- **网络**
  - 网络策略驱动（Antrea, Calico, Cilium, Weave 等）
  - DNS 配置（CoreDNS, NodeLocal DNSCache）
  - sysctl 参数配置

## 🔄 扩展功能

### 添加本地故障文档

将你的本地 K8s 故障文档放在 `data/docs/` 目录：

```bash
cp ~/my-k8s-docs/*.md /Users/kongxiangrui/k8s-qa-agent/data/docs/
python src/k8s_agent.py --rebuild-index
```

### 自定义系统提示

编辑 `src/k8s_agent.py` 中的 `system_prompt` 变量，调整 Agent 的行为风格。

### 集成到其他工具

```python
from k8s_agent import K8sQAAgent

agent = K8sQAAgent()
agent.initialize_index("./data/docs")
result = agent.query("如何升级 Kubernetes 集群？")
print(result['answer'])
```

## ⚙️ 配置

### 环境变量

- `DEEPSEEK_API_KEY` - DeepSeek API 密钥（必需）
- `K8S_DOCS_DIR` - 文档目录（可选，默认 `./data/docs`）
- `K8S_AGENT_METRICS_PORT` - 设置后启动 Prometheus `/metrics` HTTP 服务（如 `8000`）

### 模型配置

编辑 `src/k8s_agent.py` 中的 `self.model` 行，选择不同的 DeepSeek 模型：
- `deepseek-chat` （推荐，通用对话，价格 $0.27/百万输入 token）
- `deepseek-reasoner` （更强推理能力，适合复杂故障分析）

## 📈 性能指标

- **索引大小**: 640 KB
- **检索速度**: < 100ms
- **API 响应时间**: 1-5 秒（取决于网络）
- **成本**: 约 $0.001-0.005 / 查询（DeepSeek chat，约为 Claude 的 1/10）

## 📊 Prometheus 监控

### 启动 /metrics

```bash
export K8S_AGENT_METRICS_PORT=8000
cd src
python k8s_agent.py
# 另一个终端：
curl http://localhost:8000/metrics
```

### 暴露的指标

| 指标 | 类型 | 说明 |
|---|---|---|
| `k8s_agent_queries_total{outcome}` | Counter | 问答总数，outcome=answered/refused/error |
| `k8s_agent_query_duration_seconds` | Histogram | 单次问答总耗时 |
| `k8s_agent_retrieval_duration_seconds` | Histogram | 本地向量检索耗时 |
| `k8s_agent_llm_duration_seconds` | Histogram | Claude API 调用耗时 |
| `k8s_agent_input_tokens_total` | Counter | 累计输入 token |
| `k8s_agent_output_tokens_total` | Counter | 累计输出 token |
| `k8s_agent_cost_usd_total` | Counter | 累计估算成本（美元） |
| `k8s_agent_retrieved_docs` | Histogram | 每次检索返回的文档数 |

### 部署监控栈（K8s 集群）

```bash
kubectl create ns monitoring
kubectl apply -f deploy/
```

deploy/ 包含 Prometheus Server、node-exporter（节点指标）、kube-state-metrics（集群对象状态），`prometheus.yml` 已内置 `k8s-agent` job，给 agent Pod 打上注解即可被抓取：

```yaml
metadata:
  annotations:
    prometheus.io/scrape: "true"
    prometheus.io/port: "8000"
```

### 常用查询示例

```promql
# 拒答率（知识库未命中比例）
sum by (outcome) (rate(k8s_agent_queries_total[5m]))

# 查询 P99 耗时
histogram_quantile(0.99, rate(k8s_agent_query_duration_seconds_bucket[5m]))

# 单次查询平均成本（美元）
rate(k8s_agent_cost_usd_total[5m]) / rate(k8s_agent_queries_total[5m])
```

## 🧪 测试

```bash
cd src
python -m unittest discover -s ../tests -v
```

## 📝 使用场景

1. **生产环保故障排查** - 快速定位问题和解决方案
2. **新手培训** - 帮助新同学学习 K8s 最佳实践
3. **知识沉淀** - 将团队 K8s 经验转化为可查询的知识库
4. **离线文档** - 无网络时的本地知识库查询

## 🔐 安全注意

- 索引中不包含敏感信息（密码、密钥等）
- Claude API 调用使用 HTTPS 加密
- 建议在生产环境使用 VPN/代理
- 可在 `src/k8s_agent.py` 的 `DEEPSEEK_BASE_URL` 换成兼容 OpenAI 协议的代理地址

## 📞 反馈和改进

如有问题或建议，请：
1. 查看日志输出（verbose 模式：`--verbose`）
2. 检查 API key 是否正确
3. 确认文档目录路径是否正确

## 📄 许可

MIT License - 自由使用和修改
