#!/usr/bin/env python3
"""模拟 Terraform 操作报错和 Agent 故障排查"""

import sys
import os
import json
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from k8s_agent import K8sQAAgent
from pathlib import Path


class TerraformErrorSimulator:
    """Terraform 错误模拟器"""

    ERRORS = [
        {
            "id": "1",
            "name": "Certificate 过期导致 kubectl 认证失败",
            "terraform_code": """
resource "kubernetes_namespace" "example" {
  metadata {
    name = "production"
  }
}
            """,
            "error_message": """
Error: unable to load configuration: stat /home/user/.kube/config: no such file or directory

Error: Provider produced inconsistent result after apply

When applying changes to kubernetes_namespace.example, provider has
inconsistently created the resource. This means that the provider
experienced an error while creating the resource, but then forgot to
return an error or the resource was not fully created due to an error.

Error: x509: certificate has expired or is not yet valid
            """,
            "user_question": "Terraform 创建 Kubernetes Namespace 时报错：certificate has expired，怎么办？",
            "category": "certificate"
        },
        {
            "id": "2",
            "name": "Pod 副本数不足导致 Deployment 故障",
            "terraform_code": """
resource "kubernetes_deployment" "nginx" {
  metadata {
    name      = "nginx"
    namespace = "default"
  }

  spec {
    replicas = 3

    selector {
      match_labels = {
        app = "nginx"
      }
    }

    template {
      metadata {
        labels = {
          app = "nginx"
        }
      }

      spec {
        container {
          image = "nginx:latest"
          name  = "nginx"

          resources {
            requests = {
              cpu    = "1000m"
              memory = "512Mi"
            }
          }
        }
      }
    }
  }
}
            """,
            "error_message": """
Error: kubernetes_deployment.nginx: error waiting for deployment to be ready: Deployment in namespace default does not have minimum availability

Details:
- Replicas: 0 out of 3 desired
- Updated replicas: 3
- Ready replicas: 0
- Available replicas: 0

Pod events:
- FailedScheduling: 0/3 nodes are available: Insufficient cpu (3), Insufficient memory (3)
            """,
            "user_question": "Terraform 部署 NGINX Deployment 失败，Pod 始终无法就绪，Replicas 为 0/3。错误日志显示资源不足（Insufficient cpu/memory）。",
            "category": "resource_constraint"
        },
        {
            "id": "3",
            "name": "Dockershim 已删除导致容器运行时错误",
            "terraform_code": """
resource "kubernetes_pod" "test" {
  metadata {
    name      = "test-pod"
    namespace = "default"
  }

  spec {
    container {
      image = "busybox:latest"
      name  = "busybox"
      command = ["sleep", "3600"]
    }
  }
}
            """,
            "error_message": """
Error: Pod creation failed

Details:
CrashLoopBackOff: Back-off restarting failed container

Events:
- Failed to pull image "busybox:latest": rpc error: code = Unavailable desc = connection error: desc = "transport: Error while dialing dial unix /var/run/dockershim.sock: connect: no such file or directory"

- Container failed to start with error: OCI runtime create failed: container_linux.go:380: starting container process caused: exec: "docker-entrypoint.sh": executable file not found in $PATH: unknown

The container is in CrashLoopBackOff state because the Docker runtime (dockershim) is not available on this node.
            """,
            "user_question": "Kubernetes 节点升级后，Terraform 部署的 Pod 一直处于 CrashLoopBackOff 状态，日志显示 'dockershim.sock not found'。",
            "category": "dockershim_migration"
        },
        {
            "id": "4",
            "name": "网络策略阻止流量导致 Pod 无法通信",
            "terraform_code": """
resource "kubernetes_network_policy" "deny_all" {
  metadata {
    name      = "deny-all-ingress"
    namespace = "production"
  }

  spec {
    pod_selector {}
    policy_types = ["Ingress"]
  }
}

resource "kubernetes_pod" "web_server" {
  metadata {
    name      = "web-server"
    namespace = "production"
    labels = {
      app = "web"
    }
  }

  spec {
    container {
      image = "nginx:latest"
      name  = "nginx"
      ports {
        container_port = 80
      }
    }
  }
}
            """,
            "error_message": """
Error: Pod connectivity failed

The pod is running but cannot receive any incoming traffic.

kubectl get pod web-server -n production
NAME         READY   STATUS    RESTARTS   AGE
web-server   1/1     Running   0          2m

kubectl exec -it web-server -n production -- curl localhost:80
Connected to localhost

But external traffic is blocked. NetworkPolicy "deny-all-ingress" is blocking all incoming connections.
            """,
            "user_question": "Terraform 部署了一个 NetworkPolicy (deny-all-ingress)，现在 Pod 无法接收任何入站流量，即使是健康检查也失败了。怎么配置网络策略允许某些流量？",
            "category": "network_policy"
        },
        {
            "id": "5",
            "name": "节点资源枯竭导致无法调度新 Pod",
            "terraform_code": """
resource "kubernetes_deployment" "app" {
  metadata {
    name = "my-app"
  }

  spec {
    replicas = 10

    template {
      spec {
        container {
          image = "myapp:latest"
          name  = "app"
          resources {
            requests = {
              cpu    = "500m"
              memory = "256Mi"
            }
          }
        }
      }
    }
  }
}
            """,
            "error_message": """
Error: Failed to create deployment

Details:
- Desired replicas: 10
- Created replicas: 5
- Ready replicas: 5

FailedScheduling events:
- 0/3 nodes are available: Insufficient cpu (3), Insufficient memory (2).
- Pod requested 500m CPU but nodes only have 200m available

This is likely due to other pods consuming most of the available resources on the cluster nodes.
            """,
            "user_question": "Terraform 创建 Deployment 时只能成功创建 5 个 Pod，其他 5 个 Pod 无法调度。集群中有足够的节点，但报错说资源不足。",
            "category": "node_resource"
        }
    ]

    def __init__(self):
        self.agent = K8sQAAgent()
        self.doc_dir = "./data/docs"

    def print_header(self, title):
        """打印分隔符和标题"""
        print("\n" + "="*80)
        print(f"  {title}")
        print("="*80)

    def print_section(self, title):
        """打印小标题"""
        print(f"\n{'─'*80}")
        print(f"📌 {title}")
        print(f"{'─'*80}")

    def simulate_error(self, error_scenario):
        """模拟单个错误场景"""
        error_id = error_scenario["id"]
        error_name = error_scenario["name"]
        terraform_code = error_scenario["terraform_code"]
        error_message = error_scenario["error_message"]
        user_question = error_scenario["user_question"]
        category = error_scenario["category"]

        self.print_header(f"场景 {error_id}: {error_name}")

        # 1. 展示 Terraform 代码
        self.print_section("Terraform 代码")
        print(terraform_code)

        # 2. 展示错误信息
        self.print_section("❌ 报错信息")
        print(error_message)

        # 3. 用户问题
        self.print_section("🙋 用户问题")
        print(f"{user_question}")

        # 4. 调用 Agent 获取答案
        self.print_section("🤖 Agent 诊断和解决方案")
        print(f"[正在查询知识库...]")

        result = self.agent.query(user_question)
        print(f"\n{result['answer']}")

        # 5. 统计信息
        self.print_section("📊 查询统计")
        print(f"模型: {result['model']}")
        print(f"检索相关文档数: {result['retrieved_docs']}")
        print(f"Token 使用: {result['usage']['input_tokens']} (输入) "
              f"→ {result['usage']['output_tokens']} (输出)")
        print(f"错误类别: {category}")

        return result

    def run_all_scenarios(self):
        """运行所有错误场景"""
        if not Path(self.doc_dir).exists():
            print(f"❌ 文档目录不存在: {self.doc_dir}")
            return

        print("\n🚀 初始化文档索引...")
        self.agent.initialize_index(self.doc_dir)

        results = []

        for i, error in enumerate(self.errors, 1):
            print(f"\n⏳ 处理场景 {i}/{len(self.errors)}...")
            result = self.simulate_error(error)
            results.append({
                "scenario_id": error["id"],
                "category": error["category"],
                "result": result
            })

            # 场景之间的暂停
            if i < len(self.errors):
                print("\n" + "⏸️  按 Enter 继续下一个场景... (或 Ctrl+C 退出)")
                try:
                    input()
                except KeyboardInterrupt:
                    print("\n👋 已中止")
                    break

        # 最后的总结
        self.print_header("📈 全部场景总结")
        print(f"\n已处理 {len(results)} 个 Terraform 故障场景")
        print(f"总共处理的 Token 数: {sum(r['result']['usage']['input_tokens'] for r in results)}")
        print(f"总共生成的 Token 数: {sum(r['result']['usage']['output_tokens'] for r in results)}")

        # 按类别统计
        categories = {}
        for r in results:
            cat = r['category']
            categories[cat] = categories.get(cat, 0) + 1

        print(f"\n错误类别分布:")
        for cat, count in sorted(categories.items()):
            print(f"  - {cat}: {count}")


def main():
    """主程序"""
    simulator = TerraformErrorSimulator()

    print("\n🔧 Terraform + Kubernetes 故障排查模拟器")
    print("=" * 80)
    print("\n本演示将模拟 5 个常见的 Terraform + K8s 集成错误，")
    print("并使用运维知识库 Agent 进行诊断和提供解决方案。")

    try:
        simulator.run_all_scenarios()
    except KeyboardInterrupt:
        print("\n\n👋 已中止")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
