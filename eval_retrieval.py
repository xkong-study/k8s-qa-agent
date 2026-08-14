#!/usr/bin/env python3
"""检索质量评估 - 离线跑，不需要 API Key

用 30 条带标注的运维问题评估 TF-IDF 检索层：
  Recall@1 / Recall@3 / Recall@5 / MRR@5 + 延迟分布
再用 5 条域外问题检查"该拒答时会不会硬答"。

用法: python3 eval_retrieval.py
"""

import sys
import time
import statistics
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))
from vector_store import SimpleVectorStore

# (问题, 期望命中的文档名 - 任一命中即算对)
GOLD = [
    ("如何安全地清空一个节点上的 Pod？",              ["safely-drain-node.md"]),
    ("kubeadm 证书过期了怎么续期？",                  ["kubeadm-certs.md", "certificates.md"]),
    ("dockershim 被移除了，怎么迁移到 containerd？",   ["change-runtime-containerd.md", "migrating-from-dockershim.md"]),
    ("怎么判断我的集群是否受 dockershim 移除影响？",   ["check-if-dockershim-removal-affects-you.md"]),
    ("怎么查看当前节点用的是哪个容器运行时？",         ["find-out-runtime-you-use.md"]),
    ("如何给命名空间设置内存和 CPU 配额？",            ["quota-memory-cpu-namespace.md"]),
    ("限制一个命名空间最多能创建多少个 Pod",           ["quota-pod-namespace.md"]),
    ("给容器设置默认的内存请求和限制",                 ["memory-default-namespace.md"]),
    ("设置命名空间里 CPU 的最小值和最大值约束",        ["cpu-constraint-namespace.md"]),
    ("DNS 解析失败怎么排查？",                        ["dns-debugging-resolution.md"]),
    ("CoreDNS 怎么配置自定义的上游 nameserver？",      ["dns-custom-nameservers.md", "coredns.md"]),
    ("CNI 插件报错怎么排查？",                        ["troubleshooting-cni-plugin-related-errors.md"]),
    ("怎么用 NetworkPolicy 限制 Pod 之间的访问？",     ["declare-network-policy.md"]),
    ("Calico 的网络策略怎么安装？",                    ["calico-network-policy.md"]),
    ("怎么把 kubeadm 集群升级到新版本？",              ["kubeadm-upgrade.md", "cluster-upgrade.md"]),
    ("升级 Linux 工作节点的步骤是什么？",              ["upgrading-linux-nodes.md"]),
    ("怎么给集群添加一个新的 Linux 工作节点？",         ["adding-linux-nodes.md"]),
    ("etcd 怎么升级和重新配置？",                      ["configure-upgrade-etcd.md"]),
    ("怎么加密 etcd 里存的 Secret 数据？",             ["encrypt-data.md"]),
    ("如何预留系统资源避免节点资源枯竭？",             ["reserve-compute-resources.md"]),
    ("怎么修改默认的 StorageClass？",                  ["change-default-storage-class.md"]),
    ("PV 的回收策略怎么改？",                          ["change-pv-reclaim-policy.md"]),
    ("怎么加固集群的安全？",                           ["securing-a-cluster.md"]),
    ("cgroup driver 怎么配置成 systemd？",             ["configure-cgroup-driver.md"]),
    ("怎么修改 kubelet 的配置文件？",                  ["kubelet-config-file.md"]),
    ("节点超额分配（overprovisioning）怎么做？",        ["node-overprovisioning.md"]),
    ("怎么验证 Kubernetes 发布产物的签名？",           ["verify-signed-artifacts.md"]),
    ("怎么开启或禁用某个 API？",                       ["enable-disable-api.md"]),
    ("级联删除是怎么工作的？",                         ["use-cascading-deletion.md"]),
    ("怎么用 KMS 提供商加密数据？",                    ["kms-provider.md"]),
]

# 域外问题：知识库里根本没有，期望 top1 相似度低
OUT_OF_DOMAIN = [
    "如何用 Terraform 在 AWS 上部署一个 RDS 实例？",
    "Python 里怎么读取 CSV 文件？",
    "都柏林今天天气怎么样？",
    "React 的 useEffect 怎么用？",
    "怎么申请爱尔兰工签？",
]

K = 5

# 目标值：CI 门禁按这个判，不达标就不让新索引上线
TARGETS = {
    "recall@5":  (0.95,  "≥", "召回率：5 篇里必须有对的"),
    "mrr@5":     (0.75,  "≥", "相关性：对的那篇要排在前面"),
    "separation": (3.0,  "≥", "分离度：域内分数 / 域外分数"),
    "cost":      (0.02,  "≤", "单次查询成本（美元）"),
    # 忠诚度 ≥ 95% 需要 LLM-as-judge，见 eval_faithfulness.py（未接入）
}

# 今天实测的基线（2026-08-07，修中文分词后）。改检索策略后跑，看是涨是跌。
BASELINE = {
    "recall@1": 0.667, "recall@3": 0.867, "recall@5": 0.967,
    "mrr@5": 0.768, "separation": 3.4, "p50_ms": 11.9,
}

# Claude 3.5 Sonnet 报价（美元 / 1M tokens）
PRICE_IN, PRICE_OUT = 3.00, 15.00
EST_OUTPUT_TOKENS = 600  # 一次运维诊断答案的典型长度


def gate(name, actual):
    """拿实测值和目标值比，返回 (是否达标, 展示行)"""
    target, op, desc = TARGETS[name]
    ok = actual >= target if op == "≥" else actual <= target
    fmt = (lambda v: f"${v:.4f}") if name == "cost" else \
          (lambda v: f"{v:.1f}x") if name == "separation" else \
          (lambda v: f"{v:.3f}")
    return ok, (f"   {'✅ PASS' if ok else '❌ FAIL'}  {desc:<28} "
                f"实测 {fmt(actual):>9}  目标 {op} {fmt(target)}")


def delta(name, actual):
    """和今天的基线比，看这次改动是涨是跌"""
    if name not in BASELINE:
        return ""
    d = actual - BASELINE[name]
    if abs(d) < 1e-4:
        return "  (= 基线)"
    return f"  ({'↑' if d > 0 else '↓'}{abs(d):.3f} vs 基线 {BASELINE[name]})"


def main():
    vs = SimpleVectorStore("data/faiss_index")
    if vs.doc_count == 0:
        print("❌ 索引为空，先跑 init.sh / build index")
        sys.exit(1)

    print("=" * 74)
    print(f"检索评估  |  语料 {vs.doc_count} 篇  |  标注问题 {len(GOLD)} 条  |  top-k = {K}")
    print("=" * 74)
    print(f"{'#':<3} {'问题':<32} {'命中位次':<9} {'top1 分数':<10} {'ms':<6}")
    print("-" * 74)

    hits_at = {1: 0, 3: 0, 5: 0}
    rr_total = 0.0
    latencies = []
    misses = []

    for i, (q, expected) in enumerate(GOLD, 1):
        t0 = time.perf_counter()
        results = vs.search(q, k=K)
        latencies.append((time.perf_counter() - t0) * 1000)

        rank = None
        for pos, r in enumerate(results, 1):
            if Path(r["source"]).name in expected:
                rank = pos
                break

        if rank:
            for kk in (1, 3, 5):
                if rank <= kk:
                    hits_at[kk] += 1
            rr_total += 1.0 / rank
        else:
            misses.append((q, expected, [Path(r["source"]).name for r in results]))

        top1 = results[0]["score"] if results else 0.0
        disp = q if len(q) <= 30 else q[:29] + "…"
        pad = 32 - sum(2 if ord(c) > 0x2E80 else 1 for c in disp)
        mark = f"✅ #{rank}" if rank else "❌ miss"
        print(f"{i:<3} {disp}{' ' * max(pad, 1)}{mark:<9} {top1:<10.4f} {latencies[-1]:<6.1f}")

    n = len(GOLD)
    print("-" * 74)
    print(f"\n📊 检索指标")
    print(f"   Recall@1 : {hits_at[1]}/{n} = {hits_at[1]/n:.1%}{delta('recall@1', hits_at[1]/n)}")
    print(f"   Recall@3 : {hits_at[3]}/{n} = {hits_at[3]/n:.1%}{delta('recall@3', hits_at[3]/n)}")
    print(f"   Recall@5 : {hits_at[5]}/{n} = {hits_at[5]/n:.1%}{delta('recall@5', hits_at[5]/n)}")
    print(f"   MRR@5    : {rr_total/n:.3f}{delta('mrr@5', rr_total/n)}")
    print(f"\n⏱  检索延迟 (n={n})")
    print(f"   p50 = {statistics.median(latencies):.1f} ms   "
          f"p95 = {sorted(latencies)[int(len(latencies)*0.95)]:.1f} ms   "
          f"max = {max(latencies):.1f} ms")

    if misses:
        print(f"\n⚠️  未命中 {len(misses)} 条（这是真实的失败样本，不是掩盖）")
        for q, exp, got in misses:
            print(f"   Q: {q}")
            print(f"     期望: {exp}")
            print(f"     实际: {got[:3]}")

    # 域外检测
    print("\n" + "=" * 74)
    print("域外问题检测（知识库中不存在，期望 top1 相似度明显偏低）")
    print("=" * 74)
    ood_scores = []
    for q in OUT_OF_DOMAIN:
        r = vs.search(q, k=1)
        s = r[0]["score"] if r else 0.0
        ood_scores.append(s)
        top = Path(r[0]["source"]).name if r else "(无结果)"
        print(f"   {s:.4f}  {q}  → {top}")

    in_domain_top1 = []
    for q, _ in GOLD:
        r = vs.search(q, k=1)
        in_domain_top1.append(r[0]["score"] if r else 0.0)

    separation = statistics.mean(in_domain_top1) / max(statistics.mean(ood_scores), 1e-9)
    print(f"\n   域内 top1 均值: {statistics.mean(in_domain_top1):.4f}")
    print(f"   域外 top1 均值: {statistics.mean(ood_scores):.4f}")
    print(f"   → 分离度: {separation:.1f}x{delta('separation', separation)}")
    print(f"   → 建议阈值: score < {max(ood_scores):.3f} 时拒答（当前代码只过滤 score>0，"
          f"域外问题会被硬答，是已知缺陷）")

    # 单次查询成本：按真实拼出的 context 估
    print("\n" + "=" * 74)
    print("单次查询成本（按 30 条真实拼装的 prompt 估算）")
    print("=" * 74)
    in_toks = []
    for q, _ in GOLD:
        ctx = "".join(r["content"] for r in vs.search(q, k=3))
        in_toks.append((len(ctx) + len(q) + 200) // 2)  # 中文约 2 字符 1 token，200 为 system
    avg_in = statistics.mean(in_toks)
    cost = avg_in / 1e6 * PRICE_IN + EST_OUTPUT_TOKENS / 1e6 * PRICE_OUT
    print(f"   输入 {avg_in:,.0f} tok × ${PRICE_IN}/M  +  输出 {EST_OUTPUT_TOKENS} tok × ${PRICE_OUT}/M")
    print(f"   → ${cost:.4f} / 次     （1000 次 ≈ ${cost*1000:.2f}）")

    # 门禁判定
    print("\n" + "=" * 74)
    print("门禁判定（CI 里不达标就不让新索引上线）")
    print("=" * 74)
    checks = [
        gate("recall@5", hits_at[5] / n),
        gate("mrr@5", rr_total / n),
        gate("separation", separation),
        gate("cost", cost),
    ]
    for _, line in checks:
        print(line)
    print(f"   ⏭  SKIP  {'忠诚度：答案有没有编':<28} 需 LLM-as-judge + API Key，未接入")

    failed = [name for (ok, _), name in
              zip(checks, ["recall@5", "mrr@5", "separation", "cost"]) if not ok]
    print()
    if failed:
        print(f"❌ 门禁不通过：{', '.join(failed)}")
        sys.exit(1)
    print("✅ 门禁全部通过")


if __name__ == "__main__":
    main()
