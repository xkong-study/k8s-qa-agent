# 部署 · 评估 · 演示

真实执行记录（2026-08-07，macOS 14.6 / Python 3.13.4）。下面所有数字都是跑出来的，不是估的。

---

## 一、部署（4 步，约 5 秒）

```bash
cd ~/k8s-qa-agent

# 1. 建虚拟环境
python3 -m venv .venv_demo                    # 1.17s

# 2. 唯一的依赖
.venv_demo/bin/pip install anthropic          # 2.70s  → anthropic 0.120.2, 39 MB

# 3. 构建索引（纯离线，不需要 API Key）
.venv_demo/bin/python -c "
import sys, glob; sys.path.insert(0,'src')
from vector_store import SimpleVectorStore
SimpleVectorStore('data/faiss_index').add_documents(sorted(glob.glob('data/docs/*.md')), reset=True)"
#   72 篇 / 504 KB → 索引 0.17s，2.95 MB，词表 17,840

# 4. 生成层需要 Key（只有这一步需要联网）
export ANTHROPIC_API_KEY="sk-ant-..."
```

**关键点**：检索层完全离线、无外部服务、无 API Key。索引就是一个 JSON 文件，
`rm data/faiss_index/index.json` 再跑第 3 步即可重建。整个系统没有数据库、没有容器、
没有向量服务，一台笔记本 5 秒起来 —— 这是它在"小规模内部知识库"场景下的核心优势。

---

## 二、评估

`eval_retrieval.py`：30 条按 72 篇文档人工标注的运维问题（问题 → 期望命中文档），
测 Recall@1/3/5、MRR@5、延迟分布；另有 5 条域外问题测拒答能力。

```bash
.venv_demo/bin/python eval_retrieval.py
```

### 评估过程中发现并修复了一个真实缺陷

首轮跑完，**6 条纯中文问题返回了空结果**（score = 0），而所有含英文词的问题
（dockershim / CNI / etcd / KMS）都正常。定位到 `src/vector_store.py:81`：

```python
if text[i].isalnum():        # ← 中文在 Python 里 isalnum() 也是 True
    ...                       #   整段中文被合并成一个 token
elif ord(text[i]) > 0x4e00:  # ← 这个中文分支是死代码，永远进不来
```

`'怎么加固集群的安全'` 被切成 **1 个 token**，词表里当然没有 → 检索直接返回空。
一个"中文知识库"实际上只在靠英文关键词工作。

修复：把 CJK 判断提到 `isalnum()` 之前，并加中文 bigram（相邻两字成词）。

### 修复前后（同一套 30 条标注题）

| 指标 | 修复前 | 修复后 | |
|---|---:|---:|---|
| Recall@1 | 46.7% | **66.7%** | +20.0pp |
| Recall@3 | 73.3% | **86.7%** | +13.4pp |
| Recall@5 | 80.0% | **96.7%** | +16.7pp |
| MRR@5 | 0.589 | **0.768** | +0.179 |
| 检索 p50 | 2.7 ms | 11.9 ms | 词表 9.8k→17.8k |
| 索引大小 | 1.55 MB | 2.95 MB | |
| 索引构建 | 0.08 s | 0.17 s | |

延迟涨到 p50 11.9ms / p95 13.2ms 是词表翻倍的代价，对这个场景完全可接受
（生成层本身要 1–5 秒）。

### 仍然存在的问题（不掩盖）

1. **30 条里还错 1 条**：`怎么用 NetworkPolicy 限制 Pod 之间的访问？`
   → 期望 `declare-network-policy.md`，实际返回 `cpu-default-namespace.md`。
   TF-IDF 无语义，"限制"一词把 CPU/内存限额类文档拉了上来。上密集向量（embedding）能解。

2. **不会拒答**。域外问题（"都柏林今天天气怎么样？"）依然会返回一个 top1 文档：

   | | top1 均值 |
   |---|---:|
   | 域内 30 条 | 0.2723 |
   | 域外 5 条 | 0.0795 |
   | 分离度 | 3.4x |

   `vector_store.py` 里只有 `if score > 0` 这一个过滤条件。**建议加阈值 `score < 0.14 → 拒答**，
   否则模型会拿着不相关文档硬编答案 —— 这是知识库 RAG 最典型的线上事故。
   （修复前分离度是 8.0x，中文分词修好后域内域外都能匹配上，分离度反而降了，所以阈值更有必要。）

3. **评估只覆盖检索层**。生成层（答案忠实度、有没有编造）还没有评估集，
   下一步应该做 LLM-as-judge 的 faithfulness 打分。

---

## 三、工具演示

### ⚠️ `demo_all_scenarios.sh` 不是真跑

这个脚本打印的是 `demo_terraform_error.py` 里 `DEMO_ANSWERS` 的**硬编码文本**，
不走检索、不调 Claude。可以当"输出效果预览"，**不能**当作 Agent 在工作的演示。

### ✅ `demo_live.py` 是真跑

```bash
.venv_demo/bin/python demo_live.py                 # 3 个内置故障场景
.venv_demo/bin/python demo_live.py "你的问题"       # 单个问题
ANTHROPIC_API_KEY=sk-... .venv_demo/bin/python demo_live.py   # 打开生成层
```

每一步都真实：真检索 → 真拼 prompt → 有 Key 就真调 Claude；没 Key 时打印出
将要送给 Claude 的 context 预览，让整条链路可见。

实跑结果（3 个场景全部 top-1 命中）：

| 场景 | top1 文档 | 分数 | 检索耗时 | prompt |
|---|---|---:|---:|---:|
| 证书过期 | `kubeadm-certs.md` | 0.2640 | 12.9 ms | ~877 tok |
| dockershim 迁移 | `migrating-from-dockershim.md` | 0.2983 | 12.6 ms | ~901 tok |
| 安全驱逐节点 | `safely-drain-node.md` | 0.1937 | 12.8 ms | ~864 tok |

### 性能与成本

| 环节 | 耗时 | 成本 |
|---|---|---|
| 部署（venv + pip） | 3.9 s | 0 |
| 索引构建（72 篇） | 0.17 s | 0 |
| 检索（p50 / p95） | 11.9 / 13.2 ms | 0 |
| 生成（Claude 3.5 Sonnet，~900 in / ~600 out） | 1–5 s | ~$0.012 / 次 |

---

## 四、下一步优先级

1. **加相似度阈值拒答**（几行代码，直接消除最大线上风险）
2. **给生成层做 faithfulness 评估集**（现在只知道"找得准"，不知道"答得对"）
3. **TF-IDF → embedding**（解决 case 13 这类语义检索失败；代价是引入 API 或本地模型）
4. 文档切块（现在整篇 md 当一个 doc，只取前 500 字进 context，长文档信息被截断）

---

## 复现

```bash
cd ~/k8s-qa-agent
python3 -m venv .venv_demo && .venv_demo/bin/pip install anthropic
rm -f data/faiss_index/index.json
.venv_demo/bin/python -c "
import sys, glob; sys.path.insert(0,'src')
from vector_store import SimpleVectorStore
SimpleVectorStore('data/faiss_index').add_documents(sorted(glob.glob('data/docs/*.md')), reset=True)"
.venv_demo/bin/python eval_retrieval.py
.venv_demo/bin/python demo_live.py
```
