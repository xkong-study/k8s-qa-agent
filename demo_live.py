#!/usr/bin/env python3
"""端到端实跑演示 - 检索层不需要 API Key，生成层有 Key 才跑

和 demo_all_scenarios.sh 的区别：那个脚本打印的是写死的答案（DEMO_ANSWERS），
这个脚本每一步都是真的 —— 真检索、真拼 prompt、有 Key 就真调 Claude。

用法:
    python3 demo_live.py                      # 跑内置的 3 个故障场景
    python3 demo_live.py "你的问题"            # 跑单个问题
    ANTHROPIC_API_KEY=sk-... python3 demo_live.py   # 打开生成层
"""

import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))
from vector_store import SimpleVectorStore

SCENARIOS = [
    ("证书过期", "Terraform 报错 x509: certificate has expired，kubeadm 集群证书过期了怎么续期？"),
    ("运行时迁移", "dockershim 被移除后，节点怎么迁移到 containerd 运行时？"),
    ("节点维护", "要给节点做维护，如何安全地驱逐上面的 Pod？"),
]

SYSTEM_PROMPT = """你是一个 Kubernetes 运维知识库专家。
只使用文档中的信息回答，不编造内容；文档中没有就明说。"""


def run(vs, question, label=None, client=None):
    print("=" * 78)
    print(f"❓ {label + ': ' if label else ''}{question}")
    print("=" * 78)

    t0 = time.perf_counter()
    results = vs.search(question, k=3)
    ms = (time.perf_counter() - t0) * 1000

    print(f"\n🔍 检索层  ({ms:.1f} ms, 语料 {vs.doc_count} 篇)")
    if not results:
        print("   ⚠️  无命中 —— 应当拒答，而不是让模型硬编")
        return
    for i, r in enumerate(results, 1):
        print(f"   {i}. [{r['score']:.4f}] {Path(r['source']).name}")
        print(f"      {r['title']}")

    context = "\n\n".join(
        f"### 文档 {i}: {r['title']}\n来源: {Path(r['source']).name}\n"
        f"相似度: {r['score']:.2%}\n\n{r['content']}"
        for i, r in enumerate(results, 1)
    )
    user_msg = f"请根据以下文档回答问题：\n\n{context}\n\n用户问题: {question}"

    approx_tokens = len(user_msg) // 2  # 中文粗估
    print(f"\n📦 拼装 prompt: {len(user_msg):,} 字符 ≈ {approx_tokens:,} tokens")

    if client is None:
        print("\n🤖 生成层: 跳过（未设置 ANTHROPIC_API_KEY）")
        print("   送给 Claude 的 context 头部预览：")
        for line in context.splitlines()[:6]:
            print(f"   │ {line}")
        print("   │ …")
        return

    t0 = time.perf_counter()
    resp = client.messages.create(
        model="claude-3-5-sonnet-20241022",
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_msg}],
    )
    gen_ms = (time.perf_counter() - t0) * 1000
    print(f"\n🤖 生成层  ({gen_ms/1000:.1f} s, "
          f"{resp.usage.input_tokens}→{resp.usage.output_tokens} tokens)")
    print()
    for line in resp.content[0].text.splitlines():
        print(f"   {line}")


def main():
    vs = SimpleVectorStore("data/faiss_index")
    if vs.doc_count == 0:
        print("❌ 索引为空，先跑 python3 -c 'from src.vector_store import ...' 或 init.sh")
        sys.exit(1)

    client = None
    if os.getenv("ANTHROPIC_API_KEY"):
        import anthropic
        client = anthropic.Anthropic()
        print("🔑 检测到 ANTHROPIC_API_KEY —— 生成层已开启\n")
    else:
        print("🔑 未设置 ANTHROPIC_API_KEY —— 只跑检索层（离线可复现）\n")

    if len(sys.argv) > 1:
        run(vs, " ".join(sys.argv[1:]), client=client)
    else:
        for label, q in SCENARIOS:
            run(vs, q, label=label, client=client)
            print()


if __name__ == "__main__":
    main()
