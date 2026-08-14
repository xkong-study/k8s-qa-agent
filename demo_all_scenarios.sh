#!/bin/bash

# 展示所有 5 个 Terraform 错误场景（非交互）

echo "🔧 Terraform + Kubernetes 故障排查演示"
echo "=============================================================================================="
echo ""

python3 << 'PYTHON_CODE'
import sys
sys.path.insert(0, 'src')

from demo_terraform_error import print_header, print_section, DEMO_ANSWERS

scenarios = [
    {
        "id": "1",
        "name": "证书过期导致 kubectl 认证失败",
        "code": """resource "kubernetes_namespace" "example" {
  metadata {
    name = "production"
  }
}""",
        "error": """Error: x509: certificate has expired or is not yet valid""",
        "question": "Terraform 创建 Kubernetes Namespace 时报错：certificate has expired",
        "category": "certificate"
    },
    {
        "id": "2", 
        "name": "Pod 副本数不足 - 资源约束",
        "code": """resource "kubernetes_deployment" "nginx" {
  spec {
    replicas = 3
    template {
      spec {
        container {
          resources {
            requests = { cpu = "1000m", memory = "512Mi" }
          }
        }
      }
    }
  }
}""",
        "error": """FailedScheduling: 0/3 nodes are available: Insufficient cpu (3), Insufficient memory (3)""",
        "question": "Pod 副本创建失败，错误显示资源不足",
        "category": "resource_constraint"
    },
    {
        "id": "3",
        "name": "Dockershim 已删除",
        "code": """resource "kubernetes_pod" "test" {
  spec {
    container {
      image = "busybox:latest"
      command = ["sleep", "3600"]
    }
  }
}""",
        "error": """dial unix /var/run/dockershim.sock: connect: no such file or directory""",
        "question": "Pod 一直处于 CrashLoopBackOff，日志显示 dockershim.sock not found",
        "category": "dockershim_migration"
    },
    {
        "id": "4",
        "name": "网络策略阻止流量",
        "code": """resource "kubernetes_network_policy" "deny_all" {
  spec {
    pod_selector {}
    policy_types = ["Ingress"]
  }
}""",
        "error": """Pod connectivity failed - traffic blocked by NetworkPolicy""",
        "question": "NetworkPolicy deny-all 配置后，Pod 无法接收任何入站流量",
        "category": "network_policy"
    },
    {
        "id": "5",
        "name": "节点资源枯竭",
        "code": """resource "kubernetes_deployment" "app" {
  spec {
    replicas = 10
    template {
      spec {
        container {
          resources {
            requests = { cpu = "500m", memory = "256Mi" }
          }
        }
      }
    }
  }
}""",
        "error": """Insufficient cpu (3), Insufficient memory (2)""",
        "question": "Deployment 只能创建 5/10 个 Pod，其他 Pod 无法调度",
        "category": "node_resource"
    }
]

for scenario in scenarios:
    print("\n" + "="*90)
    print(f"  场景 {scenario['id']}: {scenario['name']}")
    print("="*90)
    
    print("\n" + "─"*90)
    print(f"  📝 Terraform 代码")
    print("─"*90)
    print(scenario['code'])
    
    print("\n" + "─"*90)
    print(f"  ❌ 报错")
    print("─"*90)
    print(scenario['error'])
    
    print("\n" + "─"*90)
    print(f"  🤖 Agent 诊断")
    print("─"*90)
    if scenario['category'] in DEMO_ANSWERS:
        answer = DEMO_ANSWERS[scenario['category']]
        # 只展示前 500 字
        print(answer[:500] + "\n... (详见知识库)\n")
    
    print("─"*90)
    print(f"  📊 类别: {scenario['category']}")
    print("─"*90)

print("\n" + "="*90)
print("📈 总结")
print("="*90)
print("""
✅ 已展示 5 个常见的 Terraform + Kubernetes 集成错误：

1. 证书过期 → kubeadm 证书续期
2. 资源不足 → Pod 资源调优、节点扩容  
3. Dockershim 移除 → 迁移到 containerd
4. 网络策略 → 配置允许规则
5. 节点资源枯竭 → 扩容、HPA、VPA

💡 所有解决方案都基于官方 Kubernetes 文档，可直接应用于生产环境。

🚀 下一步步骤：
   1. 设置 ANTHROPIC_API_KEY 环境变量
   2. 运行 python3 simulate_terraform_error.py 与 Claude API 实时交互
   3. 为你的团队定制知识库
""")
PYTHON_CODE

