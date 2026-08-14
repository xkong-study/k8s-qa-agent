#!/usr/bin/env python3
"""运维知识库 Agent 使用示例"""

import sys
import os

# 添加 src 到 Python 路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from k8s_agent import K8sQAAgent
from pathlib import Path


def run_examples():
    """运行示例查询"""

    # 初始化 Agent
    agent = K8sQAAgent()

    # 初始化文档索引
    doc_dir = "./data/docs"
    if not Path(doc_dir).exists():
        print(f"❌ 文档目录不存在: {doc_dir}")
        return

    print("📖 初始化文档索引...")
    agent.initialize_index(doc_dir)

    # 示例问题
    examples = [
        "如何安全地清空一个 Kubernetes 节点？",
        "Pod 处于 CrashLoopBackOff 状态，如何排查？",
        "如何为命名空间配置资源限制？",
        "kubeadm 升级 Kubernetes 集群的步骤是什么？",
        "Dockershim 迁移到 containerd 的主要步骤有哪些？",
        "如何配置网络策略（NetworkPolicy）？",
        "Kubernetes 中的 PodDisruptionBudget 是什么？",
        "如何调试 Kubernetes DNS 问题？",
    ]

    print("\n" + "=" * 70)
    print("🚀 K8s 运维知识库问答 Agent - 示例查询")
    print("=" * 70)

    for i, question in enumerate(examples, 1):
        print(f"\n{'='*70}")
        print(f"示例 {i}/{len(examples)}")
        print(f"{'='*70}")
        print(f"\n❓ 问题: {question}\n")

        result = agent.query(question)
        print(f"✅ 回答:\n{result['answer']}\n")
        print(f"📊 统计: {result['usage']['input_tokens']} 输入 tokens "
              f"→ {result['usage']['output_tokens']} 输出 tokens")

        # 暂停以便观察输出
        print("\n按 Enter 继续下一个示例... (或 Ctrl+C 退出)")
        try:
            input()
        except KeyboardInterrupt:
            print("\n👋 已中止")
            break


if __name__ == "__main__":
    run_examples()
